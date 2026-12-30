import time
import uuid
from urllib.parse import quote
from app.messages import AdminMsg, CommonMsg, MemberMsg, OnboardingMsg, SchedulerMsg
from app.setup.config import Config
from app.utils.date_time import get_thai_month_year

# Clean White & Purple Palette
WHITE = "#FFFFFF"
SOFT_BG = "#F7F5FC"
PURPLE_BADGE_BG = "#EDE9FE"
PURPLE_PRIMARY = "#7C3AED"
PURPLE_DARK = "#6D28D9"
TEXT_MAIN = "#1F1B2E"
TEXT_MUTED = "#6B7280"
BORDER_SOFT = "#E9E2F5"
GREEN = "#059669"
GREEN_SOFT_BG = "#ECFDF5"
RED = "#DC2626"
RED_SOFT_BG = "#FEF2F2"
AMBER = "#D97706"
AMBER_SOFT_BG = "#FFFBEB"


def _oa_prefill_action(label: str, prefill_text: str, fallback_data: str) -> dict:
    """Create a LINE URI action that pre-fills chat input when LINE_BOT_BASIC_ID is set."""
    bot_id = (Config.LINE_BOT_BASIC_ID or "").strip()
    if bot_id:
        if not bot_id.startswith("@"):
            bot_id = f"@{bot_id}"
        return {
            "type": "uri",
            "label": label,
            "uri": f"https://line.me/R/oaMessage/{bot_id}/?{quote(prefill_text)}",
        }
    return {
        "type": "postback",
        "label": label,
        "data": fallback_data,
    }


def _oa_chat_action(label: str) -> dict:
    """Create a LINE deep-link URI to jump straight to 1-on-1 chat with the bot."""
    bot_id = (Config.LINE_BOT_BASIC_ID or "").strip()
    if bot_id:
        if not bot_id.startswith("@"):
            bot_id = f"@{bot_id}"
        return {
            "type": "uri",
            "label": label,
            "uri": f"https://line.me/R/ti/p/{bot_id}",
        }
    return {
        "type": "postback",
        "label": label,
        "data": "action=start_payment",
    }


def _header_badge(text: str) -> dict:
    return {
        "type": "text",
        "text": text,
        "weight": "bold",
        "color": PURPLE_PRIMARY,
        "size": "xs",
    }


def _kv_row(label: str, value: str, value_color: str = TEXT_MAIN, bold: bool = False) -> dict:
    return {
        "type": "box",
        "layout": "horizontal",
        "contents": [
            {"type": "text", "text": label, "size": "sm", "color": TEXT_MUTED, "flex": 2},
            {
                "type": "text",
                "text": str(value) if value else "-",
                "size": "sm",
                "color": value_color,
                "weight": "bold" if bold else "regular",
                "align": "end",
                "flex": 3,
                "wrap": True,
            },
        ],
    }


def _member_status_meta(m: dict) -> tuple:
    """Return (badge_text, color_hex) for a member status entry."""
    if m.get("has_pending"):
        return (CommonMsg.STATUS_PENDING, AMBER)
    if m.get("is_overdue"):
        return (CommonMsg.STATUS_OVERDUE, RED)
    if m.get("next_due_date"):
        return (CommonMsg.STATUS_NORMAL, GREEN)
    return (CommonMsg.STATUS_NO_BILL, TEXT_MUTED)


# ============================================================
# DEFAULT / UNREGISTERED FLEX MESSAGES
# ============================================================

def create_welcome_register_flex() -> dict:
    """Clean white-purple welcome & registration guide Flex Bubble."""
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(CommonMsg.BRAND_BADGE),
                {"type": "text", "text": OnboardingMsg.WELCOME_TITLE, "weight": "bold", "size": "lg", "color": TEXT_MAIN, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        {"type": "text", "text": CommonMsg.PLAN_NAME, "weight": "bold", "size": "sm", "color": PURPLE_DARK},
                        {"type": "text", "text": CommonMsg.plan_rate_summary(Config.MONTHLY_PRICE), "size": "xs", "color": TEXT_MUTED, "wrap": True},
                    ],
                },
                {
                    "type": "text",
                    "text": OnboardingMsg.WELCOME_DESC,
                    "size": "sm",
                    "color": TEXT_MUTED,
                    "wrap": True,
                },
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "action": _oa_prefill_action(
                        OnboardingMsg.BTN_REGISTER,
                        OnboardingMsg.REGIS_PREFILL,
                        "action=start_registration",
                    ),
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {"type": "postback", "label": OnboardingMsg.BTN_HELP, "data": "action=default_help"},
                },
            ],
        },
    }


def create_default_help_flex() -> dict:
    """Clean white-purple onboarding guide for unregistered users."""
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(OnboardingMsg.HELP_BADGE),
                {"type": "text", "text": OnboardingMsg.HELP_TITLE, "weight": "bold", "size": "lg", "color": TEXT_MAIN, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "sm",
                    "contents": [
                        {"type": "text", "text": step, "size": "xs", "color": TEXT_MAIN, "wrap": True}
                        for step in OnboardingMsg.HELP_STEPS
                    ],
                },
                {"type": "text", "text": OnboardingMsg.HELP_FOOTER_NOTE, "size": "xs", "color": TEXT_MUTED, "wrap": True},
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "action": _oa_prefill_action(
                        OnboardingMsg.BTN_REGISTER_NOW,
                        OnboardingMsg.REGIS_PREFILL,
                        "action=start_registration",
                    ),
                }
            ],
        },
    }


# ============================================================
# MEMBER FLEX MESSAGES
# ============================================================

