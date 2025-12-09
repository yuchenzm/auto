#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版自动登录系统 - 使用示例

这个脚本展示了如何使用各种高级功能来实现自动登录
针对淘宝等反爬虫网站进行了特别优化
"""

import sys
import os
from datetime import datetime
from auto_login import AutoLogin
from proxy_manager import ProxyManager, UserBehaviorSimulator


def basic_login_example():
    """基础登录示例"""
    print("🎯 基础登录示例")
    print("="*50)
    
    try:
        # 创建自动登录实例
        auto_login = AutoLogin()
        
        # 运行自动登录
        auto_login.run(".")
        
        print("✅ 基础登录完成")
        
    except Exception as e:
        print(f"❌ 基础登录失败: {e}")


def advanced_login_with_proxy():
    """使用代理的高级登录示例"""
    print("\n🌐 代理登录示例")
    print("="*50)
    
    try:
        # 初始化代理管理器
        proxy_manager = ProxyManager()
        
        if proxy_manager.enabled:
            # 测试所有代理
            working_proxies = proxy_manager.test_all_proxies()
            
            if working_proxies:
                print(f"✅ 发现 {len(working_proxies)} 个可用代理")
                
                # 创建带代理的登录实例
                auto_login = AutoLogin()
                auto_login.proxy_list = working_proxies
                
                # 运行登录
                auto_login.run(".")
            else:
                print("❌ 没有可用的代理，使用直连")
                basic_login_example()
        else:
            print("ℹ️ 代理未启用，使用直连")
            basic_login_example()
            
    except Exception as e:
        print(f"❌ 代理登录失败: {e}")


def single_account_login(username, password, url):
    """单账号登录示例"""
    print(f"\n👤 单账号登录示例: {username}")
    print("="*50)
    
    try:
        # 创建登录实例
        auto_login = AutoLogin()
        
        # 打开目标网站
        if auto_login.navigate_to_url(url):
            # 获取站点名称
            site_name = auto_login.get_site_name_from_url(url)
            print(f"🎯 目标站点: {site_name}")
            
            # 尝试Cookie登录
            print("🍪 尝试Cookie登录...")
            if auto_login.try_login_with_cookies(username, url, site_name):
                print("✅ Cookie登录成功！")
                return True
            
            # Cookie登录失败，使用账号密码
            print("🔐 使用账号密码登录...")
            if auto_login.login(username, password, retry_count=3):
                # 检查登录状态
                if auto_login.check_login_success():
                    print("✅ 账号密码登录成功！")
                    
                    # 保存Cookie
                    auto_login.save_cookies(username, site_name)
                    return True
                else:
                    print("❌ 登录验证失败")
            else:
                print("❌ 账号密码登录失败")
        
        return False
        
    except Exception as e:
        print(f"❌ 单账号登录失败: {e}")
        return False
    finally:
        if 'auto_login' in locals() and auto_login.driver:
            auto_login.driver.quit()


def batch_login_with_behavior_simulation():
    """带行为模拟的批量登录示例"""
    print("\n🤖 行为模拟登录示例")
    print("="*50)
    
    try:
        # 创建行为模拟器
        behavior_sim = UserBehaviorSimulator()
        
        # 创建登录实例
        auto_login = AutoLogin()
        
        # 模拟用户行为：阅读页面
        reading_time = behavior_sim.simulate_reading(300)
        print(f"📖 模拟阅读时间: {reading_time:.2f}s")
        
        # 运行带行为模拟的登录
        auto_login.run(".")
        
        print("✅ 行为模拟登录完成")
        
    except Exception as e:
        print(f"❌ 行为模拟登录失败: {e}")


def custom_captcha_handling():
    """自定义验证码处理示例"""
    print("\n🧩 验证码处理示例")
    print("="*50)
    
    try:
        # 创建登录实例
        auto_login = AutoLogin()
        
        # 这里可以添加自定义验证码处理逻辑
        # 例如：手动验证码识别、第三方打码平台等
        
        print("ℹ️ 验证码处理功能已集成到主程序中")
        print("  - 支持图片验证码OCR识别")
        print("  - 支持滑动验证码自动拖拽")
        print("  - 支持多种验证码类型检测")
        
        # 运行登录
        auto_login.run(".")
        
    except Exception as e:
        print(f"❌ 验证码处理示例失败: {e}")


def monitor_login_status():
    """登录状态监控示例"""
    print("\n📊 登录状态监控示例")
    print("="*50)
    
    try:
        import pandas as pd
        
        # 读取账号配置
        config_file = "账号配置.xlsx"
        if os.path.exists(config_file):
            df = pd.read_excel(config_file)
            
            print("📋 账号登录状态统计:")
            print("-" * 30)
            
            # 统计登录成功数量
            if len(df.columns) > 2:  # 确保有状态列
                success_count = df.iloc[:, 2].str.contains('成功', na=False).sum()
                total_count = len(df)
                
                print(f"总账号数: {total_count}")
                print(f"登录成功: {success_count}")
                print(f"登录失败: {total_count - success_count}")
                print(f"成功率: {success_count/total_count*100:.1f}%")
                
                # 显示最近登录时间
                if len(df.columns) > 3:  # 确保有时间列
                    recent_logins = df.iloc[:, 3].dropna()
                    if not recent_logins.empty:
                        latest_time = recent_logins.max()
                        print(f"最近登录: {latest_time}")
            else:
                print("ℹ️ 暂无登录状态数据")
        else:
            print("❌ 账号配置文件不存在")
            
    except Exception as e:
        print(f"❌ 状态监控失败: {e}")


def cleanup_cookies_and_logs():
    """清理Cookie和日志示例"""
    print("\n🧹 清理功能示例")
    print("="*50)
    
    try:
        import shutil
        from pathlib import Path
        
        # 清理Cookie
        cookie_dir = Path("cookies")
        if cookie_dir.exists():
            old_cookies = list(cookie_dir.glob("*.json"))
            print(f"📁 发现 {len(old_cookies)} 个Cookie文件")
            
            # 可以选择清理旧的Cookie
            # shutil.rmtree(cookie_dir)
            print("ℹ️ Cookie保留（如需清理请取消注释）")
        
        # 清理日志
        log_files = list(Path("..").glob("*.log"))
        if log_files:
            print(f"📄 发现 {len(log_files)} 个日志文件")
            # 可以选择清理日志
            print("ℹ️ 日志保留（如需清理请手动删除）")
        
        print("✅ 清理检查完成")
        
    except Exception as e:
        print(f"❌ 清理功能失败: {e}")


def main():
    """主函数 - 展示所有示例"""
    print("🚀 增强版自动登录系统 - 使用示例")
    print("="*60)
    print(f"⏰ 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    try:
        # 检查必要文件
        required_files = ["config.json", "网址列表.xlsx", "账号配置.xlsx"]
        missing_files = [f for f in required_files if not os.path.exists(f)]
        
        if missing_files:
            print(f"❌ 缺少必要文件: {', '.join(missing_files)}")
            print("请确保以下文件存在：")
            for file in required_files:
                print(f"  - {file}")
            return
        
        # 运行示例
        while True:
            print("\n📋 选择示例:")
            print("1. 基础登录示例")
            print("2. 代理登录示例") 
            print("3. 单账号登录示例")
            print("4. 行为模拟登录示例")
            print("5. 验证码处理示例")
            print("6. 登录状态监控")
            print("7. 清理功能示例")
            print("0. 退出")
            
            choice = input("\n请选择 (0-7): ").strip()
            
            if choice == "0":
                print("👋 再见！")
                break
            elif choice == "1":
                basic_login_example()
            elif choice == "2":
                advanced_login_with_proxy()
            elif choice == "3":
                username = input("请输入用户名: ").strip()
                password = input("请输入密码: ").strip()
                url = input("请输入网址 (留空使用配置文件): ").strip()
                if not url:
                    url = "https://www.taobao.com"
                single_account_login(username, password, url)
            elif choice == "4":
                batch_login_with_behavior_simulation()
            elif choice == "5":
                custom_captcha_handling()
            elif choice == "6":
                monitor_login_status()
            elif choice == "7":
                cleanup_cookies_and_logs()
            else:
                print("❌ 无效选择，请重新输入")
            
            input("\n按回车键继续...")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ 程序被用户中断")
    except Exception as e:
        print(f"\n❌ 程序执行失败: {e}")


if __name__ == "__main__":
    main()