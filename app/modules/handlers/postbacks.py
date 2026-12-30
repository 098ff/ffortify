import os
import time
from urllib.parse import parse_qs
from linebot.models import PostbackEvent, TextSendMessage, FlexSendMessage, ImageSendMessage
from app.messages import AdminMsg, CommonMsg, MemberMsg, OnboardingMsg
from app.modules.line_api import line_bot_api, handler, start_chat_loading
from app.modules.request_guard import request_guard
from app.setup.database import (
    get_transaction, get_user,
    get_user_transactions, get_all_member_statuses,
    get_slips_archive, soft_delete_transactions, hard_delete_transactions,
    check_is_registered, get_registration_status, is_user_approved,
    approve_registration, reject_registration, get_pending_registrations,
    has_pending_transaction
)
from app.setup.config import Config
from app.utils.date_time import get_thai_time, get_thai_month_year
from app.utils.slip_token import build_slip_url
from app.modules.payment_service import (
    approve_payment_transaction,
    reject_payment_transaction,
)
from app.ui.flex_messages import (
    create_welcome_register_flex,
    create_default_help_flex,
    create_member_status_flex,
    create_payment_guide_flex,
    create_member_help_flex,
    create_admin_members_flex,
    create_admin_member_detail_flex,
    create_admin_slip_center_flex,
    create_slip_detail_flex,
    create_delete_confirm_flex,
)


@handler.add(PostbackEvent)
def handle_postback(event):
    data = event.postback.data or ""
    parsed_qs = parse_qs(data, keep_blank_values=True)
    params = {k: v[0] for k, v in parsed_qs.items()}
    action = params.get('action')
    if not action:
        return

    user_id = getattr(event.source, "user_id", None)
    target = params.get('uid') or params.get('target_uid') or params.get('txid') or ''
    action_key = f"pb:{action}:{target}"

    with request_guard.guard(user_id, action_key) as allowed:
        if not allowed:
            return
        if getattr(event.source, "type", "user") == "user" and user_id:
            start_chat_loading(user_id)
        _dispatch_postback(event, action, user_id, params)


def _dispatch_postback(event, action, user_id, params):
    # --- Member Postback Actions ---
    if action == 'my_transactions':
        _handle_my_transactions(event, user_id)
        return

    if action == 'member_view_latest_slip':
        _handle_member_view_latest_slip(event, user_id)
        return

    if action == 'start_payment':
        _handle_start_payment(event, user_id)
        return

    if action == 'member_help':
        _handle_member_help(event, user_id)
        return

    # --- Unregistered Postback Actions ---
    if action == 'start_registration':
        _handle_start_registration(event, user_id)
        return

    if action == 'default_help':
        _handle_default_help(event, user_id)
        return

    # --- Admin Postback Actions ---
    if action == 'admin_all_status':
        _handle_admin_all_status(event, user_id)
        return

    if action == 'admin_member_detail':
        _handle_admin_member_detail(event, user_id, params)
        return

    if action == 'admin_slip_center':
        _handle_admin_slip_center(event, user_id)
        return

    if action == 'admin_view_latest_slip':
        _handle_admin_view_latest_slip(event, user_id, params)
        return

    if action == 'admin_view_tx_slip':
        _handle_admin_view_tx_slip(event, user_id, params)
        return

    if action == 'admin_prompt_delete':
        _handle_admin_prompt_delete(event, user_id, params)
        return

    if action == 'admin_delete_menu':
        _handle_admin_delete_menu(event, user_id)
        return

    if action == 'admin_view_slip_prompt':
        _handle_admin_view_slip_prompt(event, user_id)
        return

    if action == 'admin_help':
        _handle_admin_help(event, user_id)
        return

    if action == 'confirm_soft_delete':
        _handle_confirm_soft_delete(event, user_id, params)
        return

    if action == 'confirm_hard_delete':
        _handle_confirm_hard_delete(event, user_id, params)
        return

    if action == 'cancel_delete':
        _handle_cancel_delete(event, user_id, params)
        return

    if action == 'approve_regis':
        _handle_admin_approve_regis(event, user_id, params)
        return

    if action == 'reject_regis':
        _handle_admin_reject_regis(event, user_id, params)
        return

    # --- Existing Transaction Approve/Reject (Admin only) ---
    if action in ('approve', 'reject'):
        if not Config.is_admin(user_id):
            line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
            return

    tx_id = params.get('txid')
    if not tx_id:
        return

    transaction = get_transaction(tx_id)
    if not transaction:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.TX_NOT_FOUND))
        return

    if transaction['status'] != 'pending':
        status_msg = AdminMsg.STATUS_APPROVED_WORD if transaction['status'] == 'completed' else AdminMsg.STATUS_REJECTED_WORD
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.already_processed(status_msg)))
        return

    if action == 'approve':
        _process_approve(event, transaction, tx_id)
    elif action == 'reject':
        if not reject_payment_transaction(transaction, tx_id):
            line_bot_api.reply_message(
                event.reply_token,
                TextSendMessage(text=AdminMsg.already_processed(AdminMsg.STATUS_REJECTED_WORD)),
            )
            return
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.REJECT_REPLY))