def create_member_status_flex(nickname: str, next_due_thai: str, is_overdue: bool, has_pending: bool, transactions: list) -> dict:
    """Member personal portal Flex Bubble (white-purple clean design)."""
    if has_pending:
        status_label, status_color = CommonMsg.STATUS_PENDING_ADMIN_REVIEW, AMBER
    elif is_overdue:
        status_label, status_color = CommonMsg.STATUS_OVERDUE_DUE, RED
    elif next_due_thai and next_due_thai != CommonMsg.NO_BILL_TEXT:
        status_label, status_color = CommonMsg.STATUS_NORMAL, GREEN
    else:
        status_label, status_color = CommonMsg.STATUS_NO_BILL, TEXT_MUTED

    visible_txs = [tx for tx in (transactions or []) if tx.get("status") != "rejected"][:5]
    tx_rows = []
    latest_slip_id = None
    for tx in visible_txs:
        if not latest_slip_id and tx.get("slip_id"):
            latest_slip_id = tx.get("slip_id")
        amt = tx.get("amount", 0)
        disp_amt = f"{amt:g}" if isinstance(amt, float) else str(amt)
        months = tx.get("cnt_month", 1)
        billing = tx.get("billing", "-")
        is_paid = tx.get("status") == "completed"
        tx_rows.append({
            "type": "box",
            "layout": "horizontal",
            "paddingAll": "8px",
            "backgroundColor": SOFT_BG,
            "cornerRadius": "md",
            "contents": [
                {
                    "type": "text",
                    "text": MemberMsg.tx_row_label(is_paid, disp_amt, months),
                    "size": "xs",
                    "weight": "bold",
                    "color": TEXT_MAIN,
                    "flex": 3,
                },
                {
                    "type": "text",
                    "text": str(billing),
                    "size": "xs",
                    "color": TEXT_MUTED,
                    "align": "end",
                    "flex": 3,
                    "wrap": True,
                },
            ],
        })

    if not tx_rows:
        tx_rows.append({"type": "text", "text": MemberMsg.STATUS_NO_TX, "size": "xs", "color": TEXT_MUTED})

    footer_buttons = [
        {
            "type": "button",
            "style": "primary",
            "color": PURPLE_PRIMARY,
            "height": "sm",
            "action": {"type": "postback", "label": MemberMsg.BTN_SEND_SLIP, "data": "action=start_payment"},
        }
    ]
    if latest_slip_id:
        footer_buttons.append({
            "type": "button",
            "style": "secondary",
            "height": "sm",
            "action": {"type": "postback", "label": MemberMsg.BTN_VIEW_LATEST_SLIP, "data": "action=member_view_latest_slip"},
        })

    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(MemberMsg.STATUS_BADGE),
                {"type": "text", "text": MemberMsg.status_title(nickname), "weight": "bold", "size": "xl", "color": TEXT_MAIN},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        _kv_row(MemberMsg.STATUS_LBL_STATUS, status_label, status_color, bold=True),
                        _kv_row(MemberMsg.STATUS_LBL_NEXT_DUE, next_due_thai or "-", TEXT_MAIN, bold=True),
                        _kv_row(MemberMsg.STATUS_LBL_MONTHLY_PRICE, CommonMsg.currency(Config.MONTHLY_PRICE), PURPLE_DARK, bold=True),
                    ],
                },
                {"type": "separator"},
                {"type": "text", "text": MemberMsg.STATUS_TX_SECTION, "size": "xs", "weight": "bold", "color": TEXT_MUTED},
                {"type": "box", "layout": "vertical", "spacing": "xs", "contents": tx_rows},
            ],
        },
        "footer": {"type": "box", "layout": "vertical", "spacing": "sm", "contents": footer_buttons},
    }


def create_payment_guide_flex(step: int = 1, nickname: str = None) -> dict:
    """Clean white-purple payment submission guide (Step 1: upload slip, Step 2: send #โอน)."""
    nick_placeholder = nickname or "[ชื่อเล่น]"
    prefill = MemberMsg.pay_prefill(nick_placeholder)
    if step == 2:
        title = MemberMsg.PAY_STEP2_TITLE
        badge = MemberMsg.PAY_STEP2_BADGE
        desc = MemberMsg.PAY_STEP2_DESC
        example_txt = MemberMsg.pay_example_step2(nick_placeholder)
    else:
        title = MemberMsg.PAY_STEP1_TITLE
        badge = MemberMsg.PAY_STEP1_BADGE
        desc = MemberMsg.PAY_STEP1_DESC
        example_txt = MemberMsg.PAY_EXAMPLE_STEP1

    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(badge),
                {"type": "text", "text": title, "weight": "bold", "size": "lg", "color": TEXT_MAIN, "wrap": True},
                {"type": "text", "text": desc, "size": "xs", "color": TEXT_MUTED, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        {"type": "text", "text": MemberMsg.PAY_EXAMPLE_HEADER, "size": "xs", "weight": "bold", "color": PURPLE_DARK},
                        {"type": "text", "text": example_txt, "size": "xs", "color": TEXT_MAIN, "wrap": True},
                    ],
                },
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "action": _oa_prefill_action(MemberMsg.BTN_FILL_TRANSFER, prefill, "action=start_payment"),
                }
            ],
        },
    }


