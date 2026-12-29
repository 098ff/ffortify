from linebot.models import TextSendMessage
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
from app.messages.no_param import REJECT_PUSH_MSG
from app.messages.with_param import admin_push_approved


def approve_payment_transaction(tx_data: dict, tx_id: str) -> str:
    """Approve a pending payment transaction, update user's due date, and notify the member."""
    user_id = tx_data["uid"]
    months = int(tx_data["cnt_month"])
    billing_txt = tx_data["billing"]

    new_due_date = calculate_next_due_date_from_text(billing_txt, months)
    if not new_due_date:
        user_record = get_user(user_id)
        current_due = user_record.get("next_due_date") if user_record else None
        new_due_date = calculate_next_bill_date(current_due, months)

    update_user_payment(user_id, tx_id, new_due_date)
    complete_transaction(tx_id)

    thai_year = new_due_date.year + 543
    thai_month = THAI_MONTHS[new_due_date.month - 1]
    thai_date_str = f"13 {thai_month} {str(thai_year)[2:]}"

    try:
        line_bot_api.push_message(
            user_id, TextSendMessage(text=admin_push_approved(thai_date_str))
        )
    except Exception as exc:
        print(f"Push approve notify error (non-critical): {exc}")

    return thai_date_str


def reject_payment_transaction(tx_data: dict, tx_id: str) -> None:
    """Reject a pending payment transaction and notify the member."""
    reject_transaction(tx_id)
    try:
        line_bot_api.push_message(
            tx_data["uid"], TextSendMessage(text=REJECT_PUSH_MSG)
        )
    except Exception as exc:
        print(f"Push reject notify error (non-critical): {exc}")
