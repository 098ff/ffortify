import os
import io
import re
import uuid
from datetime import timedelta
from linebot.models import (
    MessageEvent, TextMessage, TextSendMessage, ImageMessage,
    FlexSendMessage, ImageSendMessage
)
from app.messages import (
    AdminMsg, CommonMsg, MemberMsg, OnboardingMsg, ValidationMsg
)
from app.modules.line_api import line_bot_api, handler, start_chat_loading
from app.modules.request_guard import request_guard
from app.modules.scheduler import monthly_reminder, month_end_check, send_group_overdue_alert
from app.setup.database import (
    users_col, get_user, save_slip_image, register_user, request_registration,
    check_is_registered, get_registration_status, save_temp_slip_id,
    find_users_by_nickname, check_nickname_available, create_transaction,
    get_all_registered_users, get_transaction_slip_by_details,
    delete_file_from_storage, has_pending_transaction
)
from app.setup.config import Config
from app.utils.const import THAI_MONTHS
from app.utils.date_time import get_thai_month_year, parse_month_year, calculate_next_due_date_from_text
from app.utils.slip_token import build_slip_url
from app.utils.validators import validate_slip_format
from app.ui.flex_messages import (
    create_admin_flex, create_admin_regis_approval_flex, create_members_list_text,
    create_delete_confirm_flex, create_payment_guide_flex, create_group_summon_flex,
    create_member_help_flex, create_welcome_register_flex
)


# ============================================================
# TEXT MESSAGE HANDLER
# ============================================================

def _detect_command_key(msg: str):
    """Return a normalized command key if the text triggers a bot command, else None."""
    for prefix in ("#check", "#members", "#ดูสลิป", "#ลบประวัติ", "#regis", "#โอน"):
        if msg.startswith(prefix):
            return prefix
    if msg in ("MyID", "MyGroup", "#test13", "#test28"):
        return msg
    if "น้องฝอย" in msg:
        return "summon"
    return None


@handler.add(MessageEvent, message=TextMessage)
def handle_text_message(event):
    msg = event.message.text.strip()
    cmd_key = _detect_command_key(msg)
    if not cmd_key:
        return

    user_id = getattr(event.source, "user_id", None)
    is_group = getattr(event.source, "type", "user") in ("group", "room")

    with request_guard.guard(user_id, f"cmd:{cmd_key}", cooldown_seconds=0.8) as allowed:
        if not allowed:
            return
        if not is_group and user_id:
            start_chat_loading(user_id)
        _dispatch_text_command(event, msg, user_id, is_group)


def _dispatch_text_command(event, msg, user_id, is_group):

    # --- Admin Commands (gated behind ADMIN_USER_ID) ---
    if msg.startswith("#check") or msg in ["MyID", "MyGroup", "#test13", "#test28"] or msg.startswith("#members") or msg.startswith("#ดูสลิป") or msg.startswith("#ลบประวัติ"):
        if not Config.is_admin(user_id):
            return

        if msg.startswith("#check"):
            try:
                target_nick = msg.split()[1]
                users = find_users_by_nickname(target_nick)
                if not users:
                    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.check_not_found(target_nick)))
                else:
                    reply_msg = AdminMsg.SEARCH_RESULTS_HEADER
                    for u in users:
                        next_due = u.get('next_due_date')
                        status = get_thai_month_year(next_due) if next_due else CommonMsg.NO_DATA_TEXT
                        reply_msg += AdminMsg.check_item(u.get('first_name'), u.get('nickname'), status)
                    
                    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply_msg.strip()))
            except Exception:
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=ValidationMsg.ADMIN_CHECK_USAGE))
            return

        if msg.startswith("#members"):
            members = get_all_registered_users()
            reply = create_members_list_text(members)
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))
            return

        if msg.startswith("#ดูสลิป"):
            _process_admin_view_slip(event, msg)
            return

        if msg.startswith("#ลบประวัติ"):
            _process_admin_delete_prompt(event, msg)
            return

        if msg == "MyID":
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.my_id(user_id)))
            return
        if msg == "MyGroup":
            if is_group:
                group_id = event.source.group_id
                line_bot_api.push_message(user_id, TextSendMessage(text=AdminMsg.my_group(group_id)))
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.GROUP_ID_SENT))
            return

        if msg == "#test13":
            if not Config.GROUP_ID_TO_ALERT:
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.TEST_NO_GROUP_ID))
                return
            sent = monthly_reminder()
            reply = AdminMsg.TEST13_SENT if sent else AdminMsg.TEST_SEND_FAILED
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))
            return

        if msg == "#test28":
            if not Config.GROUP_ID_TO_ALERT:
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.TEST_NO_GROUP_ID))
                return
            if month_end_check():
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.TEST28_SENT_REAL))
            else:
                sent_sample = send_group_overdue_alert(AdminMsg.TEST28_SAMPLE_USERS)
                reply = AdminMsg.TEST28_SENT_SAMPLE if sent_sample else AdminMsg.TEST_SEND_FAILED
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))
            return

    # --- Registration (requires Admin approval for new users; DM only) ---
    if msg.startswith("#regis"):
        if is_group or not user_id:
            return

        reg_status = get_registration_status(user_id)
        if reg_status == "pending" and not Config.is_admin(user_id):
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=OnboardingMsg.REGIS_ALREADY_PENDING))
            return

        try:
            lines = [line.strip() for line in msg.split('\n') if line.strip()]
            
            if len(lines) < 5:
                raise ValueError(ValidationMsg.REGIS_MISSING_DATA)
        
            full_name = lines[1].split() 
            if len(full_name) < 2:
                raise ValueError(ValidationMsg.REGIS_NAME_INCOMPLETE)
            
            fname = full_name[0]
            lname = " ".join(full_name[1:])
            
            nname = lines[2]
            tel = lines[3]
            email = lines[4]

            cleaned_tel = re.sub(r'[-\s]', '', tel)
            if not (cleaned_tel.isdigit() and 9 <= len(cleaned_tel) <= 10):
                raise ValueError(ValidationMsg.REGIS_INVALID_PHONE)

            if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
                raise ValueError(ValidationMsg.REGIS_INVALID_EMAIL)
            
            if not check_nickname_available(nname, user_id):
                raise ValueError(ValidationMsg.regis_nickname_taken(nname))

            if Config.is_admin(user_id):
                register_user(user_id, fname, lname, nname, tel, email)
                try:
                    from app.modules.rich_menu import link_admin_menu
                    link_admin_menu()
                except Exception as e:
                    print(f"Rich Menu link error (non-critical): {e}")
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=OnboardingMsg.registration_success(nname, email)))
            elif reg_status == "approved":
                register_user(user_id, fname, lname, nname, tel, email)
                try:
                    from app.modules.rich_menu import link_member_menu
                    link_member_menu(user_id)
                except Exception as e:
                    print(f"Rich Menu link error (non-critical): {e}")
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=OnboardingMsg.registration_updated(nname, email)))
            else:
                request_registration(user_id, fname, lname, nname, tel, email)
                if Config.ADMIN_USER_ID:
                    try:
                        approval_flex = create_admin_regis_approval_flex({
                            "user_id": user_id,
                            "first_name": fname,
                            "last_name": lname,
                            "nickname": nname,
                            "tel_number": tel,
                            "email": email,
                        })
                        line_bot_api.push_message(
                            Config.ADMIN_USER_ID,
                            FlexSendMessage(alt_text=AdminMsg.REGIS_REQUEST_ALT_TEXT, contents=approval_flex),
                        )
                    except Exception as e:
                        print(f"Admin registration notify error (non-critical): {e}")
                line_bot_api.reply_message(event.reply_token, TextSendMessage(text=OnboardingMsg.registration_pending(nname, email)))

        except ValueError as e:
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=ValidationMsg.regis_error_prompt(str(e))))
        return

    # --- Slip Submission (step 2 of payment flow, triggered after image upload) ---
    if msg.startswith("#โอน"):
        if is_group: return
        if not require_registration(user_id, event.reply_token): return
        
        _process_transfer_submission(event, msg, user_id)
        return

    # --- Summon N'foii ("น้องฝอย" anywhere in message) ---
    if "น้องฝอย" in msg:
        if is_group:
            line_bot_api.reply_message(
                event.reply_token,
                FlexSendMessage(
                    alt_text=OnboardingMsg.SUMMON_ALT_TEXT,
                    contents=create_group_summon_flex(),
                ),
            )
        elif check_is_registered(user_id):
            line_bot_api.reply_message(
                event.reply_token,
                FlexSendMessage(
                    alt_text=MemberMsg.HELP_ALT_TEXT,
                    contents=create_member_help_flex(),
                ),
            )
        elif get_registration_status(user_id) == "pending":
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text=OnboardingMsg.REGIS_ALREADY_PENDING),
            )
        else:
            line_bot_api.reply_message(
                event.reply_token,
                FlexSendMessage(
                    alt_text=OnboardingMsg.WELCOME_ALT_TEXT,
                    contents=create_welcome_register_flex(),
                ),
            )