def create_member_help_flex() -> dict:
    """Clean white-purple member help card."""
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(MemberMsg.HELP_BADGE),
                {"type": "text", "text": MemberMsg.HELP_TITLE, "weight": "bold", "size": "md", "color": TEXT_MAIN, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "sm",
                    "contents": [
                        {"type": "text", "text": item, "size": "xs", "color": TEXT_MAIN, "wrap": True}
                        for item in MemberMsg.HELP_ITEMS
                    ],
                },
            ],
        },
        "footer": {
            "type": "box",
            "layout": "horizontal",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "height": "sm",
                    "action": {"type": "postback", "label": MemberMsg.BTN_SEND_SLIP_SHORT, "data": "action=start_payment"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": MemberMsg.BTN_VIEW_LIST, "data": "action=my_transactions"},
                },
            ],
        },
    }


# ============================================================
# ADMIN FLEX MESSAGES (2-BUTTON RICH MENU: สมาชิก | ดูสลิป)
# ============================================================

def create_admin_flex(name, amount, months, bill_month, tx_id):
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                _header_badge(AdminMsg.TRANSFER_FLEX_BADGE),
                {"type": "text", "text": str(name), "weight": "bold", "size": "xxl", "color": TEXT_MAIN, "margin": "md"},
                {"type": "separator", "margin": "lg"},
                {
                    "type": "box",
                    "layout": "vertical",
                    "margin": "lg",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "sm",
                    "contents": [
                        _kv_row(AdminMsg.LBL_AMOUNT, CommonMsg.currency(amount), PURPLE_DARK, bold=True),
                        _kv_row(AdminMsg.LBL_MONTHS, CommonMsg.months_count(months)),
                        _kv_row(AdminMsg.LBL_BILLING, str(bill_month)),
                    ],
                },
            ],
        },
        "footer": {
            "type": "box",
            "layout": "horizontal",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "action": {"type": "postback", "label": AdminMsg.BTN_APPROVE, "data": f"action=approve&txid={tx_id}"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {"type": "postback", "label": AdminMsg.BTN_REJECT, "data": f"action=reject&txid={tx_id}"},
                },
            ],
        },
    }


def create_admin_regis_approval_flex(user_info: dict) -> dict:
    """White-purple Flex card notifying Admin to approve/reject a new registration request."""
    uid = user_info.get("user_id", "")
    nickname = user_info.get("nickname") or CommonMsg.UNKNOWN_NICKNAME
    full_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip() or nickname
    tel = user_info.get("tel_number") or "-"
    email = user_info.get("email") or "-"

    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(AdminMsg.REGIS_REQUEST_BADGE),
                {"type": "text", "text": f"{full_name} ({nickname})", "weight": "bold", "size": "lg", "color": TEXT_MAIN, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        _kv_row(AdminMsg.REGIS_LBL_FULLNAME, full_name),
                        _kv_row(AdminMsg.REGIS_LBL_NICKNAME, nickname, PURPLE_DARK, bold=True),
                        _kv_row(AdminMsg.REGIS_LBL_PHONE, tel),
                        _kv_row(AdminMsg.REGIS_LBL_EMAIL, email),
                    ],
                },
            ],
        },
        "footer": {
            "type": "box",
            "layout": "horizontal",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "action": {"type": "postback", "label": AdminMsg.BTN_APPROVE_REGIS, "data": f"action=approve_regis&uid={uid}"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {"type": "postback", "label": AdminMsg.BTN_REJECT_REGIS, "data": f"action=reject_regis&uid={uid}"},
                },
            ],
        },
    }


def _build_pending_regis_bubble(pending_registrations: list) -> dict:
    """Compact White-purple bubble listing pending registration requests with approve/reject buttons."""
    items = []
    for req in (pending_registrations or [])[:5]:
        uid = req.get("user_id", "")
        nick = req.get("nickname") or CommonMsg.UNKNOWN_NICKNAME
        full_name = f"{req.get('first_name', '')} {req.get('last_name', '')}".strip() or nick
        tel = req.get("tel_number") or "-"
        email = req.get("email") or "-"
        items.append({
            "type": "box",
            "layout": "vertical",
            "backgroundColor": SOFT_BG,
            "cornerRadius": "lg",
            "paddingAll": "10px",
            "spacing": "sm",
            "contents": [
                {"type": "text", "text": f"{full_name} ({nick})", "size": "sm", "weight": "bold", "color": TEXT_MAIN, "wrap": True},
                {"type": "text", "text": f"📞 {tel}\n📧 {email}", "size": "xs", "color": TEXT_MUTED, "wrap": True},
                {
                    "type": "box",
                    "layout": "horizontal",
                    "spacing": "sm",
                    "contents": [
                        {
                            "type": "button",
                            "style": "primary",
                            "color": PURPLE_PRIMARY,
                            "height": "sm",
                            "action": {"type": "postback", "label": AdminMsg.BTN_APPROVE_REGIS, "data": f"action=approve_regis&uid={uid}"},
                        },
                        {
                            "type": "button",
                            "style": "secondary",
                            "height": "sm",
                            "action": {"type": "postback", "label": AdminMsg.BTN_REJECT_REGIS, "data": f"action=reject_regis&uid={uid}"},
                        },
                    ],
                },
            ],
        })

    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(AdminMsg.REGIS_PENDING_SECTION_BADGE),
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": AMBER_SOFT_BG,
                    "cornerRadius": "md",
                    "paddingAll": "10px",
                    "contents": [
                        {"type": "text", "text": AdminMsg.pending_regis_count(len(pending_registrations)), "size": "sm", "weight": "bold", "color": AMBER},
                    ],
                },
                {"type": "box", "layout": "vertical", "spacing": "sm", "contents": items},
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": AdminMsg.BTN_VIEW_ALL_SLIPS, "data": "action=admin_slip_center"},
                }
            ],
        },
    }


