from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.errors.exceptions import AppError


def register_exception_handlers(app: FastAPI) -> None:
    """Регистрация ответов API для AppError и подклассов."""

    @app.exception_handler(AppError)
    async def app_error_handler(
        _request: Request,
        exc: AppError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )
