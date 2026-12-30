from typing import Optional
from linebot.models import TextSendMessage
from app.messages import MemberMsg
from app.modules.line_api import line_bot_api
from app.setup.database import (
    get_user,
    update_user_payment,
    complete_transaction,
    reject_transaction,
)
from app.utils.date_time import (
    calculate_next_due_date_from_text,
    calculate_next_bill_date,
    THAI_MONTHS,
)


def approve_payment_transaction(tx_data: dict, tx_id: str) -> Optional[str]:
    """
    Atomically approve a pending payment transaction, update user's due date, and notify member.
    Returns formatted Thai due date, or None if already processed concurrently.
    """
    if not complete_transaction(tx_id):
        return None

    user_id = tx_data["uid"]
    months = int(tx_data["cnt_month"])
    billing_txt = tx_data["billing"]

    new_due_date = calculate_next_due_date_from_text(billing_txt, months)
    if not new_due_date:
        user_record = get_user(user_id)
        current_due = user_record.get("next_due_date") if user_record else None
        new_due_date = calculate_next_bill_date(current_due, months)

    update_user_payment(user_id, tx_id, new_due_date)

    thai_year = new_due_date.year + 543
    thai_month = THAI_MONTHS[new_due_date.month - 1]
    thai_date_str = f"13 {thai_month} {str(thai_year)[2:]}"

    try:
        line_bot_api.push_message(
            user_id, TextSendMessage(text=MemberMsg.payment_approved_push(thai_date_str))
        )
    except Exception as exc:
        print(f"Push approve notify error (non-critical): {exc}")

    return thai_date_str


def reject_payment_transaction(tx_data: dict, tx_id: str) -> bool:
    """
    Atomically reject a pending payment transaction and notify member.
    Returns False if already processed concurrently.
    """
    if not reject_transaction(tx_id):
        return False

    try:
        line_bot_api.push_message(
            tx_data["uid"], TextSendMessage(text=MemberMsg.PAYMENT_REJECTED_PUSH)
        )
    except Exception as exc:
        print(f"Push reject notify error (non-critical): {exc}")

    return True
