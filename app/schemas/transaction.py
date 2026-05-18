from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional
from decimal import Decimal

class TransactionCreate(BaseModel):
    """Схема создания транзакции"""
    amount: Decimal = Field(..., gt=0, description="Сумма (положительная)")
    description: Optional[str] = Field(None, max_length=255)
    category_id: int = Field(..., description="ID категории")
    transaction_date: datetime = Field(default_factory=datetime.utcnow)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "amount": 1500.50,
                "description": "Покупка в магазине",
                "category_id": 1,
                "transaction_date": "2024-01-15T10:30:00Z"
            }
        }
    )

class TransactionUpdate(BaseModel):
    """Схема обновления транзакции"""
    amount: Optional[Decimal] = Field(None, gt=0)
    description: Optional[str] = Field(None, max_length=255)
    category_id: Optional[int] = None
    transaction_date: Optional[datetime] = None

class TransactionResponse(BaseModel):
    """Ответ с данными транзакции"""
    id: int
    amount: Decimal
    description: Optional[str]
    category_id: int
    user_id: int
    transaction_date: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TransactionList(BaseModel):
    """Пагинированный список транзакций"""
    items: list[TransactionResponse]
    total: int
    page: int
    limit: int

class AnalyticsResponse(BaseModel):
    """Ответ аналитики: суммы по категориям"""
    category_id: int
    category_name: str
    total_amount: Decimal
    transaction_count: int

class MonthlyReportResponse(BaseModel):
    """Месячный отчёт"""
    month: str  # "2024-01"
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal
    transactions_count: int
    categories: list[AnalyticsResponse]