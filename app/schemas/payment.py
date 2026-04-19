from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator


class PaymentWebhook(BaseModel):
    transaction_id: UUID
    account_id: int
    user_id: int
    amount: Decimal
    signature: str

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("Сумма должна быть положительной")
        return v


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    transaction_id: str
    user_id: int
    account_id: int
    amount: Decimal
