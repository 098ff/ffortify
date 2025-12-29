import os
import io
import uuid
from datetime import datetime, timedelta

from linebot.models import (
    MessageEvent, TextMessage, TextSendMessage, ImageMessage,
    FlexSendMessage, ImageSendMessage
)
from app.modules.line_api import line_bot_api, handler
from app.setup.database import (
    users_col, get_user, save_slip_image, register_user, 
    check_is_registered, save_temp_slip_id, find_users_by_nickname, 
    check_nickname_available, create_transaction
)
from app.setup.config import Config
from app.utils.date_time import get_thai_month_year, parse_month_year, calculate_next_due_date_from_text
from app.utils.validators import validate_slip_format
from app.ui.flex_messages import get_main_menu_flex, create_admin_flex

@handler.add(MessageEvent, message=TextMessage)
def handle_text_message(event):
    msg = event.message.text.strip()
    user_id = event.source.user_id
    is_group = event.source.type == "group"

    # --- Admin Commands ---
    if msg.startswith("#check") or msg in ["MyID", "MyGroup"]:
        if user_id != Config.ADMIN_USER_ID: return

        if msg.startswith("#check"):
            try:
                target_nick = msg.split()[1]
                users = find_users_by_nickname(target_nick)
                if not users:
                    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=f"❌ ไม่พบบัญชีผู้ใช้งานนี้: {target_nick}"))
                else:
                    reply_msg = f"🔎 ผลการค้นหา:\n\n"
                    for u in users:
                        next_due = u.get('next_due_date')
                        status = get_thai_month_year(next_due) if next_due else "ยังไม่มีข้อมูล"

                        reply_msg += f"- {u.get('first_name')} ({u.get('nickname')}) : บิลถัดไป {status}\n"
                    
                    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply_msg.strip()))
            except Exception as e:
                # print(e) # ปริ้นท์ error ดูได้ถ้าอยาก debug
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text="❌ คำสั่งผิด! ตัวอย่าง: #check [REDACTED_NICKNAME]"))
            return

        if msg == "MyID":
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=f"User ID: {user_id}"))
            return
        if msg == "MyGroup":
            if is_group:
                group_id = event.source.group_id
                line_bot_api.push_message(user_id, TextSendMessage(text=f"Group ID: {group_id}"))
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text="ส่ง ID ไปที่แชทส่วนตัว[REDACTED_NICKNAME]นะ!"))
            return

    # --- Registration ---
    if msg.startswith("#regis"):
        try:
            lines = [line.strip() for line in msg.split('\n') if line.strip()]
            
            if len(lines) < 5:
                raise ValueError("ข้อมูลไม่ครบ! พี่ ๆ สามารถดูตัวอย่างการพิมพ์ตามข้างล่างได้เลย 👇🏼")
        
            full_name = lines[1].split() 
            if len(full_name) < 2:
                raise ValueError("ฝากพี่ ๆ พิมพ์ 'ชื่อ' และ 'นามสกุล' ให้ครบด้วยน้า (มีเว้นวรรค)")
            
            fname = full_name[0]
            lname = " ".join(full_name[1:])
            
            nname = lines[2]
            tel = lines[3]
            email = lines[4]
            
            if not check_nickname_available(nname, user_id):
                raise ValueError(f"❌ ชื่อเล่น '{nname}' มีคนใช้แล้วค่ะ!")

            register_user(user_id, fname, lname, nname, tel, email)
            
            # ปรับข้อความตอบกลับให้น่ารัก
            reply = (
                f"✅ ลงทะเบียนสำเร็จ!\n"
                f"ยินดีต้อนรับพี่ {nname} ({email})\n\n"
                f"น้องฝอยพร้อมดูแลค้าบ 🥸☝🏼"
            )
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))

        except ValueError as e:
            err_msg = (
                f"❌ {str(e)}\n\n"
                "ตัวอย่างการพิมพ์:\n"
                "#regis\n"
                "[REDACTED_NAME]\n"
                "[REDACTED_NICKNAME]\n"
                "[REDACTED_PHONE]\n"
                "[REDACTED_EMAIL]"
            )
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=err_msg))
        return

    # --- User Commands ---
    if msg.startswith("น้องฝอย"):
        if not require_registration(user_id, event.reply_token): return
        
        line_bot_api.reply_message(event.reply_token, FlexSendMessage(alt_text="เมนูหลัก", contents=get_main_menu_flex()))
        return

    if ("จ่ายเงิน" in msg) or ("ชำระเงิน" in msg):
        if not require_registration(user_id, event.reply_token): return

        if is_group:
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text="พี่ ๆ สามารถเรียก \"น้องฝอย\" เพื่อกดปุ่มในเมนูทำรายการในแชทส่วนตัวนะคะ 🔒"))
        else:
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text="เข้าสู่โหมดชำระเงินคับ 🧾\n1. ส่ง \"รูปสลิป\" มาก่อนได้เลย\n2. แล้วค่อยพิมพ์แจ้งรายละเอียดในขั้นตอนถัดไป!"))
        return

    if "เช็คยอด" in msg:
        if not require_registration(user_id, event.reply_token): return

        user_data = get_user(user_id)
        next_due = user_data.get('next_due_date') 
        
        if not user_data or not next_due:
            nname = user_data.get('nickname', 'พี่ ๆ') if user_data else 'พี่ ๆ'
            reply = f"พี่{nname}ยังไม่มีกำหนดชำระรอบถัดไปเลย มาเริ่มจ่ายรอบแรกก่อนน้า"
        else:
            now = datetime.now()
            month_str = get_thai_month_year(next_due)
            
            if next_due > now:
                reply = f"✅ สถานะ: ปกติ\n(ครบกำหนดชำระรอบถัดไป: 13 {month_str})"
            else:
                reply = f"❌ เลยกำหนดชำระแล้ว!\n(ต้องจ่ายรอบ: 13 {month_str})\nรีบเคลียร์ยอดน้า เดี๋ยวโดนตัดพรีเมี่ยม 🥺"
        
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))
        return

    if msg.startswith("#โอน"):
        if is_group: return
        if not require_registration(user_id, event.reply_token): return
        
        _process_transfer_submission(event, msg, user_id)