def _reply_unregistered_prompt(event, user_id, default_prompt: str) -> None:
    msg = (
        OnboardingMsg.REGIS_ALREADY_PENDING
        if get_registration_status(user_id) == "pending"
        else default_prompt
    )
    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=msg))


# ============================================================
# MEMBER POSTBACK HANDLERS
# ============================================================

def _handle_my_transactions(event, user_id):
    """Member views their status & transactions via white-purple Flex Card"""
    if not check_is_registered(user_id):
        _reply_unregistered_prompt(event, user_id, OnboardingMsg.PROMPT_SIMPLE)
        return

    user = get_user(user_id)
    nickname = user.get('nickname', CommonMsg.UNKNOWN_NICKNAME)
    transactions = get_user_transactions(user_id)
    next_due = user.get('next_due_date')

    is_overdue = False
    if next_due:
        now = get_thai_time().replace(tzinfo=None)
        is_overdue = next_due <= now
        next_due_thai = CommonMsg.due_date_thai(get_thai_month_year(next_due))
    else:
        next_due_thai = CommonMsg.NO_BILL_TEXT

    flex = create_member_status_flex(
        nickname=nickname,
        next_due_thai=next_due_thai,
        is_overdue=is_overdue,
        has_pending=has_pending_transaction(user_id),
        transactions=transactions,
    )
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(alt_text=MemberMsg.status_alt_text(nickname), contents=flex),
    )


def _handle_member_view_latest_slip(event, user_id):
    """Member views their own latest slip image"""
    if not check_is_registered(user_id):
        _reply_unregistered_prompt(event, user_id, OnboardingMsg.PROMPT_SIMPLE)
        return

    user = get_user(user_id)
    nickname = user.get('nickname', CommonMsg.UNKNOWN_NICKNAME) if user else CommonMsg.UNKNOWN_NICKNAME
    txs = get_user_transactions(user_id)
    latest_with_slip = next((tx for tx in txs if tx.get("slip_id")), None)
    if not latest_with_slip:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.SLIP_NO_SLIP))
        return

    base_url = os.environ.get("BASE_URL", "http://localhost:8000")
    image_url = build_slip_url(base_url, latest_with_slip['slip_id'])
    line_bot_api.reply_message(
        event.reply_token,
        [
            ImageSendMessage(original_content_url=image_url, preview_image_url=image_url),
            FlexSendMessage(
                alt_text=MemberMsg.LATEST_SLIP_ALT_TEXT,
                contents=create_slip_detail_flex(nickname, latest_with_slip, allow_admin_actions=False),
            ),
        ],
    )


