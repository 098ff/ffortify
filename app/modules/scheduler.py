from apscheduler.schedulers.background import BackgroundScheduler
from linebot.models import FlexSendMessage, TextSendMessage
from app.messages import CommonMsg, SchedulerMsg
from app.modules.line_api import line_bot_api
from app.setup.database import get_all_registered_users, cleanup_expired_slips
from app.setup.config import Config
from app.ui.flex_messages import create_group_overdue_flex, create_group_reminder_flex
from app.utils.date_time import get_thai_time

scheduler = BackgroundScheduler(timezone="Asia/Bangkok")


def monthly_reminder() -> bool:
    if not Config.GROUP_ID_TO_ALERT:
        return False

    try:
        if Config.LINE_BOT_BASIC_ID:
            msg = FlexSendMessage(
                alt_text=SchedulerMsg.REMINDER_ALT_TEXT,
                contents=create_group_reminder_flex(),
            )
        else:
            msg = TextSendMessage(text=SchedulerMsg.MONTHLY_REMINDER)

        line_bot_api.push_message(Config.GROUP_ID_TO_ALERT, msg)
        print("Reminder sent.")
        return True
    except Exception as e:
        print(f"Reminder Error: {e}")
        return False


def send_group_overdue_alert(unpaid_users: list) -> bool:
    if not Config.GROUP_ID_TO_ALERT or not unpaid_users:
        return False

    try:
        if Config.LINE_BOT_BASIC_ID:
            msg = FlexSendMessage(
                alt_text=SchedulerMsg.OVERDUE_ALT_TEXT,
                contents=create_group_overdue_flex(unpaid_users),
            )
        else:
            msg = TextSendMessage(text=SchedulerMsg.month_end_overdue(unpaid_users))

        line_bot_api.push_message(Config.GROUP_ID_TO_ALERT, msg)
        return True
    except Exception as e:
        print(f"Month-end Check Error: {e}")
        return False


def month_end_check() -> bool:
    if not Config.GROUP_ID_TO_ALERT:
        return False

    now = get_thai_time().replace(tzinfo=None)
    unpaid_users = []

    for user in get_all_registered_users():
        if user.get("next_due_date") and user["next_due_date"] <= now:
            unpaid_users.append(user.get("nickname", CommonMsg.UNKNOWN_NICKNAME))

    return send_group_overdue_alert(unpaid_users)


def start_scheduler():
    """Start scheduler only once"""
    if scheduler.running:
        return

    scheduler.add_job(monthly_reminder, "cron", day=13, hour=9, minute=0)
    scheduler.add_job(month_end_check, "cron", day=28, hour=18, minute=0)
    scheduler.add_job(cleanup_expired_slips, "interval", hours=1)

    scheduler.start()
    print("Scheduler started")


def shutdown_scheduler():
    """Gracefully shutdown scheduler"""
    if scheduler.running:
        scheduler.shutdown()
        print("Scheduler stopped")