@handler.add(MessageEvent, message=ImageMessage)
def handle_image_message(event):
    if event.source.type == "group": return
    user_id = event.source.user_id

    if not check_is_registered(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text="⛔️ กรุณาลงทะเบียนก่อนส่งสลิปนะคะ\nพิมพ์: #regis ..."))
        return

    try:
        message_content = line_bot_api.get_message_content(event.message.id)
        file_stream = io.BytesIO()
        for chunk in message_content.iter_content():
            file_stream.write(chunk)
        file_stream.seek(0)
        
        file_id = save_slip_image(file_stream, f"{event.message.id}.jpg")
        save_temp_slip_id(user_id, file_id)

        reply_txt = (
            "ได้รับสลิปแล้วค่ะ 📥\n\n"
            "พิมพ์รายละเอียด **แยกบรรทัด** ตามนี้นะคะ:\n\n"
            "#โอน\n"
            "[ชื่อเล่น]\n"
            "[จำนวนเงิน]\n"
            "[จำนวนเดือน]\n"
            "[ช่วงเดือน]\n\n"
            "ตัวอย่าง:\n"
            "#โอน\n"
            "[REDACTED_NICKNAME]\n"
            "41.50\n"
            "2\n"
            "ธ.ค. 68 - ม.ค. 69"
        )
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply_txt))

    except Exception as e:
        print(f"Error saving image: {e}")
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text="เกิดข้อผิดพลาดในการบันทึกรูป ลองใหม่อีกครั้งนะคะ"))

