import hashlib
import hmac
from urllib.parse import urlencode
from app.setup.config import Config


def _get_signing_secret() -> bytes:
    secret = (Config.CHANNEL_SECRET or "").strip()
    return secret.encode("utf-8")


def generate_slip_token(file_id: str) -> str:
    """Create a deterministic HMAC-SHA256 signature binding a slip file_id to CHANNEL_SECRET."""
    secret = _get_signing_secret()
    if not secret or not file_id:
        return ""
    digest = hmac.new(secret, f"slip:{file_id}".encode("utf-8"), hashlib.sha256).hexdigest()
    return digest[:32]


def verify_slip_token(file_id: str, token: str | None) -> bool:
    """Verify a signed slip URL token in constant time."""
    if not file_id or not token:
        return False
    expected = generate_slip_token(file_id)
    if not expected:
        return False
    return hmac.compare_digest(expected, str(token).strip())


def build_slip_url(base_url: str, file_id: str) -> str:
    """Build a signed /slip/{file_id}?token=... URL for LINE ImageSendMessage."""
    clean_base = (base_url or "http://localhost:8000").rstrip("/")
    token = generate_slip_token(file_id)
    if not token:
        return f"{clean_base}/slip/{file_id}"
    return f"{clean_base}/slip/{file_id}?{urlencode({'token': token})}"
