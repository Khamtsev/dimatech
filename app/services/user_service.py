from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.errors.exceptions import EmailAlreadyExistsError
from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.repositories.user_repository import UserRepository
from app.core.logging import get_logger

logger = get_logger(__name__)


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository()

    async def get_user(self, user_id: int) -> Optional[User]:
        """Получение пользователя по ID"""
        return await self.user_repo.get(self.db, user_id)

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Получение пользователя по email"""
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Получение списка пользователей с пагинацией"""
        users = await self.user_repo.get_all(self.db, skip=skip, limit=limit)
        return list(users) if users else []  # type: ignore

    async def create_user(self, user_create: UserCreate) -> User:
        """Создание нового пользователя"""
        # Проверяем, что email уникален
        existing_user = await self.get_user_by_email(user_create.email)
        if existing_user:
            raise EmailAlreadyExistsError()

        # Хешируем пароль
        hashed_password = get_password_hash(user_create.password)

        user_data = {
            "email": user_create.email,
            "hashed_password": hashed_password,
            "full_name": user_create.full_name,
            "is_admin": False,
        }

        user = await self.user_repo.create(self.db, user_data)
        logger.info("Создан новый пользователь", user_id=user.id, email=user.email)
        return user

    async def update_user(
        self, user_id: int, user_update: UserUpdate
    ) -> Optional[User]:
        """Обновление пользователя"""
        user = await self.get_user(user_id)
        if not user:
            return None

        update_data = {}

        if user_update.email is not None:
            # Проверяем уникальность email
            existing_user = await self.get_user_by_email(user_update.email)
            if existing_user and existing_user.id != user_id:
                raise EmailAlreadyExistsError()
            update_data["email"] = user_update.email

        if user_update.full_name is not None:
            update_data["full_name"] = user_update.full_name

        if user_update.password is not None:
            update_data["hashed_password"] = get_password_hash(user_update.password)

        if update_data:
            updated_user = await self.user_repo.update(self.db, user_id, update_data)
            logger.info("Пользователь обновлен", user_id=user_id)
            return updated_user

        return user

    async def delete_user(self, user_id: int) -> bool:
        """Удаление пользователя"""
        success = await self.user_repo.delete(self.db, user_id)
        if success:
            logger.info("Пользователь удален", user_id=user_id)
        return success

    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Аутентификация пользователя"""
        user = await self.get_user_by_email(email)
        if not user:
            return None

        if not verify_password(password, user.hashed_password):  # type: ignore
            return None

        logger.info("Пользователь аутентифицирован", user_id=user.id, email=user.email)
        return user
