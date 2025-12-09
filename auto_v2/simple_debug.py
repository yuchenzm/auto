#!/usr/bin/env python3
import os
import glob

print("=== 基础文件检测 ===")
print(f"当前目录: {os.getcwd()}")

# 列出所有文件
all_files = os.listdir(".")
print(f"目录中所有文件: {all_files}")

# 检查xlsx文件
xlsx_pattern = "*.xlsx"
xlsx_files = glob.glob(xlsx_pattern)
print(f"glob找到的xlsx文件: {xlsx_files}")

# 直接检查特定文件是否存在
target_files = ["网址列表.xlsx", "账号配置.xlsx"]
for file in target_files:
    exists = os.path.exists(file)
    print(f"文件 {file} 存在: {exists}")
    if exists:
        size = os.path.getsize(file)
        print(f"  文件大小: {size} bytes")