def create_admin_members_flex(member_statuses: list, pending_registrations: list = None) -> dict:
    """
    White-purple Admin member directory.
    Each member row is tappable (postback action=admin_member_detail&uid=...).
    Splits into Carousel pages (7 members per bubble) if there are many members.
    Prepends pending registration approvals when present.
    """
    pending_list = pending_registrations or []
    if not member_statuses and not pending_list:
        return {
            "type": "bubble",
            "styles": {"body": {"backgroundColor": WHITE}},
            "body": {
                "type": "box",
                "layout": "vertical",
                "spacing": "sm",
                "contents": [
                    _header_badge(AdminMsg.MEMBERS_HEADER_BADGE),
                    {"type": "text", "text": AdminMsg.MEMBERS_EMPTY, "size": "sm", "color": TEXT_MUTED, "wrap": True},
                ],
            },
        }

    total = len(member_statuses)
    overdue_cnt = sum(1 for m in member_statuses if m.get("is_overdue"))
    pending_cnt = sum(1 for m in member_statuses if m.get("has_pending"))

    def _sort_key(m):
        if m.get("has_pending"):
            return (0, m.get("nickname", ""))
        if m.get("is_overdue"):
            return (1, m.get("nickname", ""))
        return (2, m.get("nickname", ""))

    sorted_members = sorted(member_statuses, key=_sort_key)
    chunk_size = 7
    max_member_bubbles = 11 if pending_list else 12
    chunks = [sorted_members[i:i + chunk_size] for i in range(0, len(sorted_members), chunk_size)][:max_member_bubbles]

    bubbles = []
    if pending_list:
        bubbles.append(_build_pending_regis_bubble(pending_list))

    for page_idx, chunk in enumerate(chunks, 1):
        rows = []
        for m in chunk:
            uid = m.get("user_id", "")
            nickname = m.get("nickname") or CommonMsg.UNKNOWN_NICKNAME
            first_name = m.get("first_name") or ""
            next_due = m.get("next_due_date")
            due_str = CommonMsg.due_date_thai(get_thai_month_year(next_due)) if next_due else CommonMsg.NO_BILL_TEXT
            status_lbl, status_color = _member_status_meta(m)
            display_name = f"{first_name} ({nickname})".strip()

            rows.append({
                "type": "box",
                "layout": "horizontal",
                "backgroundColor": SOFT_BG,
                "cornerRadius": "lg",
                "paddingAll": "10px",
                "alignItems": "center",
                "action": {
                    "type": "postback",
                    "label": nickname[:20],
                    "data": f"action=admin_member_detail&uid={uid}",
                },
                "contents": [
                    {
                        "type": "box",
                        "layout": "vertical",
                        "flex": 5,
                        "spacing": "xs",
                        "contents": [
                            {"type": "text", "text": display_name, "size": "sm", "weight": "bold", "color": TEXT_MAIN, "wrap": True},
                            {"type": "text", "text": AdminMsg.member_row_subtitle(due_str, Config.MONTHLY_PRICE), "size": "xs", "color": TEXT_MUTED, "wrap": True},
                        ],
                    },
                    {
                        "type": "box",
                        "layout": "vertical",
                        "flex": 3,
                        "alignItems": "flex-end",
                        "contents": [
                            {"type": "text", "text": status_lbl, "size": "xs", "weight": "bold", "color": status_color, "align": "end"},
                            {"type": "text", "text": AdminMsg.ROW_MANAGE, "size": "xs", "color": PURPLE_PRIMARY, "weight": "bold", "align": "end"},
                        ],
                    },
                ],
            })

        page_suffix = f" ({page_idx}/{len(chunks)})" if len(chunks) > 1 else ""
        bubbles.append({
            "type": "bubble",
            "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
            "body": {
                "type": "box",
                "layout": "vertical",
                "spacing": "md",
                "contents": [
                    _header_badge(f"{AdminMsg.MEMBERS_BADGE}{page_suffix}"),
                    {
                        "type": "box",
                        "layout": "horizontal",
                        "spacing": "sm",
                        "contents": [
                            {
                                "type": "box",
                                "layout": "vertical",
                                "backgroundColor": PURPLE_BADGE_BG,
                                "cornerRadius": "md",
                                "paddingAll": "8px",
                                "contents": [
                                    {"type": "text", "text": AdminMsg.STAT_ALL, "size": "xxs", "color": PURPLE_DARK, "align": "center"},
                                    {"type": "text", "text": CommonMsg.people_count(total), "size": "sm", "weight": "bold", "color": PURPLE_DARK, "align": "center"},
                                ],
                            },
                            {
                                "type": "box",
                                "layout": "vertical",
                                "backgroundColor": RED_SOFT_BG if overdue_cnt else SOFT_BG,
                                "cornerRadius": "md",
                                "paddingAll": "8px",
                                "contents": [
                                    {"type": "text", "text": AdminMsg.STAT_OVERDUE, "size": "xxs", "color": RED if overdue_cnt else TEXT_MUTED, "align": "center"},
                                    {"type": "text", "text": CommonMsg.people_count(overdue_cnt), "size": "sm", "weight": "bold", "color": RED if overdue_cnt else TEXT_MAIN, "align": "center"},
                                ],
                            },
                            {
                                "type": "box",
                                "layout": "vertical",
                                "backgroundColor": AMBER_SOFT_BG if pending_cnt else SOFT_BG,
                                "cornerRadius": "md",
                                "paddingAll": "8px",
                                "contents": [
                                    {"type": "text", "text": AdminMsg.STAT_PENDING, "size": "xxs", "color": AMBER if pending_cnt else TEXT_MUTED, "align": "center"},
                                    {"type": "text", "text": CommonMsg.people_count(pending_cnt), "size": "sm", "weight": "bold", "color": AMBER if pending_cnt else TEXT_MAIN, "align": "center"},
                                ],
                            },
                        ],
                    },
                    {"type": "text", "text": AdminMsg.MEMBERS_HINT, "size": "xs", "color": TEXT_MUTED, "wrap": True},
                    {"type": "box", "layout": "vertical", "spacing": "sm", "contents": rows},
                ],
            },
            "footer": {
                "type": "box",
                "layout": "vertical",
                "contents": [
                    {
                        "type": "button",
                        "style": "secondary",
                        "height": "sm",
                        "action": {"type": "postback", "label": AdminMsg.BTN_VIEW_ALL_SLIPS, "data": "action=admin_slip_center"},
                    }
                ],
            },
        })

    if len(bubbles) == 1:
        return bubbles[0]
    return {"type": "carousel", "contents": bubbles}


