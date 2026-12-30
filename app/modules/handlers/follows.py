from linebot.models import FollowEvent, FlexSendMessage
from app.messages import OnboardingMsg
from app.modules.line_api import line_bot_api, handler, start_chat_loading
from app.modules.request_guard import request_guard
from app.setup.config import Config
from app.setup.database import check_is_registered
from app.ui.flex_messages import create_welcome_register_flex


@handler.add(FollowEvent)
def handle_follow(event):
    user_id = getattr(event.source, "user_id", None)

    with request_guard.guard(user_id, "follow") as allowed:
        if not allowed:
            return
        start_chat_loading(user_id)

        line_bot_api.reply_message(
            event.reply_token,
            FlexSendMessage(
                alt_text=OnboardingMsg.WELCOME_ALT_TEXT,
                contents=create_welcome_register_flex(),
            ),
        )

        # Keep role-appropriate Rich Menu on follow/unblock
        try:
            from app.modules.rich_menu import link_admin_menu, link_member_menu
            if Config.is_admin(user_id):
                link_admin_menu()
            elif check_is_registered(user_id):
                link_member_menu(user_id)
        except Exception as e:
            print(f"Rich Menu link on follow error (non-critical): {e}")