# ============================================================
# IMAGE MESSAGE HANDLER
# ============================================================

@handler.add(MessageEvent, message=ImageMessage)
def handle_image_message(event):
    if event.source.type == "group": return
    user_id = event.source.user_id

    with request_guard.guard(user_id, "image_upload", cooldown_seconds=1.5) as allowed:
        if not allowed:
            return
        start_chat_loading(user_id)
        _handle_image_upload(event, user_id)


def _handle_image_upload(event, user_id):

    if not check_is_registered(user_id):
        prompt = (
            OnboardingMsg.REGIS_ALREADY_PENDING
            if get_registration_status(user_id) == "pending"
            else OnboardingMsg.PROMPT_WITH_FORMAT
        )
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=prompt))
        return

    try:
        message_content = line_bot_api.get_message_content(event.message.id)
        file_stream = io.BytesIO()
        for chunk in message_content.iter_content():
            file_stream.write(chunk)
        file_stream.seek(0)
        
        existing_user = get_user(user_id)
        old_slip_id = existing_user.get("temp_slip_id") if existing_user else None

        file_id = save_slip_image(file_stream, f"{event.message.id}.jpg")
        save_temp_slip_id(user_id, file_id)

        if old_slip_id and old_slip_id != file_id:
            delete_file_from_storage(old_slip_id)

        nick = existing_user.get("nickname") if existing_user else None
        line_bot_api.reply_message(
            event.reply_token,
            FlexSendMessage(
                alt_text=MemberMsg.PAY_STEP2_ALT_TEXT,
                contents=create_payment_guide_flex(step=2, nickname=nick),
            ),
        )

    except Exception as e:
        print(f"Error saving image: {e}")
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=ValidationMsg.SLIP_SAVE_ERROR))


# ============================================================
# INTERNAL HELPERS
# ============================================================

def _process_transfer_submission(event, msg, user_id):
    try:
        data = validate_slip_format(msg)
        user = get_user(user_id)
        if not user:
             line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.USER_NOT_FOUND))
             return

        if has_pending_transaction(user_id):
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=ValidationMsg.SLIP_PENDING_EXISTS))
            return

        # Check Name
        registered_nickname = user.get('nickname', '')
        if data['nickname'].strip().lower() != registered_nickname.strip().lower():
            raise ValueError(ValidationMsg.SLIP_NICKNAME_MISMATCH)

        current_next_due = user.get('next_due_date')
        
        if current_next_due:
            input_due_date = calculate_next_due_date_from_text(data['billing'], data['months'])
            
            if input_due_date:
                if input_due_date <= current_next_due:
                    last_paid_month = current_next_due - timedelta(days=20) 
                    paid_str = get_thai_month_year(last_paid_month)
                    raise ValueError(ValidationMsg.slip_duplicate(paid_str))
            else:
                raise ValueError(ValidationMsg.SLIP_INVALID_DATE)

        # Check Pending Slip
        file_id = user.get('temp_slip_id')
        if not file_id:
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=ValidationMsg.SLIP_MISSING_IMAGE))
            return

        tx_id = str(uuid.uuid4())
        
        # Pass slip_id to transaction for traceability
        create_transaction(
            tx_id, 
            user_id, 
            data['amount'], 
            data['months'], 
            data['billing'],
            slip_id=file_id
        )

        # Notify Admin
        base_url = os.environ.get("BASE_URL", "http://localhost:8000")
        image_url = build_slip_url(base_url, file_id)
        
        flex_msg = create_admin_flex(
            data['nickname'], 
            data['amount'], 
            data['months'], 
            data['billing'], 
            tx_id
        )
        
        full_info = f"{user.get('first_name')} {user.get('last_name')}\n📞 {user.get('tel_number', '-')}\n📧 {user.get('email', '-')}"
        
        if Config.ADMIN_USER_ID:
            line_bot_api.push_message(Config.ADMIN_USER_ID, [
                TextSendMessage(text=AdminMsg.notify_transfer_header(data['nickname'], full_info)),
                ImageSendMessage(original_content_url=image_url, preview_image_url=image_url),
                FlexSendMessage(alt_text=AdminMsg.TRANSFER_FLEX_ALT_TEXT, contents=flex_msg)
            ])
        
        users_col.update_one(
            {"user_id": user_id}, 
            {"$unset": {"temp_slip_id": "", "slip_uploaded_at": ""}}
        )
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=MemberMsg.PAY_SUBMISSION_SUCCESS))

    except ValueError as e:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=str(e)))
    except Exception as e:
        print(f"System Error: {e}")
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.SYSTEM_ERROR))


