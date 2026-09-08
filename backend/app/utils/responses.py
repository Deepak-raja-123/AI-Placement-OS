# app/utils/responses.py
from typing import Any, Optional
from fastapi.responses import JSONResponse
from fastapi import status

def standard_response(
    data: Optional[Any] = None,
    message: str = "Success",
    success: bool = True,
    status_code: int = status.HTTP_200_OK
) -> JSONResponse:
    """Returns a standard JSON response wrapper."""
    return JSONResponse(
        status_code=status_code,
        content={
            "success": success,
            "message": message,
            "data": data
        }
    )