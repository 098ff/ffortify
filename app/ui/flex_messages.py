from urllib.parse import quote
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
RED = "#DC2626"
AMBER = "#D97706"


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
        return ("⏳ รอตรวจ", AMBER)
    if m.get("is_overdue"):
        return ("🔴 ค้างชำระ", RED)
    if m.get("next_due_date"):
        return ("🟢 ปกติ", GREEN)
    return ("⚪ ยังไม่มียอด", TEXT_MUTED)


# ============================================================
# DEFAULT / UNREGISTERED FLEX MESSAGES
# ============================================================

def create_welcome_register_flex() -> dict:
    """Clean white-purple welcome & registration guide Flex Bubble."""
    prefill = "#regis\n[ชื่อจริง] [นามสกุล]\n[ชื่อเล่น]\n[เบอร์โทร]\n[อีเมล]"
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge("N'FOII SPOTIFY BOT"),
                {"type": "text", "text": "สวัสดีค่า น้องฝอยพร้อมดูแล 🥸", "weight": "bold", "size": "lg", "color": TEXT_MAIN, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        {"type": "text", "text": "Spotify Family Plan", "weight": "bold", "size": "sm", "color": PURPLE_DARK},
                        {"type": "text", "text": f"ค่าบริการ ฿{Config.MONTHLY_PRICE:g} / เดือน • รอบบิลทุกวันที่ 13", "size": "xs", "color": TEXT_MUTED, "wrap": True},
                    ],
                },
                {
                    "type": "box",
                    "layout": "vertical",
                    "spacing": "xs",
                    "contents": [
                        {"type": "text", "text": "ตัวอย่างการพิมพ์สมัครสมาชิก:", "size": "xs", "weight": "bold", "color": TEXT_MAIN},
                        {
                            "type": "text",
                            "text": "#regis\nสมชาย ใจดี\nชาย\n0800000000\nexample@gmail.com",
                            "size": "xs",
                            "color": TEXT_MUTED,
                            "wrap": True,
                        },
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
                    "color": PURPLE_PRIMARY,
                    "action": _oa_prefill_action("📝 กรอกฟอร์มสมัคร (#regis)", prefill, "action=start_registration"),
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {"type": "postback", "label": "❓ วิธีใช้งาน", "data": "action=default_help"},
                },
            ],
        },
    }


