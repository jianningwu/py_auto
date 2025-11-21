import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.font_manager import FontProperties
from typing import Dict, List, Any

# 设置中文字体（避免乱码）
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False  # 正确显示负号


class FinanceVisualizer:
    """财务数据可视化工具"""
    @staticmethod
    def plot_monthly_summary(summary: Dict[str, float], year: int, month: int) -> None:
        """绘制月度收支汇总饼图"""
        labels = ["收入", "支出"]
        sizes = [summary["income"], abs(summary["expense"])]  # 支出取绝对值
        colors = ["#4CAF50", "#F44336"]

        plt.figure(figsize=(8, 6))
        plt.pie(sizes, labels=labels, colors=colors, autopct="%1.1f%%", startangle=90)
        plt.title(f"{year}年{month}月收支占比")
        plt.axis("equal")  # 保证饼图为正圆形
        plt.tight_layout()
        plt.show()

    @staticmethod
    def plot_category_breakdown(breakdown: Dict[str, float], title: str) -> None:
        """绘制分类收支条形图"""
        if not breakdown:
            print("没有数据可绘制")
            return

        categories = list(breakdown.keys())
        values = list(breakdown.values())

        plt.figure(figsize=(10, 6))
        bars = plt.bar(categories, values, color="#2196F3")

        # 在柱状图上标注数值
        for bar in bars:
            height = bar.get_height()
            plt.text(
                bar.get_x() + bar.get_width()/2., height,
                f"{height:.2f}",
                ha="center", va="bottom"
            )

        plt.title(title)
        plt.xlabel("分类")
        plt.ylabel("金额（元）")
        plt.xticks(rotation=45)  # 分类名旋转45度避免重叠
        plt.tight_layout()
        plt.show()

    @staticmethod
    def plot_budget_status(status_list: List[Dict[str, Any]], year: int, month: int) -> None:
        """绘制预算执行情况对比图"""
        if not status_list:
            print("没有预算数据可绘制")
            return

        categories = [item["category"] for item in status_list]
        budgets = [item["budget"] for item in status_list]
        actuals = [item["actual"] for item in status_list]

        x = range(len(categories))
        width = 0.35  # 柱状图宽度

        plt.figure(figsize=(12, 6))
        plt.bar([i - width/2 for i in x], budgets, width, label="预算")
        plt.bar([i + width/2 for i in x], actuals, width, label="实际")

        plt.xlabel("分类")
        plt.ylabel("金额（元）")
        plt.title(f"{year}年{month}月预算执行情况")
        plt.xticks(x, categories, rotation=45)
        plt.legend()
        plt.tight_layout()
        plt.show()

    @staticmethod
    def plot_trend_over_time(df: pd.DataFrame, year: int) -> None:
        """绘制年度收支趋势线图"""
        # 按月份分组汇总
        monthly_data = df[df["year"] == year].groupby("month").agg({
            "amount": lambda x: x.sum()
        }).reset_index()

        if monthly_data.empty:
            print(f"没有{year}年的数据可绘制")
            return

        plt.figure(figsize=(12, 6))
        plt.plot(
            monthly_data["month"],
            monthly_data["amount"],
            marker="o", color="#FF9800", linewidth=2
        )

        plt.title(f"{year}年每月收支趋势")
        plt.xlabel("月份")
        plt.ylabel("结余（元）")
        plt.xticks(range(1, 13))  # 显示1-12月
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.show()