def _handle_start_payment(event, user_id):
    """Member initiates payment flow via Rich Menu (Flex Guide)"""
    if not check_is_registered(user_id):
        _reply_unregistered_prompt(event, user_id, OnboardingMsg.PROMPT_WITH_FORMAT)
        return

    user = get_user(user_id)
    nickname = user.get('nickname') if user else None
    flex = create_payment_guide_flex(step=1, nickname=nickname)
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(alt_text=MemberMsg.PAY_STEP1_ALT_TEXT, contents=flex),
    )


def _handle_member_help(event, user_id):
    """Member views available actions as a Flex Card"""
    flex = create_member_help_flex()
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(alt_text=MemberMsg.HELP_ALT_TEXT, contents=flex),
    )


# ============================================================
# ADMIN POSTBACK HANDLERS (2-BUTTON RICH MENU: สมาชิก | ดูสลิป)
# ============================================================

def _handle_admin_all_status(event, user_id):
    """Admin views interactive member list Flex Message"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    statuses = get_all_member_statuses()
    pending_regs = get_pending_registrations()
    flex = create_admin_members_flex(statuses, pending_registrations=pending_regs)
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(alt_text=AdminMsg.MEMBERS_ALT_TEXT, contents=flex),
    )


def _handle_admin_member_detail(event, user_id, params):
    """Admin clicks a member name to inspect details, next due amount, slip & delete"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    target_uid = params.get('uid')
    if not target_uid:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.MISSING_DATA))
        return

    statuses = get_all_member_statuses()
    member_info = next((m for m in statuses if m.get("user_id") == target_uid), None)
    if not member_info:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.USER_NOT_FOUND))
        return

    flex = create_admin_member_detail_flex(member_info)
    nick = member_info.get("nickname", CommonMsg.UNKNOWN_NICKNAME)
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(alt_text=AdminMsg.member_detail_alt_text(nick), contents=flex),
    )


def _handle_admin_slip_center(event, user_id):
    """Admin opens Slip Center Flex (Pending approvals + Member slip lookup)"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    pending_slips = get_slips_archive(status="pending")
    statuses = get_all_member_statuses()
    flex = create_admin_slip_center_flex(pending_slips, statuses)
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(alt_text=AdminMsg.SLIP_CENTER_ALT_TEXT, contents=flex),
    )


def _send_admin_slip_response(event, nickname, tx_data):
    slip_id = tx_data.get("slip_id")
    if not slip_id:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.SLIP_NO_SLIP))
        return

    base_url = os.environ.get("BASE_URL", "http://localhost:8000")
    image_url = build_slip_url(base_url, slip_id)
    line_bot_api.reply_message(
        event.reply_token,
        [
            ImageSendMessage(original_content_url=image_url, preview_image_url=image_url),
            FlexSendMessage(
                alt_text=AdminMsg.slip_detail_alt_text(nickname),
                contents=create_slip_detail_flex(nickname, tx_data, allow_admin_actions=True),
            ),
        ],
    )


def _handle_admin_view_latest_slip(event, user_id, params):
    """Admin views latest slip of a selected member"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    target_uid = params.get('uid')
    if not target_uid:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.MISSING_DATA))
        return

    target_user = get_user(target_uid)
    nickname = target_user.get('nickname', CommonMsg.UNKNOWN_NICKNAME) if target_user else CommonMsg.UNKNOWN_NICKNAME
    txs = get_user_transactions(target_uid)
    latest_with_slip = next((tx for tx in txs if tx.get("slip_id")), None)
    if not latest_with_slip:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.SLIP_NO_SLIP))
        return

    _send_admin_slip_response(event, nickname, latest_with_slip)


