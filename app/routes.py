from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import StreamingResponse
from bson.objectid import ObjectId
from linebot.exceptions import InvalidSignatureError
from app.modules.line_api import handler
from app.setup.database import get_slip_image
from app.utils.slip_token import verify_slip_token
import io
import os

# Import handlers so LINE WebhookHandler decorators are registered
import app.modules.handlers

router = APIRouter()


@router.get("/slip/{file_id}")
async def serve_slip(file_id: str, token: str | None = Query(default=None)):
    if not ObjectId.is_valid(file_id) or not verify_slip_token(file_id, token):
        raise HTTPException(status_code=403, detail="Forbidden")

    file_doc = get_slip_image(file_id)
    if not file_doc:
        raise HTTPException(status_code=404, detail="Image not found")

    raw_name = os.path.basename(str(file_doc.get("filename") or "slip.jpg"))
    safe_name = raw_name.replace('"', "").replace("\r", "").replace("\n", "") or "slip.jpg"

    return StreamingResponse(
        io.BytesIO(file_doc["data"]),
        media_type="image/jpeg",
        headers={
            "Content-Disposition": f'inline; filename="{safe_name}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, max-age=3600",
        }
    )


@router.post("/callback")
async def callback(request: Request):
    signature = request.headers.get("X-Line-Signature")
    if not signature:
        raise HTTPException(status_code=400, detail="Missing signature")

    body = await request.body()
    body_text = body.decode("utf-8")

    try:
        handler.handle(body_text, signature)
    except InvalidSignatureError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    return "OK"


@router.api_route("/", methods=["GET", "HEAD"])
async def root():
    return "Spotify Bot Modular Version is Running!"