from apscheduler.schedulers.background import BackgroundScheduler
from linebot.models import TextSendMessage
from app.modules.line_api import line_bot_api
from app.setup.database import get_all_registered_users, cleanup_expired_slips
from app.setup.config import Config
from app.utils.date_time import get_thai_time
from app.messages.no_param import MONTHLY_REMINDER_MSG
from app.messages.with_param import scheduler_month_end_overdue

scheduler = BackgroundScheduler(timezone="Asia/Bangkok")


def monthly_reminder():
    if not Config.GROUP_ID_TO_ALERT:
        return

    try:
        line_bot_api.push_message(
            Config.GROUP_ID_TO_ALERT,
            TextSendMessage(text=MONTHLY_REMINDER_MSG)
        )
        print("Reminder sent.")
    except Exception as e:
        print(f"Reminder Error: {e}")


def month_end_check():
    if not Config.GROUP_ID_TO_ALERT:
        return

    now = get_thai_time().replace(tzinfo=None)
    unpaid_users = []

    for user in get_all_registered_users():
        if user.get("next_due_date") and user["next_due_date"] <= now:
            unpaid_users.append(user.get("nickname", "Unknown"))

    if unpaid_users:
        try:
            msg = scheduler_month_end_overdue(unpaid_users)
            line_bot_api.push_message(
                Config.GROUP_ID_TO_ALERT,
                TextSendMessage(text=msg)
            )
        except Exception as e:
            print(f"Month-end Check Error: {e}")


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