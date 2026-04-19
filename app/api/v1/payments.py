from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.logging import get_logger
from app.schemas.payment import PaymentResponse, PaymentWebhook
from app.services.payment_service import PaymentService

router = APIRouter()
logger = get_logger(__name__)


@router.post(
    "/webhook",
    response_model=PaymentResponse,
    responses={
        400: {"description": "Неверная подпись или некорректные данные"},
        500: {"description": "Внутренняя ошибка"},
    },
)
async def process_payment_webhook(
    payment_data: PaymentWebhook,
    db: AsyncSession = Depends(get_db),
):
    """Обработка webhook'а от платежной системы"""
    logger.info(
        "Получен webhook платежа",
        transaction_id=payment_data.transaction_id,
        amount=payment_data.amount,
        user_id=payment_data.user_id,
    )

    payment_service = PaymentService(db)
    payment = await payment_service.process_payment(payment_data)
    logger.info(
        "Платеж успешно обработан",
        transaction_id=payment.transaction_id,
        payment_id=payment.id,
    )
    return payment