def _handle_admin_view_tx_slip(event, user_id, params):
    """Admin views slip image for a specific transaction ID"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    tx_id = params.get('txid')
    if not tx_id:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.TX_NOT_FOUND))
        return

    tx_data = get_transaction(tx_id)
    if not tx_data:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.TX_NOT_FOUND))
        return

    target_user = get_user(tx_data.get('uid'))
    nickname = target_user.get('nickname', CommonMsg.UNKNOWN_NICKNAME) if target_user else CommonMsg.UNKNOWN_NICKNAME
    _send_admin_slip_response(event, nickname, tx_data)


def _handle_admin_prompt_delete(event, user_id, params):
    """Admin taps Delete from Member Detail Flex card"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    target_uid = params.get('uid')
    if not target_uid:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.MISSING_DATA))
        return

    target_user = get_user(target_uid)
    if not target_user:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.USER_NOT_FOUND))
        return

    nickname = target_user.get("nickname", CommonMsg.UNKNOWN_NICKNAME)
    flex = create_delete_confirm_flex(nickname, target_uid)
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(alt_text=AdminMsg.DELETE_CONFIRM_ALT_TEXT, contents=flex),
    )


def _handle_admin_delete_menu(event, user_id):
    """Admin initiates delete flow via text prompt fallback"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.DELETE_MENU_PROMPT))


def _handle_admin_view_slip_prompt(event, user_id):
    """Admin initiates slip view flow via text prompt fallback"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.VIEW_SLIP_PROMPT))


def _handle_admin_help(event, user_id):
    """Admin views all available commands"""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.HELP_TEXT))


def _validate_delete_confirmation(event, user_id, params, check_exp: bool = True) -> bool:
    """Validate admin role, expiration window (10m), and single-use confirmation token."""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return False

    if check_exp:
        exp_raw = params.get('exp')
        if exp_raw:
            try:
                if time.time() > int(exp_raw):
                    line_bot_api.reply_message(
                        event.reply_token, TextSendMessage(text=AdminMsg.DELETE_EXPIRED_REPLY)
                    )
                    return False
            except ValueError:
                line_bot_api.reply_message(
                    event.reply_token, TextSendMessage(text=AdminMsg.DELETE_EXPIRED_REPLY)
                )
                return False

    cid = params.get('cid')
    if cid and not request_guard.consume_once(cid):
        line_bot_api.reply_message(
            event.reply_token, TextSendMessage(text=AdminMsg.DELETE_ALREADY_CONSUMED_REPLY)
        )
        return False

    return True


def _handle_cancel_delete(event, user_id, params):
    """Cancel delete and invalidate that confirmation card."""
    if not _validate_delete_confirmation(event, user_id, params, check_exp=False):
        return
    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.CANCEL_DELETE_REPLY))


def _handle_confirm_soft_delete(event, user_id, params):
    """Soft delete (mark as deleted)"""
    if not _validate_delete_confirmation(event, user_id, params, check_exp=True):
        return

    target_uid = params.get('target_uid')
    if not target_uid:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.MISSING_DATA))
        return

    target_user = get_user(target_uid)
    target_name = target_user.get('nickname', CommonMsg.UNKNOWN_NICKNAME) if target_user else CommonMsg.UNKNOWN_NICKNAME

    count = soft_delete_transactions(target_uid)
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=AdminMsg.soft_delete_success(target_name, count))
    )


def _handle_confirm_hard_delete(event, user_id, params):
    """Hard delete (permanent removal from MongoDB)"""
    if not _validate_delete_confirmation(event, user_id, params, check_exp=True):
        return

    target_uid = params.get('target_uid')
    if not target_uid:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.MISSING_DATA))
        return

    target_user = get_user(target_uid)
    target_name = target_user.get('nickname', CommonMsg.UNKNOWN_NICKNAME) if target_user else CommonMsg.UNKNOWN_NICKNAME

    count = hard_delete_transactions(target_uid)
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=AdminMsg.hard_delete_success(target_name, count))
    )


# ============================================================
# APPROVE & UNREGISTERED HANDLERS
# ============================================================

def _process_approve(event, tx_data, tx_id):
    thai_date_str = approve_payment_transaction(tx_data, tx_id)
    if thai_date_str is None:
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=AdminMsg.already_processed(AdminMsg.STATUS_APPROVED_WORD)),
        )
        return
    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.reply_approved(thai_date_str)))