def create_admin_member_detail_flex(member_info: dict) -> dict:
    """Actionable Flex Card when Admin clicks on a specific member name."""
    uid = member_info.get("user_id", "")
    nickname = member_info.get("nickname") or CommonMsg.UNKNOWN_NICKNAME
    full_name = f"{member_info.get('first_name', '')} {member_info.get('last_name', '')}".strip() or nickname
    tel = member_info.get("tel_number") or "-"
    email = member_info.get("email") or "-"

    next_due = member_info.get("next_due_date")
    due_str = CommonMsg.due_date_thai(get_thai_month_year(next_due)) if next_due else CommonMsg.NO_BILL_TEXT
    last_paid = member_info.get("last_paid_date")
    last_paid_str = last_paid.strftime("%d/%m/%Y") if last_paid else AdminMsg.MEMBER_DETAIL_NEVER_PAID
    next_amount = member_info.get("next_amount", Config.MONTHLY_PRICE)
    status_lbl, status_color = _member_status_meta(member_info)

    latest_tx = member_info.get("latest_tx")
    latest_slip_id = member_info.get("latest_slip_id")

    if latest_tx:
        amt = latest_tx.get("amount", 0)
        months = latest_tx.get("cnt_month", 1)
        billing = latest_tx.get("billing", "-")
        tx_status = latest_tx.get("status", "pending")
        tx_badge = (
            CommonMsg.STATUS_APPROVED
            if tx_status == "completed"
            else (CommonMsg.STATUS_PENDING_FULL if tx_status == "pending" else CommonMsg.STATUS_REJECTED)
        )
        tx_color = GREEN if tx_status == "completed" else (AMBER if tx_status == "pending" else RED)
        latest_tx_block = {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": SOFT_BG,
            "cornerRadius": "lg",
            "paddingAll": "12px",
            "spacing": "xs",
            "contents": [
                {"type": "text", "text": AdminMsg.MEMBER_DETAIL_LAST_TX_HEADER, "size": "xs", "weight": "bold", "color": PURPLE_DARK},
                _kv_row(AdminMsg.LBL_AMOUNT, f"{CommonMsg.currency(amt)} ({CommonMsg.months_count(months)})", TEXT_MAIN, bold=True),
                _kv_row(AdminMsg.LBL_BILLING, str(billing)),
                _kv_row(MemberMsg.STATUS_LBL_STATUS, tx_badge, tx_color, bold=True),
            ],
        }
    else:
        latest_tx_block = {
            "type": "box",
            "layout": "vertical",
            "backgroundColor": SOFT_BG,
            "cornerRadius": "lg",
            "paddingAll": "12px",
            "spacing": "xs",
            "contents": [
                {"type": "text", "text": AdminMsg.MEMBER_DETAIL_LAST_TX_HEADER, "size": "xs", "weight": "bold", "color": PURPLE_DARK},
                {"type": "text", "text": AdminMsg.MEMBER_DETAIL_NO_TX, "size": "xs", "color": TEXT_MUTED},
            ],
        }

    footer_contents = []
    if latest_tx and latest_tx.get("status") == "pending":
        tx_id = str(latest_tx.get("_id", ""))
        footer_contents.append({
            "type": "box",
            "layout": "horizontal",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": GREEN,
                    "height": "sm",
                    "action": {"type": "postback", "label": AdminMsg.BTN_APPROVE, "data": f"action=approve&txid={tx_id}"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": AdminMsg.BTN_REJECT, "data": f"action=reject&txid={tx_id}"},
                },
            ],
        })

    if latest_slip_id:
        footer_contents.append({
            "type": "button",
            "style": "primary",
            "color": PURPLE_PRIMARY,
            "height": "sm",
            "action": {
                "type": "postback",
                "label": AdminMsg.BTN_VIEW_LATEST_SLIP,
                "data": f"action=admin_view_latest_slip&uid={uid}",
            },
        })

    footer_contents.append({
        "type": "box",
        "layout": "horizontal",
        "spacing": "sm",
        "contents": [
            {
                "type": "button",
                "style": "secondary",
                "height": "sm",
                "action": {
                    "type": "postback",
                    "label": AdminMsg.BTN_DELETE_HISTORY,
                    "data": f"action=admin_prompt_delete&uid={uid}",
                },
            },
            {
                "type": "button",
                "style": "secondary",
                "height": "sm",
                "action": {
                    "type": "postback",
                    "label": AdminMsg.BTN_BACK_TO_LIST,
                    "data": "action=admin_all_status",
                },
            },
        ],
    })

    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(AdminMsg.MEMBER_DETAIL_BADGE),
                {"type": "text", "text": f"{full_name} ({nickname})", "weight": "bold", "size": "lg", "color": TEXT_MAIN, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "spacing": "xs",
                    "contents": [
                        {"type": "text", "text": f"📞 {tel}", "size": "xs", "color": TEXT_MUTED, "wrap": True},
                        {"type": "text", "text": f"📧 {email}", "size": "xs", "color": TEXT_MUTED, "wrap": True},
                    ],
                },
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        _kv_row(MemberMsg.STATUS_LBL_STATUS, status_lbl, status_color, bold=True),
                        _kv_row(AdminMsg.MEMBER_DETAIL_LBL_NEXT_DUE, due_str, TEXT_MAIN, bold=True),
                        _kv_row(AdminMsg.MEMBER_DETAIL_LBL_NEXT_AMOUNT, CommonMsg.currency(next_amount), PURPLE_DARK, bold=True),
                        _kv_row(AdminMsg.MEMBER_DETAIL_LBL_LAST_PAID, last_paid_str, TEXT_MUTED),
                    ],
                },
                latest_tx_block,
            ],
        },
        "footer": {"type": "box", "layout": "vertical", "spacing": "sm", "contents": footer_contents},
    }


