"""Ошибки приложения: текст для клиента и HTTP-статус."""


class AppError(Exception):
    """Базовая ошибка с кодом HTTP и текстом в ответ."""

    http_status = 400
    default_message = "Ошибка запроса"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)

    @property
    def status_code(self) -> int:
        return int(type(self).http_status)


class InvalidWebhookSignatureError(AppError):
    default_message = "Неверная подпись"


class AccountUserMismatchError(AppError):
    default_message = "Счет не принадлежит указанному пользователю"


class EmailAlreadyExistsError(AppError):
    http_status = 409
    default_message = "Пользователь с таким email уже существует"
