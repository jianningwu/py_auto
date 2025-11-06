import requests
from bs4 import BeautifulSoup
import time
import random
import csv
from fake_useragent import UserAgent

def get_baidu_hotsearch():
    # 1. 配置请求参数
    url = "https://top.baidu.com/board?tab=realtime"  # 百度热搜实时榜
    ua = UserAgent()
    headers = {
        "User-Agent": ua.random,  # 随机模拟浏览器UA
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1"
    }

    try:
        # 2. 发送请求（添加随机延迟，避免高频访问）
        time.sleep(random.uniform(1, 3))  # 1-3秒随机延迟
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # 抛出HTTP错误（如403、500）
        response.encoding = response.apparent_encoding  # 自动识别编码

        # 3. 解析HTML
        soup = BeautifulSoup(response.text, "lxml")
        hotsearch_list = []

        # 定位热搜条目（通过DOM结构分析，百度热搜的条目class为「category-wrap_iQLoo horizontal_1eKyQ」）
        items = soup.find_all("div", class_="category-wrap_iQLoo horizontal_1eKyQ")
        for idx, item in enumerate(items, 1):  # idx从1开始（热搜排名）
            # 提取标题
            title_tag = item.find("div", class_="c-single-text-ellipsis")
            title = title_tag.get_text(strip=True) if title_tag else "无标题"

            # 提取热度值
            hot_tag = item.find("div", class_="hot-value_1Bl1a")
            hot_value = hot_tag.get_text(strip=True) if hot_tag else "无热度"

            # 提取链接（跳转地址）
            link_tag = item.find("a", href=True)
            link = link_tag["href"] if link_tag else "无链接"
            # 补全相对链接（若存在）
            if link and not link.startswith("http"):
                link = "https://top.baidu.com" + link

            # 存储数据
            hotsearch_list.append({
                "排名": idx,
                "标题": title,
                "热度": hot_value,
                "链接": link
            })

        return hotsearch_list

    except requests.exceptions.RequestException as e:
        print(f"请求失败：{str(e)}")
        return []
    except Exception as e:
        print(f"解析失败：{str(e)}")
        return []

def save_to_csv(hotsearch_list, filename="baidu_hotsearch.csv"):
    """将热搜数据保存为CSV文件"""
    if not hotsearch_list:
        print("无数据可保存")
        return

    # 定义CSV字段
    fields = ["排名", "标题", "热度", "链接"]
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()  # 写入表头
        writer.writerows(hotsearch_list)  # 写入数据
    print(f"数据已保存到：{filename}")

if __name__ == "__main__":
    print("开始爬取百度热搜...\n")
    hotsearch_data = get_baidu_hotsearch()

    # 打印结果
    if hotsearch_data:
        for item in hotsearch_data:
            print(f"排名：{item['排名']:2d} | 标题：{item['标题']:30s} | 热度：{item['热度']:10s} | 链接：{item['链接']}")
        # 保存为CSV
        save_to_csv(hotsearch_data)
    else:
        print("未获取到热搜数据")
