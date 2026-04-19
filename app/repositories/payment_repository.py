from app.repositories.base import BaseRepository
from app.models.payment import Payment


class PaymentRepository(BaseRepository[Payment]):
    """Репозиторий для работы с платежами"""

    def __init__(self):
        super().__init__(Payment)