def create_slip_detail_flex(nickname: str, tx_data: dict, allow_admin_actions: bool = True) -> dict:
    """Compact white-purple card shown when viewing a slip image."""
    amt = tx_data.get("amount", 0)
    months = tx_data.get("cnt_month", 1)
    billing = tx_data.get("billing", "-")
    status = tx_data.get("status", "pending")
    tx_id = str(tx_data.get("_id") or tx_data.get("tx_id") or "")
    status_lbl = (
        CommonMsg.STATUS_APPROVED
        if status == "completed"
        else (CommonMsg.STATUS_PENDING_FULL if status == "pending" else CommonMsg.STATUS_REJECTED)
    )
    status_color = GREEN if status == "completed" else (AMBER if status == "pending" else RED)

    bubble = {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                _header_badge(AdminMsg.SLIP_DETAIL_BADGE),
                {"type": "text", "text": str(nickname), "weight": "bold", "size": "lg", "color": TEXT_MAIN},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        _kv_row(AdminMsg.LBL_AMOUNT, CommonMsg.currency(amt), PURPLE_DARK, bold=True),
                        _kv_row(AdminMsg.LBL_MONTHS, CommonMsg.months_count(months)),
                        _kv_row(AdminMsg.LBL_BILLING, str(billing)),
                        _kv_row(MemberMsg.STATUS_LBL_STATUS, status_lbl, status_color, bold=True),
                    ],
                },
            ],
        },
    }

    if allow_admin_actions and status == "pending" and tx_id:
        bubble["footer"] = {
            "type": "box",
            "layout": "horizontal",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "height": "sm",
                    "action": {"type": "postback", "label": AdminMsg.BTN_APPROVE, "data": f"action=approve&txid={tx_id}"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": AdminMsg.BTN_REJECT, "data": f"action=reject&txid={tx_id}"},
                },
            ],
        }

    return bubble


