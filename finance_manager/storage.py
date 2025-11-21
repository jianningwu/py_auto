import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from models import Transaction, Budget, TransactionType
from utils import ensure_dir_exists, timing_decorator


# 自定义JSON编码器（处理datetime类型）
class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj: Any) -> Any:
        if isinstance(obj, datetime):
            return obj.isoformat()  # 转换为ISO格式字符串
        if isinstance(obj, TransactionType):
            return obj.name  # 存储枚举名称
        return super().default(obj)


class JSONStorage:
    """基于JSON文件的存储管理器（上下文管理器）"""
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        ensure_dir_exists(self.data_dir)
        self.transactions_path = Path(self.data_dir) / "transactions.json"
        self.budgets_path = Path(self.data_dir) / "budgets.json"

    def __enter__(self) -> "JSONStorage":
        """进入上下文：加载数据"""
        self.load()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """退出上下文：自动保存数据"""
        self.save()

    def load(self) -> None:
        """加载数据（从JSON文件）"""
        # 加载交易记录
        if self.transactions_path.exists():
            with open(self.transactions_path, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    self.transactions = [self._dict_to_transaction(item) for item in data]
                except json.JSONDecodeError:
                    self.transactions = []
        else:
            self.transactions = []

        # 加载预算
        if self.budgets_path.exists():
            with open(self.budgets_path, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    self.budgets = [self._dict_to_budget(item) for item in data]
                except json.JSONDecodeError:
                    self.budgets = []
        else:
            self.budgets = []

    @timing_decorator
    def save(self) -> None:
        """保存数据（到JSON文件）"""
        # 保存交易记录
        with open(self.transactions_path, "w", encoding="utf-8") as f:
            json.dump(
                [self._transaction_to_dict(t) for t in self.transactions],
                f,
                cls=DateTimeEncoder,
                ensure_ascii=False,
                indent=2
            )

        # 保存预算
        with open(self.budgets_path, "w", encoding="utf-8") as f:
            json.dump(
                [self._budget_to_dict(b) for b in self.budgets],
                f,
                ensure_ascii=False,
                indent=2
            )

    # 类型转换：Transaction <-> dict
    @staticmethod
    def _transaction_to_dict(t: Transaction) -> Dict[str, Any]:
        return {
            "id": t.id,
            "amount": t.amount,
            "type": t.type,
            "category": t.category,
            "description": t.description,
            "date": t.date
        }

    @staticmethod
    def _dict_to_transaction(data: Dict[str, Any]) -> Transaction:
        return Transaction(
            id=data["id"],
            amount=data["amount"],
            type=TransactionType[data["type"]],  # 从字符串恢复枚举
            category=data["category"],
            description=data.get("description", ""),
            date=datetime.fromisoformat(data["date"])  # 从ISO字符串恢复datetime
        )

    # 类型转换：Budget <-> dict
    @staticmethod
    def _budget_to_dict(b: Budget) -> Dict[str, Any]:
        return {
            "year": b.year,
            "month": b.month,
            "category": b.category,
            "limit": b.limit
        }

    @staticmethod
    def _dict_to_budget(data: Dict[str, Any]) -> Budget:
        return Budget(
            year=data["year"],
            month=data["month"],
            category=data["category"],
            limit=data["limit"]
        )

    # 交易记录操作
    def add_transaction(self, transaction: Transaction) -> None:
        self.transactions.append(transaction)

    def get_transactions(self) -> List[Transaction]:
        return self.transactions.copy()  # 返回副本避免外部修改

    def delete_transaction(self, transaction_id: str) -> bool:
        """删除交易记录，返回是否成功"""
        original_count = len(self.transactions)
        self.transactions = [t for t in self.transactions if t.id != transaction_id]
        return len(self.transactions) < original_count

    # 预算操作
    def add_budget(self, budget: Budget) -> None:
        # 移除同年月同分类的旧预算
        self.budgets = [
            b for b in self.budgets
            if not (b.year == budget.year and b.month == budget.month and b.category == budget.category)
        ]
        self.budgets.append(budget)

    def get_budgets(self) -> List[Budget]:
        return self.budgets.copy()
