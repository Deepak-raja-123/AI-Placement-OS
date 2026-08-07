# app/middleware/rate_limit.py
import time
from typing import Dict, Tuple
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from app.core.exceptions import RateLimitException

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    In-memory Rate Limiting Middleware (IP based).
    Prevents API abuse by capping max requests per time window.
    """
    def __init__(self, app, max_requests: int = 120, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        # Client IP storage -> (request_count, window_start_time)
        self.clients: Dict[str, Tuple[int, float]] = {}

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "127.0.0.1"
        current_time = time.time()

        if client_ip in self.clients:
            count, start_time = self.clients[client_ip]
            if current_time - start_time < self.window_seconds:
                if count >= self.max_requests:
                    raise RateLimitException("API rate limit exceeded. Please wait a minute.")
                self.clients[client_ip] = (count + 1, start_time)
            else:
                self.clients[client_ip] = (1, current_time)
        else:
            self.clients[client_ip] = (1, current_time)

        response = await call_next(request)
        return response