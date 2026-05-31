#!/usr/bin/env python3
"""测试配置文件功能"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from comparator import load_config, parse_similarity_levels, compare_files, export_to_excel
import tempfile

def test_config_file():
    """测试配置文件加载和解析"""
    print("="*60)
    print("测试配置文件功能")
    print("="*60)
    
    # 1. 测试配置文件加载
    print("\n1. 测试配置文件加载...")
    config = load_config()
    print("   [OK] 配置文件加载成功")
    
    # 2. 测试相似度级别解析
    print("\n2. 测试相似度级别解析...")
    levels = parse_similarity_levels(config)
    print(f"   [OK] 解析出 {len(levels)} 个相似度级别:")
    for name, min_sim, max_sim, color in levels:
        print(f"      - {name}: {min_sim:.2f} ~ {max_sim:.2f}, 颜色: {color}")
    
    # 3. 测试 Excel 导出使用配置
    print("\n3. 测试 Excel 导出使用配置...")
    file1 = "test_file1.txt"
    file2 = "test_file2.txt"
    
    if os.path.exists(file1) and os.path.exists(file2):
        print("   正在比较文件...")
        result = compare_files(file1, file2)
        print(f"   [OK] 比较完成，整体相似度: {result['overall_similarity']*100:.2f}%")
        
        print("   正在导出 Excel（使用配置文件）...")
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            excel_path = tmp.name
        
        export_to_excel(result, excel_path)
        
        if os.path.exists(excel_path):
            print(f"   [OK] Excel 文件创建成功: {excel_path}")
            print("   [OK] 测试通过！")
            os.remove(excel_path)
            return True
        else:
            print("   [FAIL] Excel 文件未创建")
            return False
    else:
        print("   [WARN] 测试文件不存在，跳过完整测试")
        return True

if __name__ == "__main__":
    success = test_config_file()
    sys.exit(0 if success else 1)
