# app/middleware/auth.py
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from app.core.jwt import decode_access_token

class AuthMiddleware(BaseHTTPMiddleware):
    """Intercepts request headers to extract and attach authenticated user context."""

    async def dispatch(self, request: Request, call_next):
        request.state.user = None
        auth_header = request.headers.get("Authorization")

        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            try:
                payload = decode_access_token(token)
                request.state.user = payload
            except Exception:
                # Let specific dependency endpoints handle raising 401 exceptions if needed
                pass

        response = await call_next(request)
        return response