# --- Internal Helper ---
def _process_transfer_submission(event, msg, user_id):
    try:
        data = validate_slip_format(msg)
        user = get_user(user_id)
        if not user:
             line_bot_api.reply_message(event.reply_token, TextSendMessage(text="❌ ไม่พบข้อมูล"))
             return

        # Check Name
        registered_nickname = user.get('nickname', '')
        if data['nickname'].strip().lower() != registered_nickname.strip().lower():
            raise ValueError(f"❌ ชื่อเล่นไม่ถูกต้อง (ไม่ตรงกับที่ลงทะเบียนไว้)")

        current_next_due = user.get('next_due_date')
        
        if current_next_due:
            # คำนวณว่า "ยอดใหม่" ที่ส่งมา จะมี Due Date วันไหน?
            # เช่น ส่ง "ม.ค." (1 เดือน) -> Due Date คือ 13 ก.พ.
            input_due_date = calculate_next_due_date_from_text(data['billing'], data['months'])
            
            if input_due_date:
                # ถ้า Due Date ของยอดใหม่ "น้อยกว่า หรือ เท่ากับ" Due Date ที่มีอยู่แล้ว
                # แปลว่ายอดนี้เป็นอดีต หรือซ้ำกับที่จ่ายไปแล้ว
                if input_due_date <= current_next_due:
                    # คำนวณหาย้อนกลับไปว่าจ่ายถึงเดือนไหนแล้ว (Due Date - 1 เดือน)
                    last_paid_month = current_next_due - timedelta(days=20) 
                    paid_str = get_thai_month_year(last_paid_month)
                    
                    raise ValueError(
                        f"❌ ยอดนี้จ่ายซ้ำค่ะ!\n\n"
                        f"ข้อมูลล่าสุดพี่จ่ายถึงรอบเดือน **{paid_str}** แล้ว"
                    )
            else:
                raise ValueError("❌ รูปแบบเดือนไม่ถูกต้อง (เช่น 'ม.ค. 68' หรือ 'ม.ค. 68 - มี.ค. 68')")

        # Check Pending Slip
        file_id = user.get('temp_slip_id')
        if not file_id:
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text="⚠️ ไม่พบรูปสลิป! ส่งรูปมาก่อนนะคะ"))
            return

        tx_id = str(uuid.uuid4())
        
        create_transaction(
            tx_id, 
            user_id, 
            data['amount'], 
            data['months'], 
            data['billing']
        )

        # Notify Admin
        base_url = os.environ.get("BASE_URL", "http://localhost:8000")
        file_id = user.get('temp_slip_id')
        image_url = f"{base_url}/slip/{file_id}"
        
        flex_msg = create_admin_flex(
            data['nickname'], 
            data['amount'], 
            data['months'], 
            data['billing'], 
            tx_id
        )
        
        full_info = f"{user.get('first_name')} {user.get('last_name')}\n📞 {user.get('tel_number', '-')}\n📧 {user.get('email', '-')}"
        
        line_bot_api.push_message(Config.ADMIN_USER_ID, [
            TextSendMessage(text=f"📨 แจ้งโอนจาก {data['nickname']}\n{full_info}"),
            ImageSendMessage(original_content_url=image_url, preview_image_url=image_url),
            FlexSendMessage(alt_text="บิลแจ้งโอน", contents=flex_msg)
        ])
        
        users_col.update_one({"user_id": user_id}, {"$unset": {"temp_slip_id": ""}})
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text="✅ น้องฝอยบันทึกข้อมูลเรียบร้อยค่ะ! รอแอดมิน[REDACTED_ADMIN]ตรวจสอบนะคะ ⏳\n\nขอบคุณที่ใช้บริการค้าบ 🤓🫶🏼"))

    except ValueError as e:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=str(e)))
    except Exception as e:
        print(f"System Error: {e}")
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=f"ระบบขัดข้อง ลองใหม่อีกครั้งนะคะ"))

def require_registration(user_id, reply_token):
    if not check_is_registered(user_id):
        reply_txt = (
            "⛔️ พี่ ๆ ลงทะเบียนกับน้องฝอยก่อนน้า\n\n"
            "พิมพ์ตามรูปแบบนี้นะคับ:\n"
            "#regis\n"
            "[ชื่อจริง] [นามสกุล]\n"
            "[ชื่อเล่น]\n"
            "[เบอร์]\n"
            "[เมล]"
        )
        line_bot_api.reply_message(reply_token, TextSendMessage(text=reply_txt))
        return False # Not registered
    return True # Registered