def _process_admin_view_slip(event, msg):
    """
    Admin views a specific transaction's slip image
    Format: #ดูสลิป [ชื่อเล่น] [เดือน] [ปี]
    Example: #ดูสลิป ชาย ม.ค. 68
    """
    try:
        parts = msg.replace("#ดูสลิป", "").strip()
        if not parts:
            raise ValueError(ValidationMsg.ADMIN_VIEW_SLIP_USAGE)

        tokens = parts.split()
        if len(tokens) < 3:
            raise ValueError(ValidationMsg.ADMIN_VIEW_SLIP_USAGE)

        nickname = tokens[0]
        month_year_text = " ".join(tokens[1:])

        parsed = parse_month_year(month_year_text)
        if not parsed:
            raise ValueError(ValidationMsg.ADMIN_VIEW_SLIP_FORMAT)

        month, year = parsed

        slip, status = get_transaction_slip_by_details(nickname, month, year)

        if status == "not_found_user":
            raise ValueError(AdminMsg.view_slip_not_found_user(nickname))
        elif status == "not_found_tx":
            month_str = THAI_MONTHS[month - 1]
            thai_year = f"{(year + 543) % 100:02d}"
            raise ValueError(AdminMsg.view_slip_not_found_tx(nickname, month_str, thai_year))
        elif status == "not_found_slip":
            raise ValueError(AdminMsg.SLIP_NO_SLIP)
        elif status == "invalid_month":
            raise ValueError(ValidationMsg.ADMIN_VIEW_SLIP_INVALID_MONTH)

        # Found slip — serve the image
        base_url = os.environ.get("BASE_URL", "http://localhost:8000")
        slip_id = str(slip["_id"])
        image_url = build_slip_url(base_url, slip_id)

        line_bot_api.reply_message(event.reply_token, 
            ImageSendMessage(
                original_content_url=image_url, 
                preview_image_url=image_url
            )
        )

    except ValueError as e:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=str(e)))
    except Exception as e:
        print(f"Admin View Slip Error: {e}")
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.SYSTEM_ERROR))


def _process_admin_delete_prompt(event, msg):
    """
    Admin deletes transaction history
    Format: #ลบประวัติ [ชื่อเล่น]
    """
    try:
        parts = msg.replace("#ลบประวัติ", "").strip()
        if not parts:
            raise ValueError(ValidationMsg.ADMIN_DELETE_USAGE)

        nickname = parts.strip()
        users = find_users_by_nickname(nickname)

        if not users:
            raise ValueError(AdminMsg.delete_not_found_user(nickname))

        target_user = users[0]
        target_uid = target_user.get("user_id")
        target_nickname = target_user.get("nickname", nickname)

        flex = create_delete_confirm_flex(target_nickname, target_uid)
        line_bot_api.reply_message(
            event.reply_token,
            FlexSendMessage(alt_text=AdminMsg.DELETE_CONFIRM_ALT_TEXT, contents=flex)
        )

    except ValueError as e:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=str(e)))
    except Exception as e:
        print(f"Admin Delete Prompt Error: {e}")
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.SYSTEM_ERROR))


def require_registration(user_id, reply_token):
    if not check_is_registered(user_id):
        prompt = (
            OnboardingMsg.REGIS_ALREADY_PENDING
            if get_registration_status(user_id) == "pending"
            else OnboardingMsg.REQUIRE_PROMPT
        )
        line_bot_api.reply_message(reply_token, TextSendMessage(text=prompt))
        return False
    return True
