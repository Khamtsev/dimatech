from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.core.security import verify_token
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.account import AccountCreate, AccountResponse
from app.schemas.payment import PaymentResponse
from app.services.user_service import UserService
from app.services.account_service import AccountService
from app.services.payment_service import PaymentService
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)
):
    """Получение текущего пользователя по токену"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось проверить учетные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = verify_token(token)
    if payload is None:
        raise credentials_exception

    user_id = payload.get("user_id")
    if user_id is None:
        raise credentials_exception

    user_service = UserService(db)
    user = await user_service.get_user(user_id)
    if user is None:
        raise credentials_exception

    return user


async def get_current_admin_user(current_user=Depends(get_current_user)):
    """Проверка прав администратора"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав"
        )
    return current_user


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user=Depends(get_current_user)):
    """Получение информации о текущем пользователе"""
    return current_user


@router.get("/me/accounts", response_model=List[AccountResponse])
async def get_user_accounts(
    current_user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Получение счетов текущего пользователя"""
    account_service = AccountService(db)
    return await account_service.get_user_accounts(current_user.id)


@router.get("/me/payments", response_model=List[PaymentResponse])
async def get_my_payments(
    current_user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Получение платежей текущего пользователя"""
    payment_service = PaymentService(db)
    return await payment_service.get_user_payments(current_user.id)


@router.get("/", response_model=List[UserResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    current_admin=Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """Получение списка всех пользователей (только для админов)"""
    user_service = UserService(db)
    return await user_service.get_users(skip=skip, limit=limit)


@router.post("/", response_model=UserResponse)
async def create_user(
    user: UserCreate,
    current_admin=Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """Создание нового пользователя (только для админов)"""
    user_service = UserService(db)
    return await user_service.create_user(user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_admin=Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """Обновление пользователя (только для админов)"""
    user_service = UserService(db)
    updated_user = await user_service.update_user(user_id, user_update)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден"
        )
    return updated_user


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    current_admin=Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """Удаление пользователя (только для админов)"""
    user_service = UserService(db)
    success = await user_service.delete_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден"
        )
    return {"message": "Пользователь удален"}


@router.get("/{user_id}/accounts", response_model=List[AccountResponse])
async def get_user_accounts_admin(
    user_id: int,
    current_admin=Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """Получение счетов пользователя (только для админов)"""
    account_service = AccountService(db)
    return await account_service.get_user_accounts(user_id)


@router.post("/{user_id}/accounts", response_model=AccountResponse)
async def create_user_account(
    user_id: int,
    account: AccountCreate,
    current_admin=Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """Создание счета для пользователя (только для админов)"""
    account_service = AccountService(db)
    return await account_service.create_account(user_id, account)
