# Dynamic messages (with receive parameters)

def admin_already_processed(status_msg: str) -> str:
    return f"⚠️ รายการนี้ถูก '{status_msg}' ไปเรียบร้อยแล้วค่ะ"

def admin_push_approved(thai_date_str: str) -> str:
    return f"✅ แอดมินรับยอดเรียบร้อยแล้วค่ะ!\n(รอบบิลถัดไป: {thai_date_str})"

def admin_reply_approved(thai_date_str: str) -> str:
    return f"✅ บันทึกยอดเรียบร้อยค่ะ (รอบบิลถัดไป: {thai_date_str})"

def admin_soft_delete_success(target_name: str, count: int) -> str:
    return f"✅ ซ่อนประวัติของ '{target_name}' จำนวน {count} รายการแล้วค่ะ\n(ข้อมูลยังอยู่ในระบบ สามารถกู้คืนได้)"

def admin_hard_delete_success(target_name: str, count: int) -> str:
    return f"🗑️ ลบประวัติของ '{target_name}' จำนวน {count} รายการถาวรแล้วค่ะ\n⚠️ ไม่สามารถกู้คืนได้"

def admin_check_not_found(target_nick: str) -> str:
    return f"❌ ไม่พบบัญชีผู้ใช้งาน: {target_nick} ค่ะ"

def admin_check_item(first_name: str, nickname: str, status: str) -> str:
    return f"- {first_name} ({nickname}) : บิลถัดไป {status}\n"

def admin_my_id(user_id: str) -> str:
    return f"User ID: {user_id}"

def admin_my_group(group_id: str) -> str:
    return f"Group ID: {group_id}"

def registration_nickname_taken(nname: str) -> str:
    return f"❌ ชื่อเล่น '{nname}' มีคนใช้แล้วนะคะ ลองใช้ชื่ออื่นดูค่ะ"

def registration_success(nname: str, email: str) -> str:
    return (
        f"✅ ลงทะเบียนสำเร็จแล้วค่ะ!\n"
        f"ยินดีต้อนรับพี่ {nname} ({email}) นะคะ\n\n"
        f"น้องฝอยพร้อมดูแลแล้วค่า 🥸\n"
        f"กดเมนูด้านล่างเพื่อเริ่มใช้งานได้เลยนะคะ 👇🏼"
    )

def registration_error_prompt(err_msg: str) -> str:
    return (
        f"❌ {err_msg}\n\n"
        "ตัวอย่างการพิมพ์:\n"
        "#regis\n"
        "สมชาย ใจดี\n"
        "ชาย\n"
        "0800000000\n"
        "example@gmail.com"
    )

def slip_submission_duplicate(paid_str: str) -> str:
    return (
        f"❌ รอบนี้จ่ายไปแล้วค่ะ!\n\n"
        f"ข้อมูลล่าสุดพี่จ่ายถึงรอบเดือน {paid_str} แล้วนะคะ"
    )

def admin_view_slip_not_found_user(nickname: str) -> str:
    return f"❌ ไม่พบสมาชิกชื่อ '{nickname}' ในระบบค่ะ"

def admin_view_slip_not_found_tx(nickname: str, month_str: str, thai_year: str) -> str:
    return f"❌ ไม่พบรายการของ '{nickname}' ในเดือน {month_str} {thai_year} ค่ะ"

def admin_delete_not_found_user(nickname: str) -> str:
    return f"❌ ไม่พบสมาชิกชื่อ '{nickname}' ในระบบค่ะ"

def admin_notify_transfer_header(nickname: str, full_info: str) -> str:
    return f"📨 แจ้งโอนจาก {nickname}\n{full_info}"

def slip_billing_month_mismatch(expected_months: int, diff_months: int) -> str:
    return f"⚠️ จำนวนเดือนไม่ตรงกันนะคะ!\n\nแจ้งจ่าย {expected_months} เดือน\nแต่นับช่วงเวลาได้ {diff_months} เดือนค่ะ"

def slip_billing_unclear(expected_months: int) -> str:
    return (
        f"⚠️ ข้อมูลไม่ชัดเจนนะคะ\n\n"
        f"แจ้งจ่าย {expected_months} เดือน แต่ระบุมาแค่เดือนเดียวค่ะ\n\n"
        f"(ถ้าระบุเป็นช่วง ให้ใช้ขีดคั่น เช่น 'ม.ค. 68 - มี.ค. 68')"
    )

def scheduler_month_end_overdue(unpaid_names: list) -> str:
    return "⚠️ สิ้นเดือนแล้วนะคะ มียอดค้างชำระจาก:\n" + "\n".join(unpaid_names)
