class SchedulerMsg:
    """Automated reminder messages & Flex copy triggered by APScheduler."""

    MONTHLY_REMINDER = "📢 วันที่ 13 แล้วนะคะ อย่าลืมโอนค่า Spotify กันน้า 🎧"

    # Group Flex Cards
    REMINDER_BADGE = "แจ้งเตือนรอบบิลประจำเดือน"
    REMINDER_TITLE = "วันที่ 13 แล้วนะคะ 🎧"
    REMINDER_DESC = "อย่าลืมโอนค่า Spotify รอบเดือนนี้และส่งสลิปให้น้องฝอยในแชทส่วนตัวนะคะ"
    REMINDER_ALT_TEXT = "📢 แจ้งเตือนชำระค่า Spotify ประจำเดือน"

    OVERDUE_BADGE = "แจ้งเตือนยอดค้างชำระสิ้นเดือน"
    OVERDUE_TITLE = "สิ้นเดือนแล้วนะคะ ⚠️"
    OVERDUE_DESC = "มียอดค้างชำระจากรายชื่อด้านล่าง รบกวนโอนและส่งสลิปในแชทส่วนตัวนะคะ"
    OVERDUE_ALT_TEXT = "⚠️ แจ้งเตือนยอดค้างชำระสิ้นเดือน"

    BTN_OPEN_BOT_CHAT = "💬 ส่งสลิปในแชทส่วนตัว"

    @staticmethod
    def month_end_overdue(unpaid_names: list) -> str:
        return "⚠️ สิ้นเดือนแล้วนะคะ มียอดค้างชำระจาก:\n" + "\n".join(unpaid_names)
