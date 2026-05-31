#!/usr/bin/env python3
"""构建脚本 - 打包文件查重工具为可执行文件

使用方法:
    python build.py          # 标准构建（文件夹模式）
    python build.py --onefile # 单文件模式
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def check_dependencies():
    """检查必要的依赖是否安装"""
    print("=" * 60)
    print("检查依赖...")
    
    required = ['pyinstaller', 'flask', 'openpyxl']
    missing = []
    
    for package in required:
        try:
            __import__(package.replace('-', '_'))
            print(f"  [OK] {package}")
        except ImportError:
            print(f"  [MISSING] {package}")
            missing.append(package)
    
    if missing:
        print("\n缺少依赖，请先安装：")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    print("\n所有依赖检查通过！")
    return True


def clean_build():
    """清理之前的构建文件"""
    print("\n" + "=" * 60)
    print("清理构建目录...")
    
    dirs_to_clean = ['build', 'dist']
    
    for dir_name in dirs_to_clean:
        if Path(dir_name).exists():
            shutil.rmtree(dir_name)
            print(f"  [OK] 已删除 {dir_name}/")
    
    # 删除spec文件生成的文件
    for pattern in ['*.spec.bak', 'FileCompareTool.spec']:
        for f in Path('.').glob(pattern):
            if f.exists():
                f.unlink()
                print(f"  [OK] 已删除 {f}")


def build(onefile=False):
    """执行构建"""
    print("\n" + "=" * 60)
    if onefile:
        print("开始构建单文件模式...")
        cmd = [
            'pyinstaller',
            '--name=FileCompareTool',
            '--onefile',
            '--console=False',
            '--add-data=templates;templates',
            '--hidden-import=flask',
            '--hidden-import=openpyxl',
            '--hidden-import=jinja2',
            '--hidden-import=werkzeug',
            '--hidden-import=comparator',
            'app.py'
        ]
    else:
        print("开始构建文件夹模式...")
        cmd = [
            'pyinstaller',
            '--name=FileCompareTool',
            '--onefile=False',
            '--console=False',
            '--add-data=templates;templates',
            '--hidden-import=flask',
            '--hidden-import=openpyxl',
            '--hidden-import=jinja2',
            '--hidden-import=werkzeug',
            '--hidden-import=comparator',
            'app.py'
        ]
    
    print(f"执行命令: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("\n[OK] 构建成功！")
        return True
    else:
        print("\n[ERROR] 构建失败！")
        print("\n错误输出：")
        print(result.stderr)
        return False


def show_result():
    """显示构建结果"""
    print("\n" + "=" * 60)
    print("构建完成！")
    print("=" * 60)
    
    dist_dir = Path('dist/FileCompareTool')
    
    if dist_dir.exists():
        print("\n输出目录: dist/FileCompareTool/")
        print("\n目录内容:")
        for item in sorted(dist_dir.rglob('*')):
            if item.is_file():
                size = item.stat().st_size
                if size > 1024 * 1024:
                    size_str = f"{size / (1024*1024):.1f} MB"
                elif size > 1024:
                    size_str = f"{size / 1024:.1f} KB"
                else:
                    size_str = f"{size} B"
                print(f"  {item.relative_to(dist_dir)} ({size_str})")
        
        # 查找exe文件
        exe_files = list(dist_dir.glob('*.exe'))
        if exe_files:
            print("\n可执行文件:")
            for exe in exe_files:
                print(f"  {exe.absolute()}")
    else:
        # 单文件模式
        exe_files = list(Path('dist').glob('*.exe'))
        if exe_files:
            print("\n输出目录: dist/")
            print("\n可执行文件:")
            for exe in exe_files:
                size = exe.stat().st_size
                if size > 1024 * 1024:
                    size_str = f"{size / (1024*1024):.1f} MB"
                else:
                    size_str = f"{size / 1024:.1f} KB"
                print(f"  {exe.absolute()} ({size_str})")
    
    print("\n" + "=" * 60)
    print("提示：")
    print("  1. 将 dist/FileCompareTool/ 整个文件夹复制到目标机器")
    print("  2. 确保目标机器已安装 Microsoft Visual C++ Redistributable")
    print("  3. 首次运行可能需要管理员权限")
    print("=" * 60)


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("  文件查重工具 - 构建脚本")
    print("  版本: 1.0.0")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 检查文件
    if not Path('app.py').exists():
        print("\n[ERROR] 找不到 app.py 文件！")
        sys.exit(1)
    
    if not Path('templates/index.html').exists():
        print("\n[ERROR] 找不到 templates/index.html 文件！")
        sys.exit(1)
    
    # 解析参数
    onefile = '--onefile' in sys.argv or '-o' in sys.argv
    
    # 清理
    clean_build()
    
    # 构建
    if not build(onefile):
        sys.exit(1)
    
    # 显示结果
    show_result()


if __name__ == '__main__':
    main()
