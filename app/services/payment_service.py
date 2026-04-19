import hashlib
from decimal import Decimal
from typing import List

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.errors.exceptions import (
    AccountUserMismatchError,
    InvalidWebhookSignatureError,
)
from app.core.logging import get_logger
from app.models.payment import Payment
from app.repositories.payment_repository import PaymentRepository
from app.schemas.payment import PaymentWebhook
from app.services.account_service import AccountService

logger = get_logger(__name__)


class PaymentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.payment_repo = PaymentRepository()
        self.account_service = AccountService(db)

    def _webhook_signature_valid(self, payload: dict) -> bool:
        """
        Подпись: SHA256 от {account_id}{amount}{transaction_id}{user_id}{secret_key}
        (порядок полей по ТЗ).
        """
        try:
            concatenated = (
                str(payload["account_id"])
                + str(payload["amount"])
                + str(payload["transaction_id"])
                + str(payload["user_id"])
                + settings.webhook_secret_key
            )
            expected = hashlib.sha256(concatenated.encode()).hexdigest()
            ok = expected == payload["signature"]
            logger.info(
                "Валидация подписи webhook",
                transaction_id=payload["transaction_id"],
                is_valid=ok,
            )
            return ok
        except KeyError as e:
            logger.error(
                "Отсутствует обязательное поле в webhook",
                missing_field=str(e),
                data=payload,
            )
            return False
        except Exception as e:
            logger.error(
                "Ошибка при валидации подписи",
                error=str(e),
                data=payload,
            )
            return False

    async def get_payment_by_transaction_id(self, transaction_id: str) -> Payment:
        """Получение платежа по transaction_id"""
        result = await self.db.execute(
            select(Payment).where(Payment.transaction_id == transaction_id)
        )
        payment = result.scalar_one_or_none()
        if payment is None:
            raise ValueError(f"Платеж с transaction_id {transaction_id} не найден")
        return payment

    async def process_payment(self, payment_data: PaymentWebhook) -> Payment:
        """Обработка платежа от webhook'а"""
        if not self._webhook_signature_valid(payment_data.model_dump()):
            raise InvalidWebhookSignatureError()

        tx_id = str(payment_data.transaction_id)
        result = await self.db.execute(
            select(Payment).where(Payment.transaction_id == tx_id)
        )
        existing_payment = result.scalar_one_or_none()

        if existing_payment:
            logger.info(
                "Платеж уже существует, возвращаем существующий",
                transaction_id=payment_data.transaction_id,
                payment_id=existing_payment.id,
            )
            return existing_payment

        account = await self.account_service.get_account_optional(
            payment_data.account_id
        )
        if account is None:
            logger.info(
                "Счет не найден, создаем новый",
                account_id=payment_data.account_id,
                user_id=payment_data.user_id,
            )
            account = await self.account_service.create_account_with_id(
                payment_data.account_id, payment_data.user_id
            )
        elif account.user_id != payment_data.user_id:
            raise AccountUserMismatchError()

        payment_row = {
            "transaction_id": tx_id,
            "user_id": payment_data.user_id,
            "account_id": payment_data.account_id,
            "amount": payment_data.amount,
        }

        payment = await self._save_payment_and_credit_account(
            payment_row,
            payment_data.account_id,
            payment_data.amount,
        )

        logger.info(
            "Платеж успешно обработан",
            payment_id=payment.id,
            transaction_id=payment.transaction_id,
            amount=payment.amount,
            account_id=payment.account_id,
        )

        return payment

    async def _save_payment_and_credit_account(
        self,
        payment_row: dict,
        account_id: int,
        amount: Decimal,
    ) -> Payment:
        """Сохранить платеж и начислить сумму на счёт в одной транзакции БД."""
        tx_id = payment_row["transaction_id"]
        try:
            payment = await self.payment_repo.create(self.db, payment_row, commit=False)
            await self.account_service.update_account_balance(
                account_id, amount, commit=False
            )
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            result = await self.db.execute(
                select(Payment).where(Payment.transaction_id == tx_id)
            )
            existing = result.scalar_one_or_none()
            if existing:
                logger.info(
                    "Платеж уже существует",
                    transaction_id=tx_id,
                    payment_id=existing.id,
                )
                return existing
            logger.exception(
                "IntegrityError при сохранении платежа без дубликата в БД",
                transaction_id=tx_id,
            )
            raise

        await self.db.refresh(payment)
        return payment

    async def get_user_payments(self, user_id: int) -> List[Payment]:
        """Получение всех платежей пользователя"""
        result = await self.db.execute(
            select(Payment).where(Payment.user_id == user_id)
        )
        payments = result.scalars().all()
        return list(payments)
