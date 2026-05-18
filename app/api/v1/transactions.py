"""
Роуты для работы с транзакциями.
CRUD + аналитика + отчёты.
"""
# 🔥 ВАЖНО: эти импорты должны быть в начале
from fastapi import APIRouter, Depends, Query, status
from datetime import datetime
from decimal import Decimal

from app.schemas.transaction import (
    TransactionCreate, TransactionUpdate, TransactionResponse,
    TransactionList, AnalyticsResponse, MonthlyReportResponse
)
from app.schemas.user import UserResponse
from app.dependencies.auth import get_current_user, get_transaction_service
from app.services.transaction import TransactionService

# 🔥 КРИТИЧНО: создаём router с правильным префиксом и тегами
router = APIRouter(prefix="/transactions", tags=["Transactions"])

# 🔥 Дальше идут эндпоинты...
@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    transaction_in: TransactionCreate,
    current_user: UserResponse = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service)
):
    """Создать новую транзакцию"""
    return await service.create(transaction_in, user_id=current_user.id)

@router.get("", response_model=TransactionList)
async def list_transactions(
    current_user: UserResponse = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    category_id: int | None = Query(None),
    start_date: datetime | None = Query(None),
    end_date: datetime | None = Query(None),
    min_amount: Decimal | None = Query(None),
    max_amount: Decimal | None = Query(None)
):
    """Получить транзакции с фильтрами и пагинацией"""
    return await service.get_all(
        user_id=current_user.id,
        page=page, limit=limit,
        category_id=category_id,
        start_date=start_date, end_date=end_date,
        min_amount=min_amount, max_amount=max_amount
    )

@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: int,
    current_user: UserResponse = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service)
):
    """Получить транзакцию по ID"""
    return await service.get_by_id(id=transaction_id, user_id=current_user.id)

@router.put("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: int,
    transaction_in: TransactionUpdate,
    current_user: UserResponse = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service)
):
    """Обновить транзакцию"""
    return await service.update(id=transaction_id, user_id=current_user.id, transaction_in=transaction_in)

@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    transaction_id: int,
    current_user: UserResponse = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service)
):
    """Удалить транзакцию"""
    await service.delete(id=transaction_id, user_id=current_user.id)
    return None

@router.get("/analytics", response_model=list[AnalyticsResponse])
async def get_analytics(
    current_user: UserResponse = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service),
    start_date: datetime = Query(...),
    end_date: datetime = Query(...)
):
    """Аналитика: суммы по категориям за период"""
    return await service.get_analytics(
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )

@router.get("/reports/monthly", response_model=MonthlyReportResponse)
async def get_monthly_report(
    current_user: UserResponse = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service),
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12)
):
    """Месячный финансовый отчёт"""
    return await service.get_monthly_report(
        user_id=current_user.id,
        year=year,
        month=month
    )