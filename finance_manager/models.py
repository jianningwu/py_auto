from dataclasses import dataclass, field
from enum import Enum, auto
from datetime import datetime
from typing import List, Optional


# 枚举：交易类型（收入/支出）
class TransactionType(Enum):
    INCOME = auto()    # 收入
    EXPENSE = auto()   # 支出

    def __str__(self) -> str:
        return self.name.lower()


# 数据类：交易记录（使用dataclass简化代码）
@dataclass(order=True)
class Transaction:
    """单条收支记录模型"""
    id: str = field(compare=False)  # 唯一ID（不参与排序）
    amount: float                   # 金额（正为收入，负为支出）
    type: TransactionType           # 类型
    category: str                   # 分类（如"工资"、"餐饮"）
    description: str = field(default="", compare=False)  # 描述
    date: datetime = field(default_factory=datetime.now)  # 日期（默认当前时间）

    def __post_init__(self):
        """初始化后验证数据"""
        if self.type == TransactionType.INCOME and self.amount <= 0:
            raise ValueError("收入金额必须为正数")
        if self.type == TransactionType.EXPENSE and self.amount >= 0:
            raise ValueError("支出金额必须为负数")


# 数据类：月度预算
@dataclass
class Budget:
    """月度预算模型"""
    year: int
    month: int
    category: str
    limit: float  # 预算限额

    @property
    def period(self) -> str:
        """返回年月字符串（如"2023-10"）"""
        return f"{self.year}-{self.month:02d}"