def create_default_help_flex() -> dict:
    """Clean white-purple onboarding guide for unregistered users."""
    prefill = "#regis\n[ชื่อจริง] [นามสกุล]\n[ชื่อเล่น]\n[เบอร์โทร]\n[อีเมล]"
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge("คู่มือเริ่มต้นใช้งาน"),
                {"type": "text", "text": "3 ขั้นตอนง่าย ๆ ในการเริ่มต้น", "weight": "bold", "size": "lg", "color": TEXT_MAIN, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "sm",
                    "contents": [
                        {"type": "text", "text": "1️⃣ กดปุ่ม 'กรอกฟอร์มสมัคร' ด้านล่าง", "size": "xs", "color": TEXT_MAIN, "wrap": True},
                        {"type": "text", "text": "2️⃣ แก้ข้อมูล ชื่อเล่น เบอร์ อีเมล แล้วกดส่ง", "size": "xs", "color": TEXT_MAIN, "wrap": True},
                        {"type": "text", "text": "3️⃣ เมนูด้านล่างจะเปลี่ยนเป็นเมนูสมาชิกอัตโนมัติ", "size": "xs", "color": TEXT_MAIN, "wrap": True},
                    ],
                },
                {"type": "text", "text": "หากลงทะเบียนแล้วเมนูไม่เปลี่ยน ติดต่อแอดมินได้เลยค่ะ", "size": "xs", "color": TEXT_MUTED, "wrap": True},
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
                    "action": _oa_prefill_action("📝 กรอกฟอร์มสมัครตอนนี้", prefill, "action=start_registration"),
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
        status_label, status_color = "⏳ รอแอดมินตรวจสอบ", AMBER
    elif is_overdue:
        status_label, status_color = "🔴 เลยกำหนดชำระ!", RED
    elif next_due_thai and next_due_thai != "ยังไม่มีกำหนดชำระรอบถัดไป":
        status_label, status_color = "🟢 สถานะปกติ", GREEN
    else:
        status_label, status_color = "⚪ ยังไม่มีรอบบิล", TEXT_MUTED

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
                    "text": f"{'✅' if is_paid else '⏳'} ฿{disp_amt} ({months} ด.)",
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
        tx_rows.append({"type": "text", "text": "ยังไม่มีรายการชำระเงิน", "size": "xs", "color": TEXT_MUTED})

    footer_buttons = [
        {
            "type": "button",
            "style": "primary",
            "color": PURPLE_PRIMARY,
            "height": "sm",
            "action": {"type": "postback", "label": "💸 ส่งสลิปแจ้งโอน", "data": "action=start_payment"},
        }
    ]
    if latest_slip_id:
        footer_buttons.append({
            "type": "button",
            "style": "secondary",
            "height": "sm",
            "action": {"type": "postback", "label": "🧾 ดูสลิปล่าสุดของฉัน", "data": "action=member_view_latest_slip"},
        })

    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge("สถานะสมาชิกของฉัน"),
                {"type": "text", "text": f"พี่{nickname}", "weight": "bold", "size": "xl", "color": TEXT_MAIN},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        _kv_row("สถานะ", status_label, status_color, bold=True),
                        _kv_row("รอบบิลถัดไป", next_due_thai or "-", TEXT_MAIN, bold=True),
                        _kv_row("ยอดต่อเดือน", f"฿{Config.MONTHLY_PRICE:g}", PURPLE_DARK, bold=True),
                    ],
                },
                {"type": "separator"},
                {"type": "text", "text": "รายการล่าสุด", "size": "xs", "weight": "bold", "color": TEXT_MUTED},
                {"type": "box", "layout": "vertical", "spacing": "xs", "contents": tx_rows},
            ],
        },
        "footer": {"type": "box", "layout": "vertical", "spacing": "sm", "contents": footer_buttons},
    }


def create_payment_guide_flex(step: int = 1, nickname: str = None) -> dict:
    """Clean white-purple payment submission guide (Step 1: upload slip, Step 2: send #โอน)."""
    nick_placeholder = nickname or "[ชื่อเล่น]"
    prefill = f"#โอน\n{nick_placeholder}\n41.50\n1\nม.ค. 70"
    if step == 2:
        title = "ได้รับรูปสลิปแล้วค่ะ 📥"
        badge = "ขั้นตอนที่ 2 / 2"
        desc = "กดปุ่มด้านล่างเพื่อเติมข้อความ #โอน แล้วแก้ไขยอดเงิน/จำนวนเดือนก่อนส่งได้เลย"
        example_txt = f"#โอน\n{nick_placeholder}\n41.50\n2\nธ.ค. 69 - ม.ค. 70"
    else:
        title = "ขั้นตอนแจ้งโอนเงิน 💸"
        badge = "โหมดชำระเงิน"
        desc = "1️⃣ ส่งรูปสลิปเข้ามาในแชทนี้ก่อน\n2️⃣ แล้วกดปุ่มกรอกรายละเอียด #โอน ด้านล่าง"
        example_txt = "#โอน\nชาย\n41.50\n2\nธ.ค. 68 - ม.ค. 69"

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
                        {"type": "text", "text": "ตัวอย่างรายละเอียด #โอน:", "size": "xs", "weight": "bold", "color": PURPLE_DARK},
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
                    "action": _oa_prefill_action("📋 เติมข้อความ #โอน", prefill, "action=start_payment"),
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
                _header_badge("คู่มือสำหรับสมาชิก"),
                {"type": "text", "text": "ใช้งานง่าย ๆ ผ่านเมนูด้านล่าง 💡", "weight": "bold", "size": "md", "color": TEXT_MAIN, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "sm",
                    "contents": [
                        {"type": "text", "text": "• 📋 ดูรายการ — เช็กวันครบกำหนดและสลิปเก่า", "size": "xs", "color": TEXT_MAIN, "wrap": True},
                        {"type": "text", "text": "• 💸 ส่งสลิป — ส่งรูปสลิปแล้วพิมพ์ #โอน", "size": "xs", "color": TEXT_MAIN, "wrap": True},
                        {"type": "text", "text": "• ⏳ รอตรวจสอบ — แอดมินรับยอดแล้วบอทจะแจ้งทันที", "size": "xs", "color": TEXT_MAIN, "wrap": True},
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
                    "action": {"type": "postback", "label": "💸 ส่งสลิป", "data": "action=start_payment"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": "📋 ดูรายการ", "data": "action=my_transactions"},
                },
            ],
        },
    }


