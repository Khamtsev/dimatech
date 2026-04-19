from app.repositories.base import BaseRepository
from app.models.account import Account


class AccountRepository(BaseRepository[Account]):
    """Репозиторий для работы со счетами"""

    def __init__(self):
        super().__init__(Account)