def create_admin_slip_center_flex(pending_slips: list, member_statuses: list) -> dict:
    """
    White-purple Admin Slip Center Flex:
    - Shows Pending approval bubbles (up to 6) with View/Approve/Reject buttons
    - Plus a directory bubble to inspect each member's latest slip or prefill #ดูสลิป
    """
    bubbles = []

    for item in (pending_slips or [])[:6]:
        tx_id = item.get("tx_id", "")
        nick = item.get("nickname", CommonMsg.UNKNOWN_NICKNAME)
        amt = item.get("amount", 0)
        months = item.get("cnt_month", 1)
        billing = item.get("billing", "-")
        created_at = item.get("created_at")
        created_str = created_at.strftime("%d/%m/%Y %H:%M") if created_at else "-"

        bubbles.append({
            "type": "bubble",
            "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
            "body": {
                "type": "box",
                "layout": "vertical",
                "spacing": "sm",
                "contents": [
                    _header_badge(AdminMsg.SLIP_PENDING_BADGE),
                    {"type": "text", "text": str(nick), "weight": "bold", "size": "xl", "color": TEXT_MAIN},
                    {
                        "type": "box",
                        "layout": "vertical",
                        "backgroundColor": SOFT_BG,
                        "cornerRadius": "lg",
                        "paddingAll": "12px",
                        "spacing": "xs",
                        "contents": [
                            _kv_row(AdminMsg.LBL_AMOUNT, CommonMsg.currency(amt), PURPLE_DARK, bold=True),
                            _kv_row(AdminMsg.LBL_MONTHS, CommonMsg.months_count(months)),
                            _kv_row(AdminMsg.LBL_BILLING, str(billing)),
                            _kv_row(AdminMsg.LBL_SENT_AT, created_str, TEXT_MUTED),
                        ],
                    },
                ],
            },
            "footer": {
                "type": "box",
                "layout": "vertical",
                "spacing": "sm",
                "contents": [
                    {
                        "type": "button",
                        "style": "secondary",
                        "height": "sm",
                        "action": {"type": "postback", "label": AdminMsg.BTN_OPEN_SLIP_IMAGE, "data": f"action=admin_view_tx_slip&txid={tx_id}"},
                    },
                    {
                        "type": "box",
                        "layout": "horizontal",
                        "spacing": "sm",
                        "contents": [
                            {
                                "type": "button",
                                "style": "primary",
                                "color": PURPLE_PRIMARY,
                                "height": "sm",
                                "action": {"type": "postback", "label": AdminMsg.BTN_APPROVE, "data": f"action=approve&txid={tx_id}"},
                            },
                            {
                                "type": "button",
                                "style": "secondary",
                                "height": "sm",
                                "action": {"type": "postback", "label": AdminMsg.BTN_REJECT, "data": f"action=reject&txid={tx_id}"},
                            },
                        ],
                    },
                ],
            },
        })

    members_with_slips = [m for m in (member_statuses or []) if m.get("latest_slip_id")]
    quick_rows = []
    for m in members_with_slips[:6]:
        uid = m.get("user_id", "")
        nick = m.get("nickname") or CommonMsg.UNKNOWN_NICKNAME
        latest_tx = m.get("latest_tx") or {}
        billing = latest_tx.get("billing") or m.get("billing") or "-"
        quick_rows.append({
            "type": "box",
            "layout": "horizontal",
            "backgroundColor": SOFT_BG,
            "cornerRadius": "lg",
            "paddingAll": "10px",
            "alignItems": "center",
            "action": {"type": "postback", "label": nick[:20], "data": f"action=admin_view_latest_slip&uid={uid}"},
            "contents": [
                {"type": "text", "text": f"🧾 {nick}", "size": "sm", "weight": "bold", "color": TEXT_MAIN, "flex": 3},
                {"type": "text", "text": f"{billing} ›", "size": "xs", "color": PURPLE_PRIMARY, "weight": "bold", "align": "end", "flex": 3, "wrap": True},
            ],
        })

    if not quick_rows:
        quick_rows.append({"type": "text", "text": AdminMsg.SLIP_CENTER_EMPTY, "size": "xs", "color": TEXT_MUTED})

    pending_count = len(pending_slips or [])
    bubbles.append({
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge(AdminMsg.SLIP_CENTER_BADGE),
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": AMBER_SOFT_BG if pending_count else SOFT_BG,
                    "cornerRadius": "md",
                    "paddingAll": "10px",
                    "contents": [
                        {
                            "type": "text",
                            "text": CommonMsg.pending_items_count(pending_count),
                            "weight": "bold",
                            "size": "md",
                            "color": AMBER if pending_count else GREEN,
                        }
                    ],
                },
                {"type": "text", "text": AdminMsg.SLIP_CENTER_DESC, "size": "xs", "color": TEXT_MUTED, "wrap": True},
                {"type": "box", "layout": "vertical", "spacing": "xs", "contents": quick_rows},
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "height": "sm",
                    "action": _oa_prefill_action(
                        AdminMsg.BTN_SEARCH_SLIP_BY_MONTH,
                        AdminMsg.SLIP_PREFILL_TEMPLATE,
                        "action=admin_view_slip_prompt",
                    ),
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": AdminMsg.BTN_VIEW_MEMBERS, "data": "action=admin_all_status"},
                },
            ],
        },
    })

    if len(bubbles) == 1:
        return bubbles[0]
    return {"type": "carousel", "contents": bubbles}


def create_delete_confirm_flex(nickname, user_id, ttl_seconds: int = 600):
    """สร้าง Flex Message ยืนยันการลบข้อมูล (มีอายุ 10 นาที และกดซ้ำไม่ได้)"""
    exp_ts = int(time.time()) + ttl_seconds
    cid = uuid.uuid4().hex[:8]
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {"type": "text", "text": AdminMsg.DELETE_CONFIRM_TITLE, "weight": "bold", "color": RED, "size": "lg"},
                {"type": "text", "text": AdminMsg.delete_confirm_question(nickname), "wrap": True, "margin": "md", "size": "sm", "color": TEXT_MAIN},
                {"type": "separator", "margin": "lg"},
                {
                    "type": "box",
                    "layout": "vertical",
                    "margin": "lg",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        {"type": "text", "text": AdminMsg.DELETE_CHOOSE_METHOD, "weight": "bold", "size": "sm", "color": PURPLE_DARK},
                        {"type": "text", "text": AdminMsg.DELETE_METHOD_DESC, "wrap": True, "size": "xs", "color": TEXT_MUTED},
                        {"type": "text", "text": AdminMsg.DELETE_EXPIRY_NOTE, "wrap": True, "size": "xxs", "color": TEXT_MUTED, "margin": "xs"},
                    ],
                },
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": AMBER,
                    "action": {
                        "type": "postback",
                        "label": AdminMsg.BTN_SOFT_DELETE,
                        "data": f"action=confirm_soft_delete&target_uid={user_id}&exp={exp_ts}&cid={cid}",
                    },
                },
                {
                    "type": "button",
                    "style": "primary",
                    "color": RED,
                    "action": {
                        "type": "postback",
                        "label": AdminMsg.BTN_HARD_DELETE,
                        "data": f"action=confirm_hard_delete&target_uid={user_id}&exp={exp_ts}&cid={cid}",
                    },
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {
                        "type": "postback",
                        "label": CommonMsg.BTN_CANCEL,
                        "data": f"action=cancel_delete&cid={cid}",
                    },
                },
            ],
        },
    }


# ============================================================
# GROUP SCHEDULER FLEX MESSAGES
# ============================================================

def create_group_reminder_flex() -> dict:
    """Clean compact group reminder card with button jumping to 1-on-1 bot chat."""
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                _header_badge(SchedulerMsg.REMINDER_BADGE),
                {"type": "text", "text": SchedulerMsg.REMINDER_TITLE, "weight": "bold", "size": "lg", "color": TEXT_MAIN},
                {"type": "text", "text": SchedulerMsg.REMINDER_DESC, "size": "xs", "color": TEXT_MUTED, "wrap": True},
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "height": "sm",
                    "action": _oa_chat_action(SchedulerMsg.BTN_OPEN_BOT_CHAT),
                }
            ],
        },
    }