# ============================================================
# ADMIN FLEX MESSAGES (2-BUTTON RICH MENU: สมาชิก | ดูสลิป)
# ============================================================

def create_admin_flex(name, amount, months, bill_month, tx_id):
    display_amount = f"{amount:g}"
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                _header_badge("รายการโอนเงินใหม่"),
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
                        _kv_row("ยอดโอน", f"฿{display_amount}", PURPLE_DARK, bold=True),
                        _kv_row("จำนวน", f"{months} เดือน"),
                        _kv_row("ช่วงเดือน", str(bill_month)),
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
                    "action": {"type": "postback", "label": "รับยอด", "data": f"action=approve&txid={tx_id}"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {"type": "postback", "label": "ยกเลิก", "data": f"action=reject&txid={tx_id}"},
                },
            ],
        },
    }


def create_admin_members_flex(member_statuses: list) -> dict:
    """
    White-purple Admin member directory.
    Each member row is tappable (postback action=admin_member_detail&uid=...).
    Splits into Carousel pages (7 members per bubble) if there are many members.
    """
    if not member_statuses:
        return {
            "type": "bubble",
            "styles": {"body": {"backgroundColor": WHITE}},
            "body": {
                "type": "box",
                "layout": "vertical",
                "spacing": "sm",
                "contents": [
                    _header_badge("จัดการสมาชิก"),
                    {"type": "text", "text": "ยังไม่มีสมาชิกลงทะเบียนในระบบ", "size": "sm", "color": TEXT_MUTED, "wrap": True},
                ],
            },
        }

    total = len(member_statuses)
    overdue_cnt = sum(1 for m in member_statuses if m.get("is_overdue"))
    pending_cnt = sum(1 for m in member_statuses if m.get("has_pending"))

    # Sort: pending first, then overdue, then normal
    def _sort_key(m):
        if m.get("has_pending"):
            return (0, m.get("nickname", ""))
        if m.get("is_overdue"):
            return (1, m.get("nickname", ""))
        return (2, m.get("nickname", ""))

    sorted_members = sorted(member_statuses, key=_sort_key)
    chunk_size = 7
    chunks = [sorted_members[i:i + chunk_size] for i in range(0, len(sorted_members), chunk_size)][:12]

    bubbles = []
    for page_idx, chunk in enumerate(chunks, 1):
        rows = []
        for m in chunk:
            uid = m.get("user_id", "")
            nickname = m.get("nickname") or "ไม่ทราบ"
            first_name = m.get("first_name") or ""
            next_due = m.get("next_due_date")
            due_str = f"13 {get_thai_month_year(next_due)}" if next_due else "ยังไม่มีรอบบิล"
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
                            {"type": "text", "text": f"รอบถัดไป: {due_str} • ฿{Config.MONTHLY_PRICE:g}", "size": "xs", "color": TEXT_MUTED, "wrap": True},
                        ],
                    },
                    {
                        "type": "box",
                        "layout": "vertical",
                        "flex": 3,
                        "alignItems": "flex-end",
                        "contents": [
                            {"type": "text", "text": status_lbl, "size": "xs", "weight": "bold", "color": status_color, "align": "end"},
                            {"type": "text", "text": "จัดการ ›", "size": "xs", "color": PURPLE_PRIMARY, "weight": "bold", "align": "end"},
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
                    _header_badge(f"รายชื่อสมาชิกทั้งหมด{page_suffix}"),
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
                                    {"type": "text", "text": "ทั้งหมด", "size": "xxs", "color": PURPLE_DARK, "align": "center"},
                                    {"type": "text", "text": f"{total} คน", "size": "sm", "weight": "bold", "color": PURPLE_DARK, "align": "center"},
                                ],
                            },
                            {
                                "type": "box",
                                "layout": "vertical",
                                "backgroundColor": SOFT_BG,
                                "cornerRadius": "md",
                                "paddingAll": "8px",
                                "contents": [
                                    {"type": "text", "text": "ค้างชำระ", "size": "xxs", "color": TEXT_MUTED, "align": "center"},
                                    {"type": "text", "text": f"{overdue_cnt} คน", "size": "sm", "weight": "bold", "color": RED if overdue_cnt else TEXT_MAIN, "align": "center"},
                                ],
                            },
                            {
                                "type": "box",
                                "layout": "vertical",
                                "backgroundColor": SOFT_BG,
                                "cornerRadius": "md",
                                "paddingAll": "8px",
                                "contents": [
                                    {"type": "text", "text": "รอตรวจ", "size": "xxs", "color": TEXT_MUTED, "align": "center"},
                                    {"type": "text", "text": f"{pending_cnt} คน", "size": "sm", "weight": "bold", "color": AMBER if pending_cnt else TEXT_MAIN, "align": "center"},
                                ],
                            },
                        ],
                    },
                    {"type": "text", "text": "แตะที่ชื่อสมาชิกเพื่อเช็กยอด ดูสลิป หรือลบประวัติ", "size": "xs", "color": TEXT_MUTED, "wrap": True},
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
                        "action": {"type": "postback", "label": "🧾 เปิดศูนย์ดูสลิป", "data": "action=admin_slip_center"},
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
    nickname = member_info.get("nickname") or "ไม่ทราบ"
    full_name = f"{member_info.get('first_name', '')} {member_info.get('last_name', '')}".strip() or nickname
    tel = member_info.get("tel_number") or "-"
    email = member_info.get("email") or "-"

    next_due = member_info.get("next_due_date")
    due_str = f"13 {get_thai_month_year(next_due)}" if next_due else "ยังไม่มีข้อมูล"
    last_paid = member_info.get("last_paid_date")
    last_paid_str = last_paid.strftime("%d/%m/%Y") if last_paid else "ยังไม่เคยจ่าย"
    next_amount = member_info.get("next_amount", Config.MONTHLY_PRICE)
    status_lbl, status_color = _member_status_meta(member_info)

    latest_tx = member_info.get("latest_tx")
    latest_slip_id = member_info.get("latest_slip_id")

    tx_summary_text = "ยังไม่มีรายการโอน"
    if latest_tx:
        amt = latest_tx.get("amount", 0)
        disp_amt = f"{amt:g}" if isinstance(amt, float) else str(amt)
        months = latest_tx.get("cnt_month", 1)
        billing = latest_tx.get("billing", "-")
        tx_status = latest_tx.get("status", "pending")
        tx_badge = "✅ อนุมัติแล้ว" if tx_status == "completed" else ("⏳ รอตรวจสอบ" if tx_status == "pending" else "❌ ปฏิเสธ")
        tx_summary_text = f"฿{disp_amt} ({months} เดือน) • {billing}\nสถานะ: {tx_badge}"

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
                    "action": {"type": "postback", "label": "✅ รับยอด", "data": f"action=approve&txid={tx_id}"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": "❌ ยกเลิก", "data": f"action=reject&txid={tx_id}"},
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
                "label": "🧾 ดูสลิปล่าสุด",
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
                    "label": "🗑️ ลบประวัติ",
                    "data": f"action=admin_prompt_delete&uid={uid}",
                },
            },
            {
                "type": "button",
                "style": "secondary",
                "height": "sm",
                "action": {
                    "type": "postback",
                    "label": "‹ กลับรายชื่อ",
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
                _header_badge("ข้อมูลและจัดการสมาชิก"),
                {"type": "text", "text": f"{full_name} ({nickname})", "weight": "bold", "size": "lg", "color": TEXT_MAIN, "wrap": True},
                {"type": "text", "text": f"📞 {tel} • 📧 {email}", "size": "xs", "color": TEXT_MUTED, "wrap": True},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        _kv_row("สถานะ", status_lbl, status_color, bold=True),
                        _kv_row("รอบบิลถัดไป", due_str, TEXT_MAIN, bold=True),
                        _kv_row("ยอดถัดไป", f"฿{next_amount:g}", PURPLE_DARK, bold=True),
                        _kv_row("จ่ายล่าสุด", last_paid_str, TEXT_MUTED),
                    ],
                },
                {
                    "type": "box",
                    "layout": "vertical",
                    "spacing": "xs",
                    "contents": [
                        {"type": "text", "text": "รายการล่าสุด:", "size": "xs", "weight": "bold", "color": PURPLE_DARK},
                        {"type": "text", "text": tx_summary_text, "size": "xs", "color": TEXT_MAIN, "wrap": True},
                    ],
                },
            ],
        },
        "footer": {"type": "box", "layout": "vertical", "spacing": "sm", "contents": footer_contents},
    }


