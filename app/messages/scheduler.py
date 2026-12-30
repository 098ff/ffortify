class SchedulerMsg:
    """Automated reminder messages triggered by APScheduler."""

    MONTHLY_REMINDER = "📢 วันที่ 13 แล้วนะคะ อย่าลืมโอนค่า Spotify กันน้า 🎧"

    @staticmethod
    def month_end_overdue(unpaid_names: list) -> str:
        return "⚠️ สิ้นเดือนแล้วนะคะ มียอดค้างชำระจาก:\n" + "\n".join(unpaid_names)
