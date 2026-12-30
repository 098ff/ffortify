class CommonMsg:
    """Shared brand labels, status badges, and generic system messages."""

    BRAND_BADGE = "N'FOII SPOTIFY BOT"
    PLAN_NAME = "Spotify Family Plan"

    # Status badges
    STATUS_PENDING = "⏳ รอตรวจ"
    STATUS_PENDING_FULL = "⏳ รอตรวจสอบ"
    STATUS_PENDING_ADMIN_REVIEW = "⏳ รอแอดมินตรวจสอบ"
    STATUS_OVERDUE = "🔴 ค้างชำระ"
    STATUS_OVERDUE_DUE = "🔴 เลยกำหนดชำระ"
    STATUS_NORMAL = "🟢 ปกติ"
    STATUS_APPROVED = "✅ อนุมัติแล้ว"
    STATUS_REJECTED = "❌ ปฏิเสธ"
    STATUS_NO_BILL = "⚪ ยังไม่มีรอบบิล"

    NO_BILL_TEXT = "ยังไม่มีรอบบิล"
    NO_DATA_TEXT = "ยังไม่มีข้อมูล"
    UNKNOWN_NICKNAME = "ไม่ทราบ"

    # Shared errors & buttons
    SYSTEM_ERROR = "เกิดข้อผิดพลาดชั่วคราว ลองใหม่อีกครั้งนะคะ"
    USER_NOT_FOUND = "❌ ไม่พบข้อมูลสมาชิกในระบบค่ะ"
    TX_NOT_FOUND = "❌ ไม่พบข้อมูลรายการนี้ค่ะ"
    BTN_CANCEL = "❌ ยกเลิก"

    @staticmethod
    def plan_rate_summary(monthly_price: float) -> str:
        return f"ค่าบริการ ฿{monthly_price:g} / เดือน\nตัดรอบบิลทุกวันที่ 13 ของเดือน"

    @staticmethod
    def currency(amount) -> str:
        disp = f"{amount:g}" if isinstance(amount, float) else str(amount)
        return f"฿{disp}"

    @staticmethod
    def months_count(months) -> str:
        return f"{months} เดือน"

    @staticmethod
    def people_count(count: int) -> str:
        return f"{count} คน"

    @staticmethod
    def pending_items_count(count: int) -> str:
        return f"รอตรวจสอบ {count} รายการ"

    @staticmethod
    def due_date_thai(month_year_str: str) -> str:
        return f"13 {month_year_str}"