def create_slip_detail_flex(nickname: str, tx_data: dict, allow_admin_actions: bool = True) -> dict:
    """Compact white-purple card shown when viewing a slip image."""
    amt = tx_data.get("amount", 0)
    disp_amt = f"{amt:g}" if isinstance(amt, float) else str(amt)
    months = tx_data.get("cnt_month", 1)
    billing = tx_data.get("billing", "-")
    status = tx_data.get("status", "pending")
    tx_id = str(tx_data.get("_id") or tx_data.get("tx_id") or "")
    status_lbl = "✅ อนุมัติแล้ว" if status == "completed" else ("⏳ รอตรวจสอบ" if status == "pending" else "❌ ปฏิเสธ")
    status_color = GREEN if status == "completed" else (AMBER if status == "pending" else RED)

    bubble = {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "contents": [
                _header_badge("รายละเอียดสลิป"),
                {"type": "text", "text": f"สมาชิก: {nickname}", "weight": "bold", "size": "lg", "color": TEXT_MAIN},
                {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": SOFT_BG,
                    "cornerRadius": "lg",
                    "paddingAll": "12px",
                    "spacing": "xs",
                    "contents": [
                        _kv_row("ยอดโอน", f"฿{disp_amt}", PURPLE_DARK, bold=True),
                        _kv_row("จำนวน", f"{months} เดือน"),
                        _kv_row("ช่วงเดือน", str(billing)),
                        _kv_row("สถานะ", status_lbl, status_color, bold=True),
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
                    "action": {"type": "postback", "label": "✅ รับยอด", "data": f"action=approve&txid={tx_id}"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": "❌ ยกเลิก", "data": f"action=reject&txid={tx_id}"},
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
        nick = item.get("nickname", "ไม่ทราบ")
        amt = item.get("amount", 0)
        disp_amt = f"{amt:g}" if isinstance(amt, float) else str(amt)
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
                    _header_badge("⏳ สลิปรอตรวจสอบ"),
                    {"type": "text", "text": str(nick), "weight": "bold", "size": "xl", "color": TEXT_MAIN},
                    {
                        "type": "box",
                        "layout": "vertical",
                        "backgroundColor": SOFT_BG,
                        "cornerRadius": "lg",
                        "paddingAll": "12px",
                        "spacing": "xs",
                        "contents": [
                            _kv_row("ยอดโอน", f"฿{disp_amt}", PURPLE_DARK, bold=True),
                            _kv_row("จำนวน", f"{months} เดือน"),
                            _kv_row("ช่วงเดือน", str(billing)),
                            _kv_row("เวลาส่ง", created_str, TEXT_MUTED),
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
                        "action": {"type": "postback", "label": "🖼️ เปิดดูรูปสลิป", "data": f"action=admin_view_tx_slip&txid={tx_id}"},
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
                                "action": {"type": "postback", "label": "✅ รับยอด", "data": f"action=approve&txid={tx_id}"},
                            },
                            {
                                "type": "button",
                                "style": "secondary",
                                "height": "sm",
                                "action": {"type": "postback", "label": "❌ ยกเลิก", "data": f"action=reject&txid={tx_id}"},
                            },
                        ],
                    },
                ],
            },
        })

    # Member slip quick-access bubble
    members_with_slips = [m for m in (member_statuses or []) if m.get("latest_slip_id")]
    quick_rows = []
    for m in members_with_slips[:6]:
        uid = m.get("user_id", "")
        nick = m.get("nickname") or "ไม่ทราบ"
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
        quick_rows.append({"type": "text", "text": "ยังไม่มีรูปสลิปในระบบ", "size": "xs", "color": TEXT_MUTED})

    pending_count = len(pending_slips or [])
    bubbles.append({
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                _header_badge("ศูนย์ดูสลิปแอดมิน"),
                {"type": "text", "text": f"รอตรวจสอบ {pending_count} รายการ", "weight": "bold", "size": "lg", "color": AMBER if pending_count else GREEN},
                {"type": "text", "text": "แตะชื่อสมาชิกเพื่อดูสลิปล่าสุด หรือพิมพ์ค้นหาตามเดือน", "size": "xs", "color": TEXT_MUTED, "wrap": True},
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
                    "action": _oa_prefill_action("🔍 ค้นหาสลิปตามเดือน (#ดูสลิป)", "#ดูสลิป [ชื่อเล่น] ม.ค. 69", "action=admin_view_slip_prompt"),
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "height": "sm",
                    "action": {"type": "postback", "label": "👥 ดูรายชื่อสมาชิก", "data": "action=admin_all_status"},
                },
            ],
        },
    })

    if len(bubbles) == 1:
        return bubbles[0]
    return {"type": "carousel", "contents": bubbles}


