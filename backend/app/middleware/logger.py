# app/middleware/logger.py
import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from app.core.logging import logger

class RequestLoggerMiddleware(BaseHTTPMiddleware):
    """Logs incoming HTTP request method, path, status code, and latency."""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        process_time = (time.time() - start_time) * 1000
        formatted_process_time = f"{process_time:.2f}ms"
        
        logger.info(
            f"Method={request.method} Path={request.url.path} "
            f"Status={response.status_code} Duration={formatted_process_time}"
        )
        
        response.headers["X-Process-Time"] = formatted_process_time
        return response