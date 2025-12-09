import os
import glob
import pandas as pd

# 调试Excel文件检测
print("=== Excel文件检测调试 ===")
folder_path = "."
print(f"当前目录: {os.getcwd()}")
print(f"搜索路径: {folder_path}")

# 检查xlsx文件
xlsx_files = glob.glob(os.path.join(folder_path, "*.xlsx"))
print(f"找到的xlsx文件: {xlsx_files}")

# 检查xls文件  
xls_files = glob.glob(os.path.join(folder_path, "*.xls"))
print(f"找到的xls文件: {xls_files}")

excel_files = xlsx_files + xls_files
print(f"所有Excel文件: {excel_files}")

if excel_files:
    print("\n=== 文件内容检查 ===")
    for file_path in excel_files:
        print(f"\n检查文件: {file_path}")
        try:
            df = pd.read_excel(file_path)
            print(f"  文件形状: {df.shape}")
            print(f"  列名: {list(df.columns)}")
            print(f"  前5行数据:")
            print(df.head())
            
            # 检查是否包含网址列
            has_url = any('网址' in str(col) or 'url' in str(col).lower() or 'URL' in str(col) for col in df.columns)
            print(f"  包含网址列: {has_url}")
            
        except Exception as e:
            print(f"  读取失败: {e}")
else:
    print("没有找到Excel文件！")