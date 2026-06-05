import hmac
import secrets
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from app.core.config import get_settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_api_key(api_key: str | None = Security(api_key_header)) -> str:
    settings = get_settings()
    if not settings.internal_api_key:
        return ""
    if not api_key or not hmac.compare_digest(api_key, settings.internal_api_key):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return api_key


def generate_approval_token() -> str:
    return secrets.token_urlsafe(32)


def token_expiry(hours: int) -> datetime:
    return datetime.now(UTC) + timedelta(hours=hours)
