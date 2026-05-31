#!/usr/bin/env python3
"""展示生成的Excel文件内容"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from comparator import compare_files, export_to_excel
from openpyxl import load_workbook
import tempfile

def display_excel_content(excel_path):
    """读取并显示Excel文件内容"""
    print("\n" + "="*80)
    print("Excel 文件内容预览")
    print("="*80)
    
    wb = load_workbook(excel_path)
    
    # 遍历所有 Sheet
    for sheet_name in wb.sheetnames:
        print(f"\n\n{'='*80}")
        print(f"Sheet: {sheet_name}")
        print("="*80)
        
        ws = wb[sheet_name]
        
        # 遍历所有行
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            # 过滤掉None值
            row_values = [str(cell) if cell is not None else "" for cell in row]
            
            # 跳过全为空的行
            if all(v == "" for v in row_values):
                continue
            
            # 限制每行显示的字符数
            display_values = []
            for v in row_values:
                if len(v) > 50:
                    display_values.append(v[:47] + "...")
                else:
                    display_values.append(v)
            
            # 格式化输出
            print(f"[{row_idx:2d}] " + " | ".join(display_values))
    
    print("\n" + "="*80)

def demo_full():
    """完整的演示流程"""
    print("\n" + "="*80)
    print("文件查重工具 - 功能演示")
    print("="*80)
    
    # 1. 显示配置文件
    print("\n[步骤 1] 加载配置文件 toolConfig.ini")
    from comparator import load_config, parse_similarity_levels
    
    config = load_config()
    print("   [OK] 配置文件加载成功")
    print("\n   相似度级别配置:")
    levels = parse_similarity_levels(config)
    for name, min_sim, max_sim, color in levels:
        print(f"      - {name}: {min_sim:.0%} ~ {max_sim:.0%}")
    
    # 2. 文件比较
    print("\n[步骤 2] 文件比较")
    file1 = "test_file1.txt"
    file2 = "test_file2.txt"
    
    if os.path.exists(file1) and os.path.exists(file2):
        print(f"   比较文件:")
        print(f"   - 文件1: {file1}")
        print(f"   - 文件2: {file2}")
        
        result = compare_files(file1, file2)
        
        print(f"\n   [OK] 比较完成")
        print(f"   - 整体相似度: {result['overall_similarity']*100:.2f}%")
        print(f"   - 文件1段落数: {result['num_paras1']}")
        print(f"   - 文件2段落数: {result['num_paras2']}")
        
        # 3. 导出Excel
        print("\n[步骤 3] 导出 Excel 报告")
        print("   使用配置文件中的相似度级别和颜色...")
        
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            excel_path = tmp.name
        
        export_to_excel(result, excel_path)
        
        if os.path.exists(excel_path):
            print(f"   [OK] Excel 文件已生成: {os.path.basename(excel_path)}")
            print(f"   完整路径: {excel_path}")
            
            # 4. 显示Excel内容
            display_excel_content(excel_path)
            
            # 清理
            os.remove(excel_path)
            print(f"\n[提示] 临时Excel文件已清理")
        
        # 5. 显示相似度分布
        print("\n[步骤 4] 相似度级别统计")
        paired_paras = result.get("paired_paras", [])
        
        for name, min_sim, max_sim, _ in levels:
            count = sum(1 for p in paired_paras if min_sim <= p["similarity"] < max_sim)
            percentage = (count / len(paired_paras) * 100) if paired_paras else 0
            print(f"   - {name}: {count} 对 ({percentage:.1f}%)")
        
        print("\n" + "="*80)
        print("演示完成！")
        print("="*80)
        
    else:
        print("   [错误] 测试文件不存在")

if __name__ == "__main__":
    demo_full()
