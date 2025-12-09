#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动登录系统 V1 - 快速开始示例
"""

from auto_login import AutoLogin
import pandas as pd
import os

def create_sample_files():
    """创建示例Excel文件"""
    
    # 创建网址列表示例
    urls_data = {
        '网址': [
            'https://www.example.com',
            'https://httpbin.org/forms/post',
            'https://demo.testfire.net/login.jsp'
        ],
        '备注': [
            '示例网站1',
            'HTTP测试网站',
            '演示银行网站'
        ]
    }
    
    urls_df = pd.DataFrame(urls_data)
    urls_df.to_excel('网址列表.xlsx', index=False)
    print("✅ 已创建网址列表.xlsx")
    
    # 创建账号配置示例  
    accounts_data = {
        '用户名': [
            'demo_user1',
            'test_user',
            'admin'
        ],
        '密码': [
            'demo_pass1',
            'test_pass',
            'admin123'
        ],
        '登录状态': ['', '', ''],
        '登录时间': ['', '', '']
    }
    
    accounts_df = pd.DataFrame(accounts_data)
    accounts_df.to_excel('账号配置.xlsx', index=False)
    print("✅ 已创建账号配置.xlsx")

def main():
    """主函数"""
    print("🔰 自动登录系统 V1 - 快速开始")
    print("=" * 40)
    
    # 检查必要文件
    required_files = ['网址列表.xlsx', '账号配置.xlsx']
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"⚠️  缺少文件: {', '.join(missing_files)}")
        response = input("是否创建示例文件? (y/N): ")
        if response.lower() in ['y', 'yes']:
            create_sample_files()
            print("\n📝 请修改Excel文件中的账号密码为真实信息后再运行")
            return
        else:
            print("❌ 无法继续执行，请准备必要的Excel文件")
            return
    
    print("📁 发现配置文件，开始执行登录...")
    
    try:
        # 创建自动登录实例
        auto_login = AutoLogin()
        
        # 运行登录程序
        auto_login.run(".")
        
        print("\n✅ 程序执行完成！")
        print("📊 请查看账号配置.xlsx文件中的登录结果")
        
    except Exception as e:
        print(f"❌ 程序执行失败: {e}")
        print("\n🔧 故障排除建议:")
        print("1. 检查Chrome浏览器是否已安装")
        print("2. 检查ChromeDriver是否在PATH中")
        print("3. 检查Excel文件格式是否正确")
        print("4. 检查网络连接是否正常")

if __name__ == "__main__":
    main()