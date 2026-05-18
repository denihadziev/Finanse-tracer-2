from datetime import datetime
from decimal import Decimal
from sqlalchemy import select, func, and_, case, false, true
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.transaction import Transaction
from app.models.category import Category  # 🔥 КРИТИЧНО: добавлен импорт
from app.repositories.base import BaseRepository


class TransactionRepository(BaseRepository[Transaction]):
    def __init__(self, db: AsyncSession):
        super().__init__(Transaction, db)

    async def get_all_by_user(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        category_id: int | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
    ) -> list[Transaction]:
        """Получить транзакции с фильтрами"""
        query = select(Transaction).where(Transaction.user_id == user_id)
        
        if category_id:
            query = query.where(Transaction.category_id == category_id)
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)
        if min_amount:
            query = query.where(Transaction.amount >= min_amount)
        if max_amount:
            query = query.where(Transaction.amount <= max_amount)
            
        query = query.order_by(Transaction.transaction_date.desc()).offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def count_by_user(
        self,
        user_id: int,
        category_id: int | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> int:
        """Посчитать транзакции с фильтрами"""
        query = select(func.count(Transaction.id)).where(Transaction.user_id == user_id)
        if category_id:
            query = query.where(Transaction.category_id == category_id)
        if start_date:
            query = query.where(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.where(Transaction.transaction_date <= end_date)
        result = await self.db.execute(query)
        return result.scalar_one()

    async def get_by_id_and_user(self, id: int, user_id: int) -> Transaction | None:
        """Получить транзакцию по ID с проверкой принадлежности"""
        result = await self.db.execute(
            select(Transaction).where(
                and_(Transaction.id == id, Transaction.user_id == user_id)
            )
        )
        return result.scalars().first()

    async def update_by_id_and_user(self, id: int, user_id: int, **kwargs) -> Transaction | None:
        """Обновить транзакцию с проверкой принадлежности"""
        transaction = await self.get_by_id_and_user(id, user_id)
        if not transaction:
            return None
        for key, value in kwargs.items():
            setattr(transaction, key, value)
        await self.db.commit()
        await self.db.refresh(transaction)
        return transaction

    async def get_analytics_by_category(self, user_id: int, start_date: datetime, end_date: datetime) -> list[dict]:
        """
        🔥 Аналитика: суммы по категориям за период.
        Возвращает список dict с ключами, точно соответствующими AnalyticsResponse.
        """
        query = (
            select(
                Category.id.label("category_id"),
                Category.name.label("category_name"),  # 🔥 КРИТИЧНО: добавляем name
                func.sum(func.abs(Transaction.amount)).label("total_amount"),
                func.count(Transaction.id).label("transaction_count")
            )
            .join(Category, Transaction.category_id == Category.id)  # 🔥 КРИТИЧНО: JOIN
            .where(
                Transaction.user_id == user_id,
                Transaction.transaction_date >= start_date,
                Transaction.transaction_date <= end_date
            )
            .group_by(Category.id, Category.name)  # 🔥 Группируем по обоим полям
        )
        
        result = await self.db.execute(query)
        
        # 🔥 Явно создаём dict с правильными ключами для Pydantic
        analytics = []
        for row in result.all():
            analytics.append({
                "category_id": row.category_id,
                "category_name": row.category_name,  # ← Теперь это есть!
                "total_amount": row.total_amount or Decimal("0"),
                "transaction_count": row.transaction_count or 0
            })
        
        return analytics

    async def get_monthly_report(self, user_id: int, year: int, month: int) -> dict:
        """Месячный отчёт: доходы/расходы/баланс"""
        from datetime import date
        from calendar import monthrange
        
        start_date = date(year, month, 1)
        _, last_day = monthrange(year, month)
        end_date = date(year, month, last_day)
        
        # 🔥 Синтаксис SQLAlchemy 2.0: case((condition, value), else_=default)
        query = select(
            func.sum(
                case((Category.is_expense == false(), Transaction.amount), else_=0)
            ).label("total_income"),
            func.sum(
                case((Category.is_expense == true(), Transaction.amount), else_=0)
            ).label("total_expense"),
            func.count(Transaction.id).label("count")
        ).join(
            Category, Transaction.category_id == Category.id
        ).where(
            and_(
                Transaction.user_id == user_id,
                Transaction.transaction_date >= start_date,
                Transaction.transaction_date <= end_date
            )
        )
        
        result = await self.db.execute(query)
        row = result.first()
        
        # Защита на случай, если в месяце вообще не было транзакций
        if not row:
            return {
                "month": f"{year}-{month:02d}",
                "total_income": Decimal("0"),
                "total_expense": Decimal("0"),
                "balance": Decimal("0"),
                "transactions_count": 0
            }
            
        return {
            "month": f"{year}-{month:02d}",
            "total_income": row.total_income or Decimal("0"),
            "total_expense": row.total_expense or Decimal("0"),
            "balance": (row.total_income or Decimal("0")) - (row.total_expense or Decimal("0")),
            "transactions_count": row.count or 0
        }