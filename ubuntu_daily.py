#!/usr/bin/env python3
"""
Ubuntu日常使用脚本
提供系统更新、清理、硬件信息查看和系统健康评分等功能
"""

import os
import sys
import time
import subprocess
import platform
import psutil
import socket
from datetime import datetime

# 颜色定义
class Colors:
    RESET = "\033[0m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    PURPLE = "\033[95m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"

def print_color(text, color=Colors.RESET, bold=False, underline=False):
    """带颜色和格式的打印函数"""
    prefix = ""
    if bold:
        prefix += Colors.BOLD
    if underline:
        prefix += Colors.UNDERLINE
    
    print(f"{prefix}{color}{text}{Colors.RESET}")

def check_root():
    """检查是否以root权限运行"""
    if os.geteuid() != 0:
        print_color("错误: 此脚本需要以root权限运行", Colors.RED, bold=True)
        print_color("请使用 sudo 命令运行: sudo python3 ubuntu-daily.py", Colors.YELLOW)
        sys.exit(1)

def run_command(command, description="执行命令", silent=False):
    """执行系统命令并返回结果"""
    if not silent:
        print_color(f"\n{description}...", Colors.CYAN)
        print_color(f"命令: {command}", Colors.BLUE)
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if not silent:
            print_color("成功完成", Colors.GREEN)
        return result.stdout
    except subprocess.CalledProcessError as e:
        if not silent:
            print_color(f"执行失败: {e.stderr}", Colors.RED, bold=True)
        return None

def system_update():
    """系统更新与升级"""
    print_color("\n" + "="*50, Colors.PURPLE, bold=True)
    print_color("系统更新与升级", Colors.PURPLE, bold=True)
    print_color("="*50, Colors.PURPLE, bold=True)
    
    # 更新软件包列表
    run_command("apt update", "正在更新软件包列表")
    
    # 升级所有软件包
    run_command("apt upgrade -y", "正在升级所有软件包")
    
    # 升级系统版本（可选）
    print_color("\n是否要升级系统版本？(y/n)", Colors.YELLOW)
    choice = input().strip().lower()
    if choice == 'y':
        run_command("apt dist-upgrade -y", "正在升级系统版本")
    
    # 清理不再需要的包
    run_command("apt autoremove -y", "正在清理不再需要的包")
    
    print_color("\n系统更新与升级完成！", Colors.GREEN, bold=True)

def system_cleanup():
    """系统清理"""
    print_color("\n" + "="*50, Colors.PURPLE, bold=True)
    print_color("系统清理", Colors.PURPLE, bold=True)
    print_color("="*50, Colors.PURPLE, bold=True)
    
    # 清理apt缓存
    run_command("apt clean", "正在清理APT缓存")
    run_command("apt autoclean", "正在清理旧的APT缓存")
    
    # 清理缩略图缓存
    user = os.getenv('SUDO_USER', os.getenv('USER'))
    if user:
        thumbnails_path = f"/home/{user}/.cache/thumbnails"
        if os.path.exists(thumbnails_path):
            run_command(f"rm -rf {thumbnails_path}/*", "正在清理缩略图缓存")
    
    # 清理旧日志
    run_command("find /var/log -type f -name '*.log' -delete", "正在清理旧日志文件")
    
    # 清理回收站
    if user:
        trash_path = f"/home/{user}/.local/share/Trash"
        if os.path.exists(trash_path):
            print_color("正在清理回收站...", Colors.CYAN)
            # 询问用户确认
            print_color("是否确定要清空回收站？(y/n)", Colors.YELLOW)
            choice = input().strip().lower()
            if choice == 'y':
                run_command(f"rm -rf {trash_path}/files/*", "正在清空回收站文件", silent=True)
                run_command(f"rm -rf {trash_path}/info/*", "正在清空回收站信息", silent=True)
                print_color("回收站已清空", Colors.GREEN)
            else:
                print_color("跳过回收站清理", Colors.YELLOW)
    
    # 清理旧内核（保留当前和前一个版本）
    print_color("\n正在清理旧内核...", Colors.CYAN)
    current_kernel = os.uname().release
    print_color(f"当前内核版本: {current_kernel}", Colors.BLUE)
    
    # 获取已安装的内核列表
    kernel_packages = subprocess.run(
        "dpkg --list | grep linux-image | awk '{print $2}'",
        shell=True,
        stdout=subprocess.PIPE,
        text=True
    ).stdout.splitlines()
    
    # 过滤掉当前内核和头文件
    kernels_to_remove = []
    for pkg in kernel_packages:
        if current_kernel not in pkg and "linux-image-" in pkg:
            kernels_to_remove.append(pkg)
    
    if kernels_to_remove:
        print_color(f"找到 {len(kernels_to_remove)} 个旧内核包需要清理:", Colors.YELLOW)
        for kernel in kernels_to_remove:
            print(f"  - {kernel}")
        
        print_color("\n是否要删除这些旧内核包？(y/n)", Colors.YELLOW)
        choice = input().strip().lower()
        if choice == 'y':
            run_command(f"apt purge -y {' '.join(kernels_to_remove)}", "正在删除旧内核包")
        else:
            print_color("跳过旧内核清理", Colors.YELLOW)
    else:
        print_color("没有找到需要清理的旧内核包", Colors.GREEN)
    
    print_color("\n系统清理完成！", Colors.GREEN, bold=True)

def hardware_info():
    """硬件信息查看"""
    print_color("\n" + "="*50, Colors.PURPLE, bold=True)
    print_color("硬件信息", Colors.PURPLE, bold=True)
    print_color("="*50, Colors.PURPLE, bold=True)
    
    # 系统信息
    print_color("\n1. 系统信息", Colors.CYAN, bold=True)
    print(f"   操作系统: {platform.system()} {platform.release()}")
    print(f"   内核版本: {platform.uname().release}")
    print(f"   架构: {platform.machine()}")
    print(f"   主机名: {platform.node()}")
    print(f"   启动时间: {datetime.fromtimestamp(psutil.boot_time()).strftime('%Y-%m-%d %H:%M:%S')}")
    
    # CPU信息
    print_color("\n2. CPU信息", Colors.CYAN, bold=True)
    cpu_count = psutil.cpu_count(logical=True)
    cpu_physical = psutil.cpu_count(logical=False)
    cpu_freq = psutil.cpu_freq()
    print(f"   型号: {platform.processor()}")
    print(f"   物理核心: {cpu_physical}")
    print(f"   逻辑核心: {cpu_count}")
    print(f"   当前频率: {cpu_freq.current:.2f} MHz")
    print(f"   最大频率: {cpu_freq.max:.2f} MHz")
    print(f"   CPU使用率: {psutil.cpu_percent(interval=1)}%")
    
    # 内存信息
    print_color("\n3. 内存信息", Colors.CYAN, bold=True)
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    print(f"   总内存: {mem.total / (1024**3):.2f} GB")
    print(f"   已使用: {mem.used / (1024**3):.2f} GB ({mem.percent}%)")
    print(f"   可用: {mem.available / (1024**3):.2f} GB")
    print(f"   总交换空间: {swap.total / (1024**3):.2f} GB")
    print(f"   已使用交换: {swap.used / (1024**3):.2f} GB ({swap.percent}%)")
    
    # 磁盘信息
    print_color("\n4. 磁盘信息", Colors.CYAN, bold=True)
    partitions = psutil.disk_partitions()
    for partition in partitions:
        if partition.fstype and 'loop' not in partition.device:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                print(f"   {partition.device} ({partition.fstype})")
                print(f"   挂载点: {partition.mountpoint}")
                print(f"   总容量: {usage.total / (1024**3):.2f} GB")
                print(f"   已使用: {usage.used / (1024**3):.2f} GB ({usage.percent}%)")
                print(f"   可用: {usage.free / (1024**3):.2f} GB")
                print()
            except PermissionError:
                print(f"   {partition.device}: 无权限访问")
                print()
    
    # 网络信息
    print_color("\n5. 网络信息", Colors.CYAN, bold=True)
    net_io = psutil.net_io_counters()
    print(f"   总发送字节: {net_io.bytes_sent / (1024**2):.2f} MB")
    print(f"   总接收字节: {net_io.bytes_recv / (1024**2):.2f} MB")
    print(f"   总发送数据包: {net_io.packets_sent}")
    print(f"   总接收数据包: {net_io.packets_recv}")
    
    # 网络接口
    print_color("\n   网络接口:", Colors.BLUE)
    interfaces = psutil.net_if_addrs()
    for interface, addrs in interfaces.items():
        if 'lo' not in interface:  # 跳过回环接口
            print(f"   - {interface}")
            for addr in addrs:
                if addr.family == socket.AF_INET:
                    print(f"     IP地址: {addr.address}")
                    print(f"     子网掩码: {addr.netmask}")
                elif addr.family == socket.AF_PACKET:
                    print(f"     MAC地址: {addr.address}")
    
    print_color("\n硬件信息显示完成！", Colors.GREEN, bold=True)

def system_health_score():
    """系统健康评分"""
    print_color("\n" + "="*50, Colors.PURPLE, bold=True)
    print_color("系统健康评分", Colors.PURPLE, bold=True)
    print_color("="*50, Colors.PURPLE, bold=True)
    
    score = 100
    issues = []
    
    print_color("正在评估系统健康状况...", Colors.CYAN)
    
    # 1. 检查磁盘空间
    print_color("\n1. 磁盘空间检查", Colors.BLUE)
    partitions = psutil.disk_partitions()
    for partition in partitions:
        if partition.fstype and 'loop' not in partition.device:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                print(f"   {partition.mountpoint}: {usage.percent}% 已使用")
                
                if usage.percent > 90:
                    score -= 20
                    issues.append(f"磁盘分区 {partition.mountpoint} 使用率过高 ({usage.percent}%)")
                    print_color(f"   ⚠️  警告: {partition.mountpoint} 使用率超过90%", Colors.YELLOW)
                elif usage.percent > 80:
                    score -= 10
                    issues.append(f"磁盘分区 {partition.mountpoint} 使用率较高 ({usage.percent}%)")
                    print_color(f"   ⚠️  注意: {partition.mountpoint} 使用率超过80%", Colors.YELLOW)
            except PermissionError:
                pass
    
    # 2. 检查内存使用
    print_color("\n2. 内存使用检查", Colors.BLUE)
    mem = psutil.virtual_memory()
    print(f"   内存使用率: {mem.percent}%")
    
    if mem.percent > 90:
        score -= 15
        issues.append(f"内存使用率过高 ({mem.percent}%)")
        print_color("   ⚠️  警告: 内存使用率超过90%", Colors.YELLOW)
    elif mem.percent > 80:
        score -= 5
        issues.append(f"内存使用率较高 ({mem.percent}%)")
        print_color("   ⚠️  注意: 内存使用率超过80%", Colors.YELLOW)
    
    # 3. 检查CPU温度（如果可用）
    print_color("\n3. CPU温度检查", Colors.BLUE)
    try:
        temps = psutil.sensors_temperatures()
        if temps:
            for name, entries in temps.items():
                if 'core' in name.lower():
                    for entry in entries:
                        print(f"   {name}: {entry.current}°C (高: {entry.high}°C, 临界: {entry.critical}°C)")
                        if entry.current > entry.high:
                            score -= 10
                            issues.append(f"CPU温度过高 ({entry.current}°C)")
                            print_color(f"   ⚠️  警告: {name} 温度超过安全阈值", Colors.YELLOW)
                        elif entry.current > entry.high * 0.8:
                            score -= 5
                            issues.append(f"CPU温度较高 ({entry.current}°C)")
                            print_color(f"   ⚠️  注意: {name} 温度接近安全阈值", Colors.YELLOW)
    except (AttributeError, FileNotFoundError):
        print("   无法获取CPU温度信息")
    
    # 4. 检查系统更新
    print_color("\n4. 系统更新检查", Colors.BLUE)
    update_result = subprocess.run(
        "apt list --upgradable 2>/dev/null | wc -l",
        shell=True,
        stdout=subprocess.PIPE,
        text=True
    )
    updates_available = int(update_result.stdout.strip()) - 1  # 减去标题行
    
    if updates_available > 0:
        print(f"   有 {updates_available} 个更新可用")
        if updates_available > 20:
            score -= 15
            issues.append(f"有 {updates_available} 个系统更新待安装")
            print_color("   ⚠️  警告: 系统有大量更新待安装", Colors.YELLOW)
        elif updates_available > 5:
            score -= 5
            issues.append(f"有 {updates_available} 个系统更新待安装")
            print_color("   ⚠️  注意: 系统有更新待安装", Colors.YELLOW)
    else:
        print("   系统已更新到最新版本")
    
    # 5. 检查启动时间
    print_color("\n5. 系统启动时间检查", Colors.BLUE)
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot_time
    print(f"   系统已运行: {uptime.days} 天 {uptime.seconds//3600} 小时 {(uptime.seconds//60)%60} 分钟")
    
    # 如果系统运行时间过长，建议重启
    if uptime.days > 30:
        score -= 5
        issues.append("系统运行时间过长，建议重启")
        print_color("   ⚠️  注意: 系统已连续运行超过30天，建议重启", Colors.YELLOW)
    
    # 6. 检查网络连接
    print_color("\n6. 网络连接检查", Colors.BLUE)
    try:
        # 检查是否能访问Google DNS
        subprocess.run(
            "ping -c 1 8.8.8.8 > /dev/null 2>&1",
            shell=True,
            check=True
        )
        print("   网络连接正常")
    except subprocess.CalledProcessError:
        score -= 10
        issues.append("网络连接异常")
        print_color("   ⚠️  警告: 网络连接异常", Colors.YELLOW)
    
    # 确保分数不低于0
    score = max(score, 0)
    
    # 显示最终评分
    print_color("\n" + "="*50, Colors.PURPLE, bold=True)
    
    if score >= 90:
        score_color = Colors.GREEN
        status = "优秀"
    elif score >= 70:
        score_color = Colors.GREEN
        status = "良好"
    elif score >= 50:
        score_color = Colors.YELLOW
        status = "一般"
    else:
        score_color = Colors.RED
        status = "较差"
    
    print_color(f"系统健康评分: {score}/100", score_color, bold=True)
    print_color(f"系统状态: {status}", score_color, bold=True)
    
    # 显示问题列表
    if issues:
        print_color("\n发现的问题:", Colors.RED, bold=True)
        for i, issue in enumerate(issues, 1):
            print_color(f"   {i}. {issue}", Colors.RED)
    else:
        print_color("\n未发现明显问题，系统状态良好！", Colors.GREEN, bold=True)
    
    # 提供优化建议
    print_color("\n" + "="*50, Colors.PURPLE, bold=True)
    print_color("优化建议", Colors.PURPLE, bold=True)
    print_color("="*50, Colors.PURPLE, bold=True)
    
    if score < 90:
        if any("磁盘" in issue for issue in issues):
            print_color("1. 磁盘空间优化:", Colors.CYAN)
            print("   - 运行系统清理功能")
            print("   - 删除不需要的大文件")
            print("   - 考虑扩展磁盘空间")
            print()
        
        if any("内存" in issue for issue in issues):
            print_color("2. 内存优化:", Colors.CYAN)
            print("   - 关闭不需要的应用程序")
            print("   - 检查是否有内存泄漏的进程")
            print("   - 考虑增加物理内存")
            print()
        
        if any("CPU温度" in issue for issue in issues):
            print_color("3. CPU温度优化:", Colors.CYAN)
            print("   - 确保散热系统正常工作")
            print("   - 清理CPU风扇和散热片上的灰尘")
            print("   - 考虑使用散热垫（笔记本电脑）")
            print()
        
        if any("更新" in issue for issue in issues):
            print_color("4. 系统更新:", Colors.CYAN)
            print("   - 运行系统更新功能")
            print("   - 定期检查并安装系统更新")
            print()
        
        if any("启动时间" in issue for issue in issues):
            print_color("5. 系统重启:", Colors.CYAN)
            print("   - 重启系统以应用更新和清理内存")
            print()
        
        if any("网络" in issue for issue in issues):
            print_color("6. 网络连接:", Colors.CYAN)
            print("   - 检查网络电缆连接")
            print("   - 重启路由器和调制解调器")
            print("   - 检查网络配置")
            print()
    else:
        print_color("保持良好的系统维护习惯:", Colors.CYAN)
        print("   - 定期运行系统更新")
        print("   - 定期进行系统清理")
        print("   - 监控系统资源使用情况")
        print("   - 及时处理系统提示的问题")
    
    print_color("\n系统健康评估完成！", Colors.GREEN, bold=True)

def main():
    """主函数"""
    # 检查root权限
    check_root()
    
    # 显示欢迎信息
    print_color("="*60, Colors.PURPLE, bold=True)
    print_color("欢迎使用Ubuntu日常使用脚本", Colors.PURPLE, bold=True)
    print_color("="*60, Colors.PURPLE, bold=True)
    print_color(f"当前用户: {os.getenv('SUDO_USER', os.getenv('USER'))}", Colors.BLUE)
    print_color(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", Colors.BLUE)
    print_color("="*60, Colors.PURPLE, bold=True)
    
    # 主菜单
    while True:
        print_color("\n主菜单:", Colors.CYAN, bold=True)
        print("1. 系统更新与升级")
        print("2. 系统清理")
        print("3. 硬件信息查看")
        print("4. 系统健康评分")
        print("5. 一键优化（更新+清理）")
        print("6. 退出")
        
        choice = input("\n请选择功能 (1-6): ").strip()
        
        if choice == '1':
            system_update()
        elif choice == '2':
            system_cleanup()
        elif choice == '3':
            hardware_info()
        elif choice == '4':
            system_health_score()
        elif choice == '5':
            system_update()
            system_cleanup()
            print_color("\n一键优化完成！", Colors.GREEN, bold=True)
        elif choice == '6':
            print_color("\n感谢使用Ubuntu日常使用脚本！", Colors.PURPLE, bold=True)
            print_color("祝您使用愉快！", Colors.PURPLE, bold=True)
            break
        else:
            print_color("无效的选择，请重新输入 (1-6)", Colors.RED)
        
        # 询问是否继续
        if choice != '6':
            input("\n按回车键继续...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_color("\n\n程序被用户中断", Colors.YELLOW)
        print_color("感谢使用Ubuntu日常使用脚本！", Colors.PURPLE, bold=True)
    except Exception as e:
        print_color(f"\n程序执行出错: {str(e)}", Colors.RED, bold=True)
        print_color("请检查错误信息并尝试再次运行", Colors.YELLOW)
        sys.exit(1)

