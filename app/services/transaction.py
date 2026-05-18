from datetime import datetime
from decimal import Decimal
from fastapi import HTTPException, status

from app.models.transaction import Transaction
from app.repositories.transaction import TransactionRepository
from app.repositories.category import CategoryRepository
from app.schemas.transaction import (
    TransactionCreate, TransactionUpdate, TransactionResponse, 
    TransactionList, AnalyticsResponse, MonthlyReportResponse
)

class TransactionService:
    def __init__(
        self,
        transaction_repo: TransactionRepository,
        category_repo: CategoryRepository
    ):
        self.transaction_repo = transaction_repo
        self.category_repo = category_repo

    async def create(self, transaction_in: TransactionCreate, user_id: int) -> TransactionResponse:
        """Создать транзакцию с проверкой принадлежности категории"""
        category = await self.category_repo.get_by_id_and_user(transaction_in.category_id, user_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        
        transaction = await self.transaction_repo.create(
            amount=transaction_in.amount,
            description=transaction_in.description,
            category_id=transaction_in.category_id,
            user_id=user_id,
            transaction_date=transaction_in.transaction_date
        )
        return TransactionResponse.model_validate(transaction)

    async def get_all(
        self,
        user_id: int,
        page: int = 1,
        limit: int = 50,
        category_id: int | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
    ) -> TransactionList:
        """Получить транзакции с фильтрами и пагинацией"""
        skip = (page - 1) * limit
        items = await self.transaction_repo.get_all_by_user(
            user_id, skip=skip, limit=limit,
            category_id=category_id, start_date=start_date, end_date=end_date,
            min_amount=min_amount, max_amount=max_amount
        )
        total = await self.transaction_repo.count_by_user(
            user_id, category_id=category_id, start_date=start_date, end_date=end_date
        )
        
        return TransactionList(
            items=[TransactionResponse.model_validate(t) for t in items],
            total=total,
            page=page,
            limit=limit
        )

    async def get_by_id(self, id: int, user_id: int) -> TransactionResponse:
        """Получить транзакцию по ID"""
        transaction = await self.transaction_repo.get_by_id_and_user(id, user_id)
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        return TransactionResponse.model_validate(transaction)

    async def update(self, id: int, user_id: int, transaction_in: TransactionUpdate) -> TransactionResponse:
        """Обновить транзакцию"""
        update_data = transaction_in.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(status_code=400, detail="No data to update")
            
        if "category_id" in update_data:
            category = await self.category_repo.get_by_id_and_user(update_data["category_id"], user_id)
            if not category:
                raise HTTPException(status_code=404, detail="Category not found")
        
        transaction = await self.transaction_repo.update_by_id_and_user(id, user_id, **update_data)
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        return TransactionResponse.model_validate(transaction)

    async def delete(self, id: int, user_id: int) -> bool:
        """Удалить транзакцию"""
        transaction = await self.transaction_repo.get_by_id_and_user(id, user_id)
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        await self.transaction_repo.delete(transaction)
        return True

    async def get_analytics(self, user_id: int, start_date: datetime, end_date: datetime) -> list[AnalyticsResponse]:
        """
        🔥 Аналитика: суммы по категориям за период.
        Оптимизировано: репозиторий уже возвращает category_name через JOIN,
        поэтому дополнительных запросов в БД нет.
        """
        raw = await self.transaction_repo.get_analytics_by_category(user_id, start_date, end_date)
        # Прямая валидация списка словарей в Pydantic-модели
        return [AnalyticsResponse.model_validate(item) for item in raw]

    async def get_monthly_report(self, user_id: int, year: int, month: int) -> MonthlyReportResponse:
        """Месячный отчёт: базовые метрики + детализация по категориям"""
        from datetime import date
        from calendar import monthrange
        
        report = await self.transaction_repo.get_monthly_report(user_id, year, month)
        
        start_date = date(year, month, 1)
        _, last_day = monthrange(year, month)
        end_date = date(year, month, last_day)
        
        categories = await self.get_analytics(user_id, start_date, end_date)
        
        return MonthlyReportResponse(
            month=report["month"],
            total_income=report["total_income"],
            total_expense=report["total_expense"],
            balance=report["balance"],
            transactions_count=report["transactions_count"],
            categories=categories
        )