def create_delete_confirm_flex(nickname, user_id):
    """สร้าง Flex Message ยืนยันการลบข้อมูล (ขาว-ม่วง คลีนๆ)"""
    return {
        "type": "bubble",
        "styles": {"body": {"backgroundColor": WHITE}, "footer": {"backgroundColor": WHITE, "separator": True}},
        "body": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {"type": "text", "text": "⚠️ ยืนยันการลบข้อมูล", "weight": "bold", "color": RED, "size": "lg"},
                {"type": "text", "text": f"ต้องการลบประวัติของ '{nickname}' ใช่หรือไม่?", "wrap": True, "margin": "md", "size": "sm", "color": TEXT_MAIN},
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
                        {"type": "text", "text": "เลือกวิธีลบ:", "weight": "bold", "size": "sm", "color": PURPLE_DARK},
                        {"type": "text", "text": "• Soft Delete = ซ่อนข้อมูล (กู้คืนได้)\n• Hard Delete = ลบถาวรพร้อมรูปสลิป", "wrap": True, "size": "xs", "color": TEXT_MUTED},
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
                    "action": {"type": "postback", "label": "🗂️ Soft Delete (ซ่อน)", "data": f"action=confirm_soft_delete&target_uid={user_id}"},
                },
                {
                    "type": "button",
                    "style": "primary",
                    "color": RED,
                    "action": {"type": "postback", "label": "🗑️ Hard Delete (ลบถาวร)", "data": f"action=confirm_hard_delete&target_uid={user_id}"},
                },
                {
                    "type": "button",
                    "style": "secondary",
                    "action": {"type": "postback", "label": "❌ ยกเลิก", "data": "action=cancel_delete"},
                },
            ],
        },
    }


