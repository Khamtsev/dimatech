from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, Sequence
from app.models.account import Account
from app.schemas.account import AccountCreate
from app.repositories.account_repository import AccountRepository
from app.core.logging import get_logger

logger = get_logger(__name__)


class AccountService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.account_repo = AccountRepository()

    async def get_user_accounts(self, user_id: int) -> Sequence[Account]:
        """Получение всех счетов пользователя"""
        result = await self.db.execute(
            select(Account).where(Account.user_id == user_id)
        )
        return result.scalars().all()

    async def get_account_optional(self, account_id: int) -> Optional[Account]:
        """Счёт по ID или None, если записи нет."""
        return await self.account_repo.get(self.db, account_id)

    async def get_account(self, account_id: int) -> Account:
        """Получение счета по ID"""
        account = await self.get_account_optional(account_id)
        if not account:
            raise ValueError(f"Счет {account_id} не найден")
        return account

    async def create_account(
        self, user_id: int, account_create: AccountCreate
    ) -> Account:
        """Создание нового счета для пользователя"""
        account_data = {
            "user_id": user_id,
            "balance": account_create.balance,
        }

        account = await self.account_repo.create(self.db, account_data)

        logger.info(
            "Создан новый счет",
            account_id=account.id,
            user_id=user_id,
            balance=account.balance,
        )
        return account

    async def create_account_with_id(self, account_id: int, user_id: int) -> Account:
        """Создание счета с указанным ID (для webhook'ов)"""
        account_data = {
            "id": account_id,
            "user_id": user_id,
            "balance": Decimal("0.00"),
        }

        account = await self.account_repo.create(self.db, account_data)
        logger.info(
            "Создан счет с указанным ID", account_id=account.id, user_id=user_id
        )
        return account

    async def update_account_balance(
        self,
        account_id: int,
        amount: Decimal,
        commit: bool = True,
    ) -> Account:
        """Обновление баланса счета"""
        account = await self.get_account(account_id)

        current = Decimal(account.balance)
        new_balance = current + amount
        update_data = {"balance": new_balance}

        updated_account = await self.account_repo.update(
            self.db, account_id, update_data, commit=commit
        )

        logger.info(
            "Баланс счета обновлен",
            account_id=account_id,
            old_balance=current,
            new_balance=new_balance,
            amount=amount,
        )

        if updated_account is None:
            raise ValueError(f"Не удалось обновить счет {account_id}")
        assert updated_account is not None
        return updated_account