def _handle_admin_approve_regis(event, user_id, params):
    """Admin approves a pending registration request and links Member Rich Menu."""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    target_uid = params.get("uid")
    if not target_uid:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.MISSING_DATA))
        return

    target_user = get_user(target_uid)
    if not target_user:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.USER_NOT_FOUND))
        return

    if is_user_approved(target_user):
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=AdminMsg.regis_already_processed(AdminMsg.STATUS_APPROVED_WORD)),
        )
        return

    if target_user.get("registration_status") == "rejected":
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=AdminMsg.regis_already_processed(AdminMsg.STATUS_REJECTED_WORD)),
        )
        return

    if not approve_registration(target_uid):
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=AdminMsg.regis_already_processed(AdminMsg.STATUS_APPROVED_WORD)),
        )
        return

    try:
        from app.modules.rich_menu import link_member_menu
        link_member_menu(target_uid)
    except Exception as e:
        print(f"Rich Menu link on registration approval error (non-critical): {e}")

    nickname = target_user.get("nickname", CommonMsg.UNKNOWN_NICKNAME)
    try:
        line_bot_api.push_message(
            target_uid,
            TextSendMessage(text=OnboardingMsg.registration_approved_push(nickname)),
        )
    except Exception as e:
        print(f"Push registration approve notify error (non-critical): {e}")

    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=AdminMsg.reply_regis_approved(nickname)),
    )


def _handle_admin_reject_regis(event, user_id, params):
    """Admin rejects a pending registration request."""
    if not Config.is_admin(user_id):
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.ONLY_ADMIN))
        return

    target_uid = params.get("uid")
    if not target_uid:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=AdminMsg.MISSING_DATA))
        return

    target_user = get_user(target_uid)
    if not target_user:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=CommonMsg.USER_NOT_FOUND))
        return

    if is_user_approved(target_user):
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=AdminMsg.regis_already_processed(AdminMsg.STATUS_APPROVED_WORD)),
        )
        return

    if target_user.get("registration_status") == "rejected" or not reject_registration(target_uid):
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=AdminMsg.regis_already_processed(AdminMsg.STATUS_REJECTED_WORD)),
        )
        return

    nickname = target_user.get("nickname", CommonMsg.UNKNOWN_NICKNAME)
    try:
        line_bot_api.push_message(
            target_uid,
            TextSendMessage(text=OnboardingMsg.REGISTRATION_REJECTED_PUSH),
        )
    except Exception as e:
        print(f"Push registration reject notify error (non-critical): {e}")

    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=AdminMsg.reply_regis_rejected(nickname)),
    )


def _relink_registered_menu_if_needed(event, user_id):
    """If user is already registered or pending approval, refresh menu or inform them."""
    if Config.is_admin(user_id) or check_is_registered(user_id):
        try:
            from app.modules.rich_menu import link_admin_menu, link_member_menu
            if Config.is_admin(user_id):
                link_admin_menu()
            else:
                link_member_menu(user_id)
        except Exception as e:
            print(f"Rich Menu re-link error (non-critical): {e}")
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=OnboardingMsg.ALREADY_REGISTERED))
        return True
    if get_registration_status(user_id) == "pending":
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=OnboardingMsg.REGIS_ALREADY_PENDING))
        return True
    return False


def _handle_start_registration(event, user_id):
    """Sends white-purple registration Flex card to unregistered users"""
    if _relink_registered_menu_if_needed(event, user_id):
        return
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(
            alt_text=OnboardingMsg.REGIS_FLEX_ALT_TEXT,
            contents=create_welcome_register_flex(),
        ),
    )


def _handle_default_help(event, user_id):
    """Provides white-purple Flex help card on how to register"""
    if _relink_registered_menu_if_needed(event, user_id):
        return
    line_bot_api.reply_message(
        event.reply_token,
        FlexSendMessage(
            alt_text=OnboardingMsg.HELP_ALT_TEXT,
            contents=create_default_help_flex(),
        ),
    )
