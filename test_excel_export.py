#!/usr/bin/env python3
"""测试 Excel 导出功能"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from comparator import compare_files, export_to_excel
import tempfile

def test_excel_export():
    """测试 Excel 导出功能"""
    # 使用之前创建的测试文件
    file1 = "test_file1.txt"
    file2 = "test_file2.txt"
    
    if not os.path.exists(file1) or not os.path.exists(file2):
        print("错误：测试文件不存在")
        return False
    
    try:
        print("正在比较文件...")
        result = compare_files(file1, file2)
        print(f"比较完成，整体相似度: {result['overall_similarity']*100:.2f}%")
        
        print("正在导出 Excel...")
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            excel_path = tmp.name
        
        export_to_excel(result, excel_path)
        
        if os.path.exists(excel_path):
            print(f"Excel 文件创建成功: {excel_path}")
            print("测试通过！")
            
            # 验证文件内容
            from openpyxl import load_workbook
            wb = load_workbook(excel_path)
            
            # 检查 Sheet 是否存在
            sheet_names = wb.sheetnames
            print(f"Sheet 列表: {sheet_names}")
            
            # 检查第一个 Sheet
            if "查重概览" in sheet_names:
                ws1 = wb["查重概览"]
                print(f"查重概览 Sheet 行数: {ws1.max_row}")
                print(f"查重概览 Sheet 列数: {ws1.max_column}")
            
            # 检查第二个 Sheet
            if "详细对比" in sheet_names:
                ws2 = wb["详细对比"]
                print(f"详细对比 Sheet 行数: {ws2.max_row}")
                print(f"详细对比 Sheet 列数: {ws2.max_column}")
            
            # 清理临时文件
            os.remove(excel_path)
            return True
        else:
            print("错误：Excel 文件未创建")
            return False
            
    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_excel_export()
    sys.exit(0 if success else 1)
