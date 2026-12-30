import requests
from linebot import LineBotApi, WebhookHandler
from app.setup.config import Config

line_bot_api = LineBotApi(Config.CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(Config.CHANNEL_SECRET)

LINE_CHAT_LOADING_URL = "https://api.line.me/v2/bot/chat/loading/start"


def start_chat_loading(chat_id: str, loading_seconds: int = 10) -> None:
    """Display LINE's native typing/loading indicator in 1-on-1 chat while processing."""
    if not chat_id or not Config.CHANNEL_ACCESS_TOKEN:
        return
    seconds = max(5, min(60, int(loading_seconds)))
    try:
        requests.post(
            LINE_CHAT_LOADING_URL,
            headers={
                "Authorization": f"Bearer {Config.CHANNEL_ACCESS_TOKEN}",
                "Content-Type": "application/json",
            },
            json={"chatId": chat_id, "loadingSeconds": seconds},
            timeout=1.5,
        )
    except Exception as exc:
        print(f"Chat loading indicator error (non-critical): {exc}")
