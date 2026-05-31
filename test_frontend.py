#!/usr/bin/env python3
"""测试前端热力图交互功能"""

import subprocess
import time
import os

def test_frontend():
    """测试前端功能"""
    print("="*80)
    print("前端热力图交互功能测试")
    print("="*80)
    
    # 检查HTML文件是否包含修改
    html_path = "templates/index.html"
    
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查颜色方案修改
    print("\n[检查 1] 颜色方案修改")
    checks = [
        ('高相似度红色系', 'rgb(${180 + Math.round(t * 79)}, ${30 + Math.round(t * 38)}, ${30 + Math.round(t * 38)})'),
        ('中相似度橙色系', 'rgb(${255}, ${150 + Math.round(t * 60)}, ${20 + Math.round(t * 40)})'),
        ('低相似度绿色系', 'rgb(${40 + Math.round(t * 80)}, ${160 + Math.round(t * 95)}, ${50 + Math.round(t * 50)})'),
        ('simColor函数', 'function simColor(sim)'),
    ]
    
    for name, check_str in checks:
        if check_str in content:
            print(f"   ✓ {name}")
        else:
            print(f"   ✗ {name}")
    
    # 检查点击交互功能
    print("\n[检查 2] 点击交互功能")
    interact_checks = [
        ('highlightCells函数', 'function highlightCells(rowIdx, colIdx)'),
        ('clearHighlights函数', 'function clearHighlights()'),
        ('热力图点击事件', 'onclick="highlightCells(${i}, ${j})"'),
        ('颜色图例', '<div class="color-legend">'),
        ('selected样式', '.heatmap-cell.selected'),
        ('para-highlight样式', '.para-highlight'),
    ]
    
    for name, check_str in interact_checks:
        if check_str in content:
            print(f"   ✓ {name}")
        else:
            print(f"   ✗ {name}")
    
    # 检查服务器状态
    print("\n[检查 3] 服务器状态")
    try:
        # 检查端口是否被占用
        result = subprocess.run(
            ['netstat', '-ano', '|', 'findstr', ':5000'],
            capture_output=True,
            text=True,
            shell=True
        )
        if result.returncode == 0 and 'LISTENING' in result.stdout:
            print("   ✓ 服务器正在运行")
        else:
            print("   ✗ 服务器未运行")
    except:
        print("   ✗ 无法检查服务器状态")
    
    print("\n" + "="*80)
    print("测试完成！")
    print("\n提示：")
    print("1. 如果所有检查都通过但页面没有变化，请尝试清除浏览器缓存")
    print("2. 在Chrome中可以按 Ctrl+Shift+R 强制刷新")
    print("3. 确保服务器已重启")
    print("="*80)

if __name__ == "__main__":
    test_frontend()