# ============================================================
# LEGACY TEXT BUILDERS (for #members & fallback callers)
# ============================================================

def create_members_list_text(members):
    """สร้างข้อความแสดงรายชื่อสมาชิกทั้งหมด"""
    if not members:
        return "📋 ยังไม่มีสมาชิกลงทะเบียน"

    lines = [f"📋 รายชื่อสมาชิกทั้งหมด ({len(members)} คน)\n"]
    for i, m in enumerate(members, 1):
        nickname = m.get("nickname", "ไม่ทราบ")
        first_name = m.get("first_name", "")
        last_name = m.get("last_name", "")
        email = m.get("email", "-")
        lines.append(f"{i}. {first_name} {last_name} ({nickname})")
        lines.append(f"   📧 {email}")

    return "\n".join(lines)


def create_user_transactions_text(transactions, user_nickname):
    """สร้างข้อความแสดงรายการ Transaction ของ User"""
    if not transactions:
        return f"📋 พี่{user_nickname}ยังไม่มีรายการชำระเงินค่ะ"

    paid = []
    pending = []

    for tx in transactions:
        status = tx.get("status")
        billing = tx.get("billing", "-")
        amount = tx.get("amount", 0)
        months = tx.get("cnt_month", 0)
        display_amount = f"{amount:g}" if isinstance(amount, float) else str(amount)
        entry = f"  💰 ฿{display_amount} ({months} เดือน) - {billing}"

        if status == "completed":
            paid.append(entry)
        elif status == "rejected":
            continue
        else:
            pending.append(entry)

    lines = [f"📋 รายการของพี่{user_nickname}\n"]
    if paid:
        lines.append("✅ จ่ายแล้ว:")
        lines.extend(paid)
    if pending:
        lines.append("\n⏳ รอตรวจสอบ:")
        lines.extend(pending)
    if not paid and not pending:
        lines.append("ยังไม่มีรายการที่ผ่านการอนุมัติค่ะ")

    return "\n".join(lines)


