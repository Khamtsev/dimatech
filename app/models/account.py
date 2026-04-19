from decimal import Decimal

from sqlalchemy import Column, Integer, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    balance = Column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)

    user = relationship("User", back_populates="accounts")
    payments = relationship("Payment", back_populates="account")
