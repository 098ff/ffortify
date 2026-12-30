import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    PORT = int(os.getenv('PORT') or 8000)

    CHANNEL_ACCESS_TOKEN = os.getenv('CHANNEL_ACCESS_TOKEN')
    CHANNEL_SECRET = os.getenv('CHANNEL_SECRET')
    MONGO_URI = os.getenv('MONGO_URI')
    ADMIN_USER_ID = os.getenv('ADMIN_USER_ID')
    GROUP_ID_TO_ALERT = os.getenv('GROUP_ID_TO_ALERT')

    LINE_BOT_BASIC_ID = os.getenv('LINE_BOT_BASIC_ID')

    MONTHLY_PRICE = 41.5  # ราคาต่อเดือน (บาท)

    SLIP_TIMEOUT_HOURS = int(os.environ.get('SLIP_TIMEOUT_HOURS') or 1)

    @classmethod
    def is_admin(cls, user_id: str | None) -> bool:
        """Return True only when both ADMIN_USER_ID and user_id are non-empty and match."""
        return bool(user_id and cls.ADMIN_USER_ID and user_id == cls.ADMIN_USER_ID)