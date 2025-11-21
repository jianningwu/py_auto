import os
import uuid
import time
from datetime import datetime, timedelta
from typing import Callable, Any, TypeVar, Tuple
from functools import wraps

# 类型变量（泛型）
T = TypeVar('T')


def generate_id() -> str:
    """生成唯一ID（基于UUID）"""
    return str(uuid.uuid4())[:8]  # 取前8位简化ID


def timing_decorator(func: Callable[..., T]) -> Callable[..., T]:
    """装饰器：计算函数执行时间"""
    @wraps(func)  # 保留原函数元信息
    def wrapper(*args: Any, **kwargs: Any) -> T:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        print(f"[{func.__name__}] 执行时间: {end - start:.4f}秒")
        return result
    return wrapper


def validate_date(date_str: str) -> datetime:
    """验证日期字符串（支持'YYYY-MM-DD'或'今天'/'昨天'）"""
    if date_str == '今天':
        return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    if date_str == '昨天':
        return (datetime.now() - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    
    try:
        return datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        raise ValueError(f"日期格式错误：{date_str}，请使用'YYYY-MM-DD'、'今天'或'昨天'")


def get_month_range(year: int, month: int) -> Tuple[datetime, datetime]:
    """获取指定月份的起始和结束日期"""
    start = datetime(year, month, 1)
    if month == 12:
        end = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        end = datetime(year, month + 1, 1) - timedelta(days=1)
    return start, end


def ensure_dir_exists(path: str) -> None:
    """确保目录存在，不存在则创建"""
    if not os.path.exists(path):
        os.makedirs(path)
