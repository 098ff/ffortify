class AdminMsg:
    """Messages & Flex labels for admin operations."""

    # Access & system responses
    ONLY_ADMIN = "⛔️ คำสั่งนี้สำหรับแอดมินเท่านั้นนะคะ"
    MISSING_DATA = "❌ ข้อมูลไม่ครบถ้วนค่ะ ลองกดใหม่อีกครั้งนะคะ"
    GROUP_ID_SENT = "ส่ง Group ID ไปที่แชทส่วนตัวเรียบร้อยค่ะ!"
    SEARCH_RESULTS_HEADER = "🔎 ผลการค้นหา:\n\n"
    TEST_NO_GROUP_ID = "⚠️ ยังไม่ได้ตั้งค่า GROUP_ID_TO_ALERT ในระบบนะคะ\nพิมพ์ MyGroup ในกลุ่มเพื่อรับ ID ก่อนค่ะ"
    TEST13_SENT = "✅ ส่งแจ้งเตือนทดสอบ (รอบวันที่ 13) เข้ากลุ่มเรียบร้อยค่ะ"
    TEST28_SENT_REAL = "✅ ส่งแจ้งเตือนทดสอบ (ยอดค้างชำระวันที่ 28 — ข้อมูลจริง) เข้ากลุ่มเรียบร้อยค่ะ"
    TEST28_SENT_SAMPLE = "✅ ส่งแจ้งเตือนทดสอบ (ยอดค้างชำระวันที่ 28 — ตัวอย่างจำลอง เนื่องจากยังไม่มีสมาชิกค้างชำระ) เข้ากลุ่มเรียบร้อยค่ะ"
    TEST_SEND_FAILED = "❌ ส่งแจ้งเตือนเข้ากลุ่มไม่สำเร็จนะคะ ตรวจสอบ GROUP_ID_TO_ALERT หรือการตั้งค่ากลุ่มอีกครั้งค่ะ"
    TEST28_SAMPLE_USERS = ["ตัวอย่าง1", "ตัวอย่าง2"]

    # Transfer approval notification card
    TRANSFER_FLEX_BADGE = "รายการโอนเงินใหม่"
    TRANSFER_FLEX_ALT_TEXT = "บิลแจ้งโอน"
    LBL_AMOUNT = "ยอดโอน"
    LBL_MONTHS = "จำนวน"
    LBL_BILLING = "ช่วงเดือน"
    LBL_SENT_AT = "เวลาส่ง"
    REJECT_REPLY = "❌ ปฏิเสธรายการเรียบร้อยค่ะ"
    STATUS_APPROVED_WORD = "อนุมัติ"
    STATUS_REJECTED_WORD = "ปฏิเสธ"

    # Registration approval card
    REGIS_REQUEST_BADGE = "คำขอสมัครสมาชิกใหม่"
    REGIS_REQUEST_ALT_TEXT = "มีคำขอสมัครสมาชิกใหม่รอตรวจสอบ"
    REGIS_PENDING_SECTION_BADGE = "⏳ รออนุมัติสมัครสมาชิก"
    REGIS_LBL_FULLNAME = "ชื่อ-นามสกุล"
    REGIS_LBL_NICKNAME = "ชื่อเล่น"
    REGIS_LBL_PHONE = "เบอร์โทร"
    REGIS_LBL_EMAIL = "อีเมล"
    BTN_APPROVE_REGIS = "✅ อนุมัติสมาชิก"
    BTN_REJECT_REGIS = "❌ ปฏิเสธ"

    # Member directory Flex
    MEMBERS_EMPTY = "ยังไม่มีสมาชิกลงทะเบียนในระบบ"
    MEMBERS_BADGE = "รายชื่อสมาชิกทั้งหมด"
    MEMBERS_ALT_TEXT = "รายชื่อสมาชิกทั้งหมด"
    MEMBERS_HEADER_BADGE = "จัดการสมาชิก"
    MEMBERS_HINT = "กดที่ชื่อสมาชิกเพื่อดูรายละเอียดหรือจัดการข้อมูล"
    STAT_ALL = "ทั้งหมด"
    STAT_OVERDUE = "ค้างชำระ"
    STAT_PENDING = "รอตรวจ"
    ROW_MANAGE = "จัดการ ›"

    # Member detail Flex
    MEMBER_DETAIL_BADGE = "ข้อมูลสมาชิก"
    MEMBER_DETAIL_LBL_NEXT_DUE = "รอบบิลถัดไป"
    MEMBER_DETAIL_LBL_NEXT_AMOUNT = "ยอดถัดไป"
    MEMBER_DETAIL_LBL_LAST_PAID = "จ่ายล่าสุด"
    MEMBER_DETAIL_NEVER_PAID = "ยังไม่เคยจ่าย"
    MEMBER_DETAIL_LAST_TX_HEADER = "รายการล่าสุด:"
    MEMBER_DETAIL_NO_TX = "ยังไม่มีรายการโอน"

    # Slip center & slip viewer
    SLIP_PENDING_BADGE = "⏳ สลิปรอตรวจสอบ"
    SLIP_CENTER_BADGE = "รายการสลิปทั้งหมด"
    SLIP_CENTER_ALT_TEXT = "รายการสลิปทั้งหมด"
    SLIP_CENTER_DESC = "กดที่ชื่อสมาชิกเพื่อดูสลิปล่าสุด หรือค้นหาตามเดือน"
    SLIP_CENTER_EMPTY = "ยังไม่มีรูปสลิปในระบบ"
    SLIP_PREFILL_TEMPLATE = "#ดูสลิป [ชื่อเล่น] ม.ค. 69"
    SLIP_DETAIL_BADGE = "ข้อมูลสลิป"
    SLIP_NO_SLIP = "❌ ไม่พบรูปสลิปในระบบค่ะ"

    # Delete confirmation Flex
    DELETE_CONFIRM_TITLE = "⚠️ ยืนยันการลบข้อมูล"
    DELETE_CONFIRM_ALT_TEXT = "ยืนยันการลบข้อมูล"
    DELETE_CHOOSE_METHOD = "เลือกวิธีลบ:"
    DELETE_METHOD_DESC = "• ซ่อนประวัติ = ซ่อนรายการ (กู้คืนได้)\n• ลบถาวร = ลบข้อมูลและรูปสลิปถาวร"
    DELETE_EXPIRY_NOTE = "คำขอยืนยันนี้มีอายุ 10 นาทีเพื่อความปลอดภัยนะคะ"
    CANCEL_DELETE_REPLY = "✅ ยกเลิกการลบข้อมูลเรียบร้อยค่ะ"
    DELETE_EXPIRED_REPLY = "⌛ หน้าต่างยืนยันนี้หมดอายุแล้วนะคะ กรุณากดทำรายการใหม่อีกครั้งค่ะ"
    DELETE_ALREADY_CONSUMED_REPLY = "⚠️ รายการยืนยันนี้ถูกดำเนินการไปแล้วนะคะ"

    # Legacy text prompts & list builders
    MEMBERS_LIST_EMPTY = "📋 ยังไม่มีสมาชิกลงทะเบียน"
    STATUS_TEXT_EMPTY = "📊 ยังไม่มีข้อมูลสมาชิก"
    STATUS_TEXT_OVERDUE_SECTION = "⚠️ ค้างชำระ:"
    STATUS_TEXT_NORMAL_SECTION = "✅ ปกติ:"
    DELETE_MENU_PROMPT = (
        "🗑️ ลบประวัติรายการ\n\n"
        "พิมพ์คำสั่งตามนี้ได้เลยค่ะ:\n"
        "#ลบประวัติ [ชื่อเล่น]\n\n"
        "ตัวอย่าง:\n"
        "#ลบประวัติ ชาย"
    )
    VIEW_SLIP_PROMPT = (
        "🧾 ดูสลิปรายการ\n\n"
        "พิมพ์คำสั่งตามนี้ได้เลยค่ะ:\n"
        "#ดูสลิป [ชื่อเล่น] [เดือน] [ปี]\n\n"
        "ตัวอย่าง:\n"
        "#ดูสลิป ชาย ม.ค. 68"
    )
    HELP_TEXT = (
        "👑 คู่มือแอดมิน 👑\n\n"
        "🎛️ กดใช้งานผ่านเมนูด้านล่างได้เลยค่ะ:\n"
        "[ สมาชิก | ดูสลิป ]\n\n"
        "⌨️ หรือพิมพ์คำสั่งตามนี้:\n\n"
        "• #members — ดูรายชื่อสมาชิกทั้งหมด\n"
        "• #check [ชื่อ] — เช่น: #check ชาย\n"
        "• #ดูสลิป [ชื่อ] [เดือน] [ปี] — เช่น: #ดูสลิป ชาย ม.ค. 68\n"
        "• #ลบประวัติ [ชื่อ] — เช่น: #ลบประวัติ ชาย\n"
        "• #test13 / #test28 — ทดสอบส่งแจ้งเตือนเข้ากลุ่ม\n\n"
        "💡 เช็ก ID: พิมพ์ MyID, MyGroup"
    )

    # UI Buttons
    BTN_APPROVE = "✅ รับยอด"
    BTN_REJECT = "❌ ปฏิเสธ"
    BTN_VIEW_ALL_SLIPS = "🧾 ดูสลิปทั้งหมด"
    BTN_VIEW_LATEST_SLIP = "🧾 ดูสลิปล่าสุด"
    BTN_OPEN_SLIP_IMAGE = "🧾 เปิดดูรูปสลิป"
    BTN_DELETE_HISTORY = "🗑️ ลบประวัติ"
    BTN_BACK_TO_LIST = "‹ กลับรายชื่อ"
    BTN_SEARCH_SLIP_BY_MONTH = "🔍 ค้นหาสลิปตามเดือน"
    BTN_VIEW_MEMBERS = "👥 ดูรายชื่อสมาชิก"
    BTN_SOFT_DELETE = "🗂️ ซ่อนประวัติ (กู้คืนได้)"
    BTN_HARD_DELETE = "🗑️ ลบถาวร (กู้คืนไม่ได้)"

    @staticmethod
    def notify_transfer_header(nickname: str, full_info: str) -> str:
        return f"📨 แจ้งโอนจาก {nickname}\n{full_info}"

    @staticmethod
    def already_processed(status_msg: str) -> str:
        return f"⚠️ รายการนี้ถูก '{status_msg}' ไปเรียบร้อยแล้วค่ะ"

    @staticmethod
    def reply_approved(thai_date_str: str) -> str:
        return f"✅ บันทึกยอดเรียบร้อยค่ะ (รอบบิลถัดไป: {thai_date_str})"

    @staticmethod
    def member_detail_alt_text(nickname: str) -> str:
        return f"ข้อมูลสมาชิก: {nickname}"

    @staticmethod
    def member_row_subtitle(due_str: str, monthly_price: float) -> str:
        return f"รอบถัดไป: {due_str} (฿{monthly_price:g})"

    @staticmethod
    def slip_detail_alt_text(nickname: str) -> str:
        return f"ข้อมูลสลิปของ {nickname}"

    @staticmethod
    def delete_confirm_question(nickname: str) -> str:
        return f"ต้องการลบประวัติของ '{nickname}' ใช่หรือไม่?"

    @staticmethod
    def soft_delete_success(target_name: str, count: int) -> str:
        return f"✅ ซ่อนประวัติของ '{target_name}' จำนวน {count} รายการแล้วค่ะ\n(ข้อมูลยังอยู่ในระบบ สามารถกู้คืนได้)"

    @staticmethod
    def hard_delete_success(target_name: str, count: int) -> str:
        return f"🗑️ ลบประวัติของ '{target_name}' จำนวน {count} รายการถาวรแล้วค่ะ\n⚠️ ไม่สามารถกู้คืนได้"

    @staticmethod
    def check_not_found(target_nick: str) -> str:
        return f"❌ ไม่พบบัญชีผู้ใช้งาน: {target_nick} ค่ะ"

    @staticmethod
    def check_item(first_name: str, nickname: str, status: str) -> str:
        return f"- {first_name} ({nickname}) : บิลถัดไป {status}\n"

    @staticmethod
    def my_id(user_id: str) -> str:
        return f"User ID: {user_id}"

    @staticmethod
    def my_group(group_id: str) -> str:
        return f"Group ID: {group_id}"

    @staticmethod
    def view_slip_not_found_user(nickname: str) -> str:
        return f"❌ ไม่พบสมาชิกชื่อ '{nickname}' ในระบบค่ะ"

    @staticmethod
    def view_slip_not_found_tx(nickname: str, month_str: str, thai_year: str) -> str:
        return f"❌ ไม่พบรายการของ '{nickname}' ในเดือน {month_str} {thai_year} ค่ะ"

    @staticmethod
    def delete_not_found_user(nickname: str) -> str:
        return f"❌ ไม่พบสมาชิกชื่อ '{nickname}' ในระบบค่ะ"

    @staticmethod
    def members_list_header(count: int) -> str:
        return f"📋 รายชื่อสมาชิกทั้งหมด ({count} คน)\n"

    @staticmethod
    def status_text_header(count: int) -> str:
        return f"📊 สถานะสมาชิกทั้งหมด ({count} คน)\n"

    @staticmethod
    def pending_regis_count(count: int) -> str:
        return f"รออนุมัติสมัครสมาชิก {count} คน"

    @staticmethod
    def regis_already_processed(status_msg: str) -> str:
        return f"⚠️ คำขอสมัครสมาชิกนี้ถูก '{status_msg}' ไปเรียบร้อยแล้วค่ะ"

    @staticmethod
    def reply_regis_approved(nickname: str) -> str:
        return f"✅ อนุมัติสมาชิก '{nickname}' และเปิดเมนูสมาชิกให้เรียบร้อยแล้วค่ะ"

    @staticmethod
    def reply_regis_rejected(nickname: str) -> str:
        return f"❌ ปฏิเสธคำขอสมัครสมาชิกของ '{nickname}' เรียบร้อยค่ะ"
