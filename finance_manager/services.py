from datetime import datetime
from typing import List, Dict, Tuple, Optional, Callable, Any
from functools import reduce

import pandas as pd

from models import Transaction, Budget, TransactionType
from storage import JSONStorage
from utils import generate_id, get_month_range


class FinanceService:
    """财务管理核心服务"""
    def __init__(self, storage: JSONStorage):
        self.storage = storage

    def add_income(self, amount: float, category: str, description: str = "", date: Optional[datetime] = None) -> Transaction:
        """添加收入记录"""
        try:
            transaction = Transaction(
                id=generate_id(),
                amount=amount,
                type=TransactionType.INCOME,
                category=category,
                description=description,
                date=date or datetime.now()
            )
            self.storage.add_transaction(transaction)
            return transaction
        except ValueError as e:
            raise ValueError(f"添加收入失败：{e}")

    def add_expense(self, amount: float, category: str, description: str = "", date: Optional[datetime] = None) -> Transaction:
        """添加支出记录（内部转为负数）"""
        try:
            transaction = Transaction(
                id=generate_id(),
                amount=-abs(amount),  # 确保支出为负数
                type=TransactionType.EXPENSE,
                category=category,
                description=description,
                date=date or datetime.now()
            )
            self.storage.add_transaction(transaction)
            return transaction
        except ValueError as e:
            raise ValueError(f"添加支出失败：{e}")

    def delete_transaction(self, transaction_id: str) -> bool:
        """删除交易记录"""
        return self.storage.delete_transaction(transaction_id)

    def get_transactions_by_date(self, start_date: datetime, end_date: datetime) -> List[Transaction]:
        """按日期范围查询交易记录"""
        return [
            t for t in self.storage.get_transactions()
            if start_date <= t.date <= end_date
        ]

    def get_monthly_summary(self, year: int, month: int) -> Dict[str, float]:
        """获取月度收支汇总"""
        start, end = get_month_range(year, month)
        monthly_trans = self.get_transactions_by_date(start, end)

        # 计算总收入、总支出、结余
        income = sum(t.amount for t in monthly_trans if t.type == TransactionType.INCOME)
        expense = sum(t.amount for t in monthly_trans if t.type == TransactionType.EXPENSE)
        balance = income + expense  # 支出为负数，所以是income - abs(expense)

        return {
            "income": round(income, 2),
            "expense": round(expense, 2),
            "balance": round(balance, 2)
        }

    def get_category_breakdown(self, year: int, month: int, type_: Optional[TransactionType] = None) -> Dict[str, float]:
        """按分类统计收支（可选类型过滤）"""
        start, end = get_month_range(year, month)
        monthly_trans = self.get_transactions_by_date(start, end)

        # 过滤类型（如只看支出）
        if type_:
            monthly_trans = [t for t in monthly_trans if t.type == type_]

        # 按分类汇总（使用reduce函数式编程）
        def reducer(acc: Dict[str, float], trans: Transaction) -> Dict[str, float]:
            cat = trans.category
            acc[cat] = acc.get(cat, 0.0) + trans.amount
            return acc

        breakdown = reduce(reducer, monthly_trans, {})
        # 保留两位小数
        return {k: round(v, 2) for k, v in breakdown.items()}

    def set_monthly_budget(self, year: int, month: int, category: str, limit: float) -> Budget:
        """设置月度预算"""
        if limit <= 0:
            raise ValueError("预算限额必须为正数")
        budget = Budget(year=year, month=month, category=category, limit=limit)
        self.storage.add_budget(budget)
        return budget

    def get_budget_status(self, year: int, month: int) -> List[Dict[str, Any]]:
        """获取预算执行状态（实际支出vs预算）"""
        # 获取当月预算
        monthly_budgets = [
            b for b in self.storage.get_budgets()
            if b.year == year and b.month == month
        ]
        if not monthly_budgets:
            return []

        # 获取当月各分类支出
        expense_breakdown = self.get_category_breakdown(year, month, TransactionType.EXPENSE)
        # 支出为负数，取绝对值
        expense_breakdown = {k: abs(v) for k, v in expense_breakdown.items()}

        # 计算每个预算的使用情况
        status_list = []
        for budget in monthly_budgets:
            actual = expense_breakdown.get(budget.category, 0.0)
            status_list.append({
                "category": budget.category,
                "budget": budget.limit,
                "actual": actual,
                "remaining": round(budget.limit - actual, 2),
                "usage_rate": round(actual / budget.limit * 100, 1) if budget.limit != 0 else 0.0
            })
        return status_list

    def to_dataframe(self) -> pd.DataFrame:
        """转换交易记录为DataFrame（用于可视化）"""
        transactions = self.storage.get_transactions()
        data = [
            {
                "id": t.id,
                "amount": t.amount,
                "type": str(t.type),
                "category": t.category,
                "description": t.description,
                "date": t.date,
                "year": t.date.year,
                "month": t.date.month,
                "day": t.date.day
            }
            for t in transactions
        ]
        return pd.DataFrame(data)
