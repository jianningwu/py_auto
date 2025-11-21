#!../env/bin/python

import sys
from datetime import datetime
#表格格式化输出
from tabulate import tabulate

from storage import JSONStorage
from services import FinanceService
from visualization import FinanceVisualizer
from utils import validate_date


def print_menu() -> None:
    """打印主菜单"""
    print("\n===== 个人财务管理系统 =====")
    print("1. 记录收入")
    print("2. 记录支出")
    print("3. 删除交易记录")
    print("4. 查看交易记录（按日期）")
    print("5. 查看月度汇总")
    print("6. 查看分类统计")
    print("7. 设置月度预算")
    print("8. 查看预算执行情况")
    print("9. 数据可视化")
    print("0. 退出系统")
    print("============================")


def main():
    # 初始化存储和服务
    with JSONStorage() as storage:
        service = FinanceService(storage)
        visualizer = FinanceVisualizer()

        while True:
            print_menu()
            try:
                choice = input("请输入操作编号：").strip()

                if choice == "1":
                    # 记录收入
                    amount = float(input("请输入收入金额：").strip())
                    category = input("请输入收入分类（如工资、兼职）：").strip()
                    desc = input("请输入备注（可选）：").strip()
                    date_str = input("请输入日期（YYYY-MM-DD/今天/昨天，默认今天）：").strip()
                    date = validate_date(date_str) if date_str else None

                    trans = service.add_income(amount, category, desc, date)
                    print(f"✅ 收入记录添加成功（ID: {trans.id}）")

                elif choice == "2":
                    # 记录支出
                    amount = float(input("请输入支出金额：").strip())
                    category = input("请输入支出分类（如餐饮、交通）：").strip()
                    desc = input("请输入备注（可选）：").strip()
                    date_str = input("请输入日期（YYYY-MM-DD/今天/昨天，默认今天）：").strip()
                    date = validate_date(date_str) if date_str else None

                    trans = service.add_expense(amount, category, desc, date)
                    print(f"✅ 支出记录添加成功（ID: {trans.id}）")

                elif choice == "3":
                    # 删除交易记录
                    trans_id = input("请输入要删除的记录ID：").strip()
                    if service.delete_transaction(trans_id):
                        print("✅ 记录删除成功")
                    else:
                        print("❌ 未找到该记录ID")

                elif choice == "4":
                    # 查看交易记录（按日期）
                    start_str = input("请输入开始日期（YYYY-MM-DD/今天/昨天）：").strip()
                    end_str = input("请输入结束日期（YYYY-MM-DD/今天/昨天）：").strip()
                    start_date = validate_date(start_str)
                    end_date = validate_date(end_str)

                    transactions = service.get_transactions_by_date(start_date, end_date)
                    if not transactions:
                        print("未找到该日期范围内的记录")
                        continue

                    # 格式化输出表格
                    table_data = [
                        [
                            t.id,
                            t.date.strftime("%Y-%m-%d"),
                            "收入" if t.type == "INCOME" else "支出",
                            t.category,
                            t.amount,
                            t.description
                        ]
                        for t in transactions
                    ]
                    print(tabulate(
                        table_data,
                        headers=["ID", "日期", "类型", "分类", "金额", "备注"],
                        tablefmt="grid"
                    ))

                elif choice == "5":
                    # 查看月度汇总
                    year = int(input("请输入年份：").strip())
                    month = int(input("请输入月份：").strip())
                    summary = service.get_monthly_summary(year, month)
                    print(f"\n{year}年{month}月财务汇总：")
                    print(f"总收入：{summary['income']}元")
                    print(f"总支出：{abs(summary['expense'])}元")
                    print(f"月结余：{summary['balance']}元")

                elif choice == "6":
                    # 查看分类统计
                    year = int(input("请输入年份：").strip())
                    month = int(input("请输入月份：").strip())
                    type_ = input("请选择类型（收入/支出，默认全部）：").strip().lower()

                    if type_ == "收入":
                        breakdown = service.get_category_breakdown(year, month, "INCOME")
                        title = f"{year}年{month}月收入分类统计"
                    elif type_ == "支出":
                        breakdown = service.get_category_breakdown(year, month, "EXPENSE")
                        breakdown = {k: abs(v) for k, v in breakdown.items()}  # 支出取绝对值
                        title = f"{year}年{month}月支出分类统计"
                    else:
                        breakdown = service.get_category_breakdown(year, month)
                        title = f"{year}年{month}月收支分类统计"

                    print(f"\n{title}：")
                    for cat, amt in breakdown.items():
                        print(f"{cat}：{amt}元")

                elif choice == "7":
                    # 设置月度预算
                    year = int(input("请输入年份：").strip())
                    month = int(input("请输入月份：").strip())
                    category = input("请输入预算分类（如餐饮、娱乐）：").strip()
                    limit = float(input("请输入预算限额：").strip())

                    budget = service.set_monthly_budget(year, month, category, limit)
                    print(f"✅ {year}年{month}月{category}预算设置成功（限额：{limit}元）")

                elif choice == "8":
                    # 查看预算执行情况
                    year = int(input("请输入年份：").strip())
                    month = int(input("请输入月份：").strip())
                    status_list = service.get_budget_status(year, month)

                    if not status_list:
                        print(f"未找到{year}年{month}月的预算设置")
                        continue

                    table_data = [
                        [
                            item["category"],
                            item["budget"],
                            item["actual"],
                            item["remaining"],
                            f"{item['usage_rate']}%"
                        ]
                        for item in status_list
                    ]
                    print(tabulate(
                        table_data,
                        headers=["分类", "预算", "实际支出", "剩余", "使用率"],
                        tablefmt="grid"
                    ))

                elif choice == "9":
                    # 数据可视化
                    viz_choice = input("1.月度收支占比 2.分类统计 3.预算执行 4.年度趋势\n请选择可视化类型：").strip()
                    year = int(input("请输入年份：").strip())

                    if viz_choice == "1":
                        month = int(input("请输入月份：").strip())
                        summary = service.get_monthly_summary(year, month)
                        visualizer.plot_monthly_summary(summary, year, month)
                    elif viz_choice == "2":
                        month = int(input("请输入月份：").strip())
                        type_ = input("收入/支出：").strip().lower()
                        if type_ == "收入":
                            breakdown = service.get_category_breakdown(year, month, "INCOME")
                            title = f"{year}年{month}月收入分类"
                        else:
                            breakdown = service.get_category_breakdown(year, month, "EXPENSE")
                            breakdown = {k: abs(v) for k, v in breakdown.items()}
                            title = f"{year}年{month}月支出分类"
                        visualizer.plot_category_breakdown(breakdown, title)
                    elif viz_choice == "3":
                        month = int(input("请输入月份：").strip())
                        status_list = service.get_budget_status(year, month)
                        visualizer.plot_budget_status(status_list, year, month)
                    elif viz_choice == "4":
                        df = service.to_dataframe()
                        visualizer.plot_trend_over_time(df, year)
                    else:
                        print("无效的可视化类型")

                elif choice == "0":
                    # 退出系统
                    print("感谢使用，再见！")
                    sys.exit(0)

                else:
                    print("❌ 无效的操作编号，请重新输入")

            except ValueError as e:
                print(f"输入错误：{e}")
            except Exception as e:
                print(f"操作失败：{e}")


if __name__ == "__main__":
    main()