def create_admin_status_text(member_statuses):
    """สร้างข้อความสถานะสมาชิกทั้งหมดสำหรับ Admin"""
    if not member_statuses:
        return "📊 ยังไม่มีข้อมูลสมาชิก"

    lines = [f"📊 สถานะสมาชิกทั้งหมด ({len(member_statuses)} คน)\n"]
    overdue_list = []
    normal_list = []

    for m in member_statuses:
        nickname = m.get("nickname", "ไม่ทราบ")
        first_name = m.get("first_name", "")
        last_paid = m.get("last_paid_date")
        next_due = m.get("next_due_date")
        is_overdue = m.get("is_overdue", False)

        last_paid_str = last_paid.strftime("%d/%m/%Y") if last_paid else "ยังไม่เคยจ่าย"
        next_due_str = get_thai_month_year(next_due) if next_due else "ยังไม่มีข้อมูล"

        entry = f"👤 {first_name} ({nickname})\n   💵 จ่ายล่าสุด: {last_paid_str}\n   📅 บิลถัดไป: 13 {next_due_str}"
        if is_overdue:
            entry += "\n   🔴 ค้างชำระ!"
            overdue_list.append(entry)
        else:
            entry += "\n   🟢 ปกติ"
            normal_list.append(entry)

    if overdue_list:
        lines.append("⚠️ ค้างชำระ:")
        lines.extend(overdue_list)
        lines.append("")
    if normal_list:
        lines.append("✅ ปกติ:")
        lines.extend(normal_list)

    return "\n".join(lines)
