class ValidationMsg:
    """Validation and command-format error messages."""

    # Registration (#regis)
    REGIS_MISSING_DATA = "ข้อมูลไม่ครบถ้วนค่ะ ดูตัวอย่างการพิมพ์ด้านล่างได้เลยนะคะ 👇🏼"
    REGIS_NAME_INCOMPLETE = "รบกวนพิมพ์ 'ชื่อ' และ 'นามสกุล' ให้ครบด้วยนะคะ (มีเว้นวรรค)"
    REGIS_INVALID_PHONE = "เบอร์โทรไม่ถูกต้อง กรุณากรอกตัวเลข 9–10 หลักนะคะ"
    REGIS_INVALID_EMAIL = "รูปแบบอีเมลไม่ถูกต้อง ตัวอย่าง: example@gmail.com"

    # Slip submission (#โอน)
    SLIP_MISSING_DATA = (
        "❌ ข้อมูลไม่ครบถ้วนค่ะ กรุณาพิมพ์แยกบรรทัดตามตัวอย่างนะคะ:\n\n"
        "#โอน\n[ชื่อเล่น]\n[จำนวนเงิน]\n[จำนวนเดือน]\n[ช่วงเดือน]"
    )
    SLIP_INVALID_AMOUNT = "❌ จำนวนเงินต้องเป็นตัวเลขนะคะ"
    SLIP_NON_POSITIVE_AMOUNT = "❌ จำนวนเงินต้องมากกว่า 0 บาทนะคะ"
    SLIP_INVALID_MONTHS = "❌ จำนวนเดือนต้องเป็นตัวเลขจำนวนเต็มนะคะ"
    SLIP_NON_POSITIVE_MONTHS = "❌ จำนวนเดือนต้องมากกว่า 0 เดือนนะคะ"
    SLIP_PENDING_EXISTS = "⏳ มีรายการที่รอตรวจสอบอยู่แล้วค่ะ รอแอดมินเช็กสักครู่นะคะ"
    SLIP_SAVE_ERROR = "เกิดข้อผิดพลาดในการบันทึกรูป ลองส่งใหม่อีกครั้งนะคะ"
    SLIP_NICKNAME_MISMATCH = "❌ ชื่อเล่นไม่ตรงกับที่ลงทะเบียนไว้นะคะ"
    SLIP_INVALID_DATE = "❌ รูปแบบเดือนไม่ถูกต้องนะคะ (เช่น 'ม.ค. 68' หรือ 'ม.ค. 68 - มี.ค. 68')"
    SLIP_MISSING_IMAGE = "⚠️ ยังไม่พบรูปสลิปนะคะ รบกวนส่งรูปสลิปมาก่อนค่ะ"

    # Admin command format errors
    ADMIN_VIEW_SLIP_USAGE = (
        "❌ กรุณาระบุข้อมูลให้ครบด้วยนะคะ\n\n"
        "รูปแบบ: #ดูสลิป [ชื่อเล่น] [เดือน] [ปี]\n"
        "ตัวอย่าง: #ดูสลิป ชาย ม.ค. 68"
    )
    ADMIN_VIEW_SLIP_FORMAT = "❌ รูปแบบเดือน/ปีไม่ถูกต้องนะคะ\nตัวอย่าง: ม.ค. 68, ก.พ. 69"
    ADMIN_VIEW_SLIP_INVALID_MONTH = "❌ เดือนที่ระบุไม่ถูกต้องนะคะ"
    ADMIN_DELETE_USAGE = (
        "❌ กรุณาระบุชื่อเล่นสมาชิกด้วยนะคะ\n\n"
        "รูปแบบ: #ลบประวัติ [ชื่อเล่น]\n"
        "ตัวอย่าง: #ลบประวัติ ชาย"
    )
    ADMIN_CHECK_USAGE = "❌ คำสั่งไม่ถูกต้องนะคะ ตัวอย่าง: #check ชาย"

    @staticmethod
    def regis_nickname_taken(nickname: str) -> str:
        return f"❌ ชื่อเล่น '{nickname}' มีคนใช้แล้วนะคะ ลองใช้ชื่ออื่นดูค่ะ"

    @staticmethod
    def regis_error_prompt(err_msg: str) -> str:
        return (
            f"❌ {err_msg}\n\n"
            "ตัวอย่างการพิมพ์:\n"
            "#regis\n"
            "สมชาย ใจดี\n"
            "ชาย\n"
            "0800000000\n"
            "example@gmail.com"
        )

    @staticmethod
    def slip_billing_month_mismatch(expected_months: int, diff_months: int) -> str:
        return f"⚠️ จำนวนเดือนไม่ตรงกันนะคะ!\n\nแจ้งจ่าย {expected_months} เดือน\nแต่นับช่วงเวลาได้ {diff_months} เดือนค่ะ"

    @staticmethod
    def slip_billing_unclear(expected_months: int) -> str:
        return (
            f"⚠️ ข้อมูลไม่ชัดเจนนะคะ\n\n"
            f"แจ้งจ่าย {expected_months} เดือน แต่ระบุมาแค่เดือนเดียวค่ะ\n\n"
            f"(ถ้าระบุเป็นช่วง ให้ใช้ขีดคั่น เช่น 'ม.ค. 68 - มี.ค. 68')"
        )

    @staticmethod
    def slip_duplicate(paid_str: str) -> str:
        return (
            f"❌ รอบนี้จ่ายไปแล้วค่ะ!\n\n"
            f"ข้อมูลล่าสุดพี่จ่ายถึงรอบเดือน {paid_str} แล้วนะคะ"
        )
