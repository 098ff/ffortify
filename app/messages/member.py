class MemberMsg:
    """Messages & Flex labels for registered members."""

    # Status card
    STATUS_BADGE = "สถานะสมาชิกของฉัน"
    STATUS_LBL_STATUS = "สถานะ"
    STATUS_LBL_NEXT_DUE = "รอบบิลถัดไป"
    STATUS_LBL_MONTHLY_PRICE = "ยอดต่อเดือน"
    STATUS_TX_SECTION = "รายการล่าสุด"
    STATUS_NO_TX = "ยังไม่มีรายการโอนในระบบค่ะ"
    LATEST_SLIP_ALT_TEXT = "สลิปล่าสุดของฉัน"

    # Payment guide & submission
    PAY_STEP1_BADGE = "ส่งสลิปชำระเงิน"
    PAY_STEP1_TITLE = "แจ้งโอนค่า Spotify 💸"
    PAY_STEP1_DESC = "1️⃣ ส่งรูปสลิปเข้ามาในแชทนี้ก่อนนะคะ\n2️⃣ แล้วกดปุ่มกรอกรายละเอียด #โอน ด้านล่างค่ะ"
    PAY_STEP1_ALT_TEXT = "ขั้นตอนส่งสลิปชำระเงิน"
    PAY_STEP1_TEXT = (
        "ส่งสลิปโอนเงินได้เลยค่ะ 🧾\n"
        "1. ส่ง \"รูปสลิป\" เข้ามาในแชทนี้ก่อนนะคะ\n"
        "2. แล้วค่อยกรอกรายละเอียด #โอน ตามขั้นตอนถัดไปค่ะ"
    )

    PAY_STEP2_BADGE = "ขั้นตอนที่ 2 / 2"
    PAY_STEP2_TITLE = "ได้รับรูปสลิปแล้วค่ะ 📥"
    PAY_STEP2_DESC = "กดปุ่มด้านล่างเพื่อกรอกรายละเอียด #โอน แล้วแก้ไขยอดเงิน/จำนวนเดือนก่อนส่งได้เลยนะคะ"
    PAY_STEP2_ALT_TEXT = "ได้รับสลิปแล้ว! กรอกรายละเอียด #โอน"
    PAY_STEP2_TEXT = (
        "ได้รับรูปสลิปแล้วค่ะ 📥\n\n"
        "พิมพ์รายละเอียดแยกบรรทัดตามนี้นะคะ:\n\n"
        "#โอน\n"
        "[ชื่อเล่น]\n"
        "[จำนวนเงิน]\n"
        "[จำนวนเดือน]\n"
        "[ช่วงเดือน]\n\n"
        "ตัวอย่าง:\n"
        "#โอน\n"
        "ชาย\n"
        "41.50\n"
        "2\n"
        "ธ.ค. 68 - ม.ค. 69"
    )

    PAY_EXAMPLE_HEADER = "ตัวอย่างรายละเอียด #โอน:"
    PAY_EXAMPLE_STEP1 = "#โอน\nชาย\n41.50\n2\nธ.ค. 68 - ม.ค. 69"
    PAY_SUBMISSION_SUCCESS = "✅ น้องฝอยบันทึกข้อมูลเรียบร้อยค่ะ! รอแอดมินตรวจสอบสักครู่นะคะ ⏳"
    PAYMENT_REJECTED_PUSH = "❌ ยอดโอนไม่ผ่านการตรวจสอบนะคะ ทักแชทสอบถามแอดมินได้เลยค่ะ"

    # Member help card
    HELP_BADGE = "คู่มือสำหรับสมาชิก"
    HELP_TITLE = "ใช้งานง่าย ๆ ผ่านเมนูด้านล่าง 💡"
    HELP_ITEMS = (
        "• 📋 ดูรายการ — เช็กวันครบกำหนดและสลิปเก่า",
        "• 💸 ส่งสลิป — ส่งรูปสลิปแล้วพิมพ์ #โอน",
        "• ⏳ รอตรวจสอบ — แอดมินรับยอดแล้วบอทจะแจ้งทันที",
    )
    HELP_ALT_TEXT = "คู่มือใช้งานสำหรับสมาชิก"
    HELP_TEXT = (
        "💡 คู่มือใช้งานสำหรับสมาชิก 💡\n\n"
        "🎛️ กดใช้งานผ่านเมนูด้านล่างได้เลยค่ะ:\n"
        "[ ดูรายการ | ส่งสลิป | คำสั่ง ]\n\n"
        "⌨️ คำสั่งพิมพ์ข้อความ:\n\n"
        "• #regis — ลงทะเบียนสมาชิก\n"
        "• #โอน — แจ้งโอนเงิน (ส่งรูปสลิปก่อนนะคะ)\n\n"
        "📌 4 ขั้นตอนจ่ายเงินง่าย ๆ:\n"
        "1️⃣ กดปุ่ม [💸 ส่งสลิป] ในเมนู\n"
        "2️⃣ ส่งรูปสลิปการโอนเงินเข้ามา\n"
        "3️⃣ พิมพ์คำสั่ง #โอน พร้อมรายละเอียด\n"
        "4️⃣ รอแอดมินตรวจสอบและรับยอดได้เลยค่ะ ✅"
    )

    # Legacy text transaction list labels
    TX_LIST_PAID_HEADER = "✅ จ่ายแล้ว:"
    TX_LIST_PENDING_HEADER = "\n⏳ รอตรวจสอบ:"
    TX_LIST_NO_APPROVED = "ยังไม่มีรายการที่ผ่านการอนุมัติค่ะ"

    # UI Buttons
    BTN_SEND_SLIP = "💸 ส่งสลิปแจ้งโอน"
    BTN_SEND_SLIP_SHORT = "💸 ส่งสลิป"
    BTN_VIEW_LIST = "📋 ดูรายการ"
    BTN_VIEW_LATEST_SLIP = "🧾 ดูสลิปล่าสุด"
    BTN_FILL_TRANSFER = "✍️ กรอกรายละเอียด #โอน"

    @staticmethod
    def status_title(nickname: str) -> str:
        return f"พี่{nickname}"

    @staticmethod
    def status_alt_text(nickname: str) -> str:
        return f"สถานะและรายการของพี่{nickname}"

    @staticmethod
    def tx_row_amount(disp_amt: str, months) -> str:
        return f"฿{disp_amt} ({months} ด.)"

    @staticmethod
    def tx_row_label(is_paid: bool, disp_amt: str, months) -> str:
        icon = "✅" if is_paid else "⏳"
        return f"{icon} ฿{disp_amt} ({months} ด.)"

    @staticmethod
    def pay_example_step2(nick_placeholder: str) -> str:
        return f"#โอน\n{nick_placeholder}\n41.50\n2\nธ.ค. 69 - ม.ค. 70"

    @staticmethod
    def pay_prefill(nick_placeholder: str) -> str:
        return f"#โอน\n{nick_placeholder}\n41.50\n1\nม.ค. 70"

    @staticmethod
    def payment_approved_push(thai_date_str: str) -> str:
        return f"✅ แอดมินรับยอดเรียบร้อยแล้วค่ะ!\n(รอบบิลถัดไป: {thai_date_str})"

    @staticmethod
    def tx_list_empty(nickname: str) -> str:
        return f"📋 พี่{nickname}ยังไม่มีรายการชำระเงินค่ะ"

    @staticmethod
    def tx_list_header(nickname: str) -> str:
        return f"📋 รายการของพี่{nickname}\n"

    @staticmethod
    def tx_list_entry(disp_amt: str, months, billing: str) -> str:
        return f"  💰 ฿{disp_amt} ({months} เดือน) - {billing}"
