# app/core/jwt.py
import datetime
from typing import Optional, Dict, Any
from jose import jwt, JWTError
from jose.exceptions import ExpiredSignatureError
from app.core.config import settings
from app.core.exceptions import UnauthorizedException

def create_access_token(subject: str, extra_data: Optional[Dict[str, Any]] = None) -> str:
    """Generates a signed JWT Access Token."""
    expire = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.datetime.now(datetime.timezone.utc),
    }
    if extra_data:
        payload.update(extra_data)

    encoded_jwt = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Dict[str, Any]:
    """Decodes and validates JWT token."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except ExpiredSignatureError:
        raise UnauthorizedException("Authentication token has expired")
    except JWTError:
        raise UnauthorizedException("Invalid authentication token")