def create_group_overdue_flex(unpaid_names: list) -> dict:
    """Clean group month-end overdue alert card with button jumping to 1-on-1 bot chat."""
    name_rows = [
        {"type": "text", "text": f"• {name}", "size": "sm", "weight": "bold", "color": RED, "wrap": True}
        for name in (unpaid_names or [])
    ]
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                _header_badge(SchedulerMsg.OVERDUE_BADGE),
                {"type": "text", "text": SchedulerMsg.OVERDUE_TITLE, "weight": "bold", "size": "lg", "color": RED},
                {"type": "text", "text": SchedulerMsg.OVERDUE_DESC, "size": "xs", "color": TEXT_MUTED, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": RED_SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "10px",
                    "spacing": "xs",
                    "contents": name_rows or [{"type": "text", "text": "-", "size": "xs", "color": TEXT_MUTED}],
                },
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "height": "sm",
                    "action": _oa_chat_action(SchedulerMsg.BTN_OPEN_BOT_CHAT),
                }
            ],
        },
    }


def create_group_summon_flex() -> dict:
    """Clean white-purple reply card when summoned by 'น้องฝอย' in a group chat."""
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                _header_badge(OnboardingMsg.SUMMON_BADGE),
                {"type": "text", "text": OnboardingMsg.SUMMON_TITLE, "weight": "bold", "size": "md", "color": TEXT_MAIN, "wrap": True},
                {"type": "text", "text": OnboardingMsg.SUMMON_GROUP_DESC, "size": "xs", "color": TEXT_MUTED, "wrap": True},
            ],
        },
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "color": PURPLE_PRIMARY,
                    "height": "sm",
                    "action": _oa_chat_action(OnboardingMsg.BTN_OPEN_DM),
                }
            ],
        },
    }


# ============================================================
# LEGACY TEXT BUILDERS (for #members & fallback callers)
# ============================================================

def create_members_list_text(members):
    """สร้างข้อความแสดงรายชื่อสมาชิกทั้งหมด"""
    if not members:
        return AdminMsg.MEMBERS_LIST_EMPTY

    lines = [AdminMsg.members_list_header(len(members))]
    for i, m in enumerate(members, 1):
        nickname = m.get("nickname", CommonMsg.UNKNOWN_NICKNAME)
        first_name = m.get("first_name", "")
        last_name = m.get("last_name", "")
        email = m.get("email", "-")
        lines.append(f"{i}. {first_name} {last_name} ({nickname})")
        lines.append(f"   📧 {email}")

    return "\n".join(lines)


def create_user_transactions_text(transactions, user_nickname):
    """สร้างข้อความแสดงรายการ Transaction ของ User"""
    if not transactions:
        return MemberMsg.tx_list_empty(user_nickname)

    paid = []
    pending = []

    for tx in transactions:
        status = tx.get("status")
        billing = tx.get("billing", "-")
        amount = tx.get("amount", 0)
        months = tx.get("cnt_month", 0)
        display_amount = f"{amount:g}" if isinstance(amount, float) else str(amount)
        entry = MemberMsg.tx_list_entry(display_amount, months, billing)

        if status == "completed":
            paid.append(entry)
        elif status == "rejected":
            continue
        else:
            pending.append(entry)

    lines = [MemberMsg.tx_list_header(user_nickname)]
    if paid:
        lines.append(MemberMsg.TX_LIST_PAID_HEADER)
        lines.extend(paid)
    if pending:
        lines.append(MemberMsg.TX_LIST_PENDING_HEADER)
        lines.extend(pending)
    if not paid and not pending:
        lines.append(MemberMsg.TX_LIST_NO_APPROVED)

    return "\n".join(lines)


def create_admin_status_text(member_statuses):
    """สร้างข้อความสถานะสมาชิกทั้งหมดสำหรับ Admin"""
    if not member_statuses:
        return AdminMsg.STATUS_TEXT_EMPTY

    lines = [AdminMsg.status_text_header(len(member_statuses))]
    overdue_list = []
    normal_list = []

    for m in member_statuses:
        nickname = m.get("nickname", CommonMsg.UNKNOWN_NICKNAME)
        first_name = m.get("first_name", "")
        last_paid = m.get("last_paid_date")
        next_due = m.get("next_due_date")
        is_overdue = m.get("is_overdue", False)

        last_paid_str = last_paid.strftime("%d/%m/%Y") if last_paid else AdminMsg.MEMBER_DETAIL_NEVER_PAID
        next_due_str = get_thai_month_year(next_due) if next_due else CommonMsg.NO_DATA_TEXT

        entry = f"👤 {first_name} ({nickname})\n   💵 {AdminMsg.MEMBER_DETAIL_LBL_LAST_PAID}: {last_paid_str}\n   📅 {AdminMsg.MEMBER_DETAIL_LBL_NEXT_DUE}: 13 {next_due_str}"
        if is_overdue:
            entry += f"\n   {CommonMsg.STATUS_OVERDUE}"
            overdue_list.append(entry)
        else:
            entry += f"\n   {CommonMsg.STATUS_NORMAL}"
            normal_list.append(entry)

    if overdue_list:
        lines.append(AdminMsg.STATUS_TEXT_OVERDUE_SECTION)
        lines.extend(overdue_list)
        lines.append("")
    if normal_list:
        lines.append(AdminMsg.STATUS_TEXT_NORMAL_SECTION)
        lines.extend(normal_list)

    return "\n".join(lines)
