#!/usr/bin/env python3
"""使用浏览器自动化演示文件查重和Excel导出功能"""

import asyncio
from playwright.async_api import async_playwright
import os

async def demo_browser_automation():
    """演示浏览器自动化流程"""
    print("="*80)
    print("浏览器自动化演示 - 文件查重工具")
    print("="*80)
    
    # 确保测试文件存在
    file1 = "test_file1.txt"
    file2 = "test_file2.txt"
    
    if not os.path.exists(file1) or not os.path.exists(file2):
        print("\n[错误] 测试文件不存在，正在创建...")
        # 创建测试文件1
        with open(file1, 'w', encoding='utf-8') as f:
            f.write("""Python 是一种广泛使用的高级编程语言，由 Guido van Rossum 于 1991 年创建。Python 的设计哲学强调代码的可读性和简洁的语法，使得程序员能够用更少的代码表达想法。

Python 支持多种编程范式，包括结构化、过程式、反射式、面向对象和函数式编程。它拥有动态类型系统和垃圾回收功能，能够自动管理内存使用。

Python 的标准库非常庞大，提供了许多常用功能，包括：
- 文件 I/O 操作
- 网络编程
- 数据库访问
- 图形用户界面
- 正则表达式处理
- 数值计算
- 网页抓取

Python 解释器可以在多种操作系统上运行，包括 Windows、macOS、Linux 和 Unix。这使得 Python 成为跨平台开发的理想选择。

Python 社区非常活跃，拥有丰富的第三方包生态系统。通过 pip 包管理器，开发者可以轻松安装和使用数以万计的开源库。

Python 的应用领域非常广泛，包括 Web 开发、数据分析、人工智能、科学计算、自动化测试、网络爬虫、游戏开发等。

近年来，Python 在人工智能和机器学习领域变得特别流行。TensorFlow、PyTorch、Scikit-learn 等框架使得深度学习和机器学习变得更加容易上手。

Python 的语法简单易懂，非常适合初学者学习编程。许多大学和在线教育平台都将 Python 作为入门编程语言。

Python 代码通常比 Java 或 C++ 等语言更简洁，但执行速度可能稍慢。对于大多数应用来说，这种速度差异并不明显。

Python 的另一个优点是强大的交互式解释器，开发者可以在其中快速测试代码片段，实验新功能。

Python 使用缩进来定义代码块，这强迫开发者编写格式良好、易于阅读的代码。这种设计选择使 Python 代码具有很高的一致性。

Python 是一种功能强大、易于学习、应用广泛的编程语言，值得深入学习和使用。
""")
        
        # 创建测试文件2
        with open(file2, 'w', encoding='utf-8') as f:
            f.write("""Python 是一种广泛使用的高级编程语言，由 Guido van Rossum 于 1991 年创建。Python 的设计哲学强调代码的可读性和简洁的语法，使得程序员能够用更少的代码表达想法。

Python 支持多种编程范式，包括结构化、过程式、反射式、面向对象和函数式编程。它拥有动态类型系统和垃圾回收功能，能够自动管理内存使用。

Python 的标准库非常庞大，提供了许多常用功能，包括：
- 文件 I/O 操作
- 网络编程
- 数据库访问
- 图形用户界面
- 正则表达式处理
- 数值计算
- 网页抓取

Python 解释器可以在多种操作系统上运行，包括 Windows、macOS、Linux 和 Unix。这使得 Python 成为跨平台开发的理想选择。

Python 社区非常活跃，拥有丰富的第三方包生态系统。通过 pip 包管理器，开发者可以轻松安装和使用数以万计的开源库。

Python 的应用领域非常广泛，包括 Web 开发、数据分析、机器学习、科学计算、自动化测试、网络爬虫、游戏开发等。

Python 的另一个重要应用是数据分析领域。Pandas、NumPy、Matplotlib 等库使得数据处理和可视化变得非常简单。

近年来，Python 在深度学习和人工智能领域变得特别流行。TensorFlow、PyTorch、Keras 等框架使得神经网络和深度学习变得更加容易上手。

Python 的语法简单易懂，非常适合初学者学习编程。许多大学和在线教育平台都将 Python 作为入门编程语言。

Python 代码通常比 Java 或 C++ 等语言更简洁，但执行速度可能稍慢。对于大多数应用来说，这种速度差异并不明显。

Python 的另一个优点是强大的交互式解释器，开发者可以在其中快速测试代码片段，实验新功能。

Python 使用缩进来定义代码块，这强迫开发者编写格式良好、易于阅读的代码。这种设计选择使 Python 代码具有很高的一致性。

Python 还支持多线程和多进程编程，可以充分利用多核处理器的性能。

Python 的测试框架（如 unittest、pytest）使得编写和运行测试变得非常简单，保证了代码质量。

Python 的文档非常完善，官方网站提供了详尽的教程和参考手册。

Python 是一种功能强大、易于学习、应用广泛的编程语言，值得深入学习和使用。
""")
        print("[OK] 测试文件创建完成")
    
    print(f"\n[步骤 1] 启动浏览器")
    print(f"   访问地址: http://127.0.0.1:5000")
    
    async with async_playwright() as p:
        # 启动浏览器（headless=False 以便观察）
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        try:
            # 1. 访问主页
            print("\n[步骤 2] 访问文件查重工具主页")
            await page.goto("http://127.0.0.1:5000", timeout=10000)
            await page.wait_for_load_state("networkidle", timeout=10000)
            print("   [OK] 页面加载成功")
            
            # 2. 查找文件上传元素
            print("\n[步骤 3] 上传测试文件")
            
            # 查找文件输入框
            file_input1 = page.locator('input[type="file"]').first
            file_input2 = page.locator('input[type="file"]').nth(1)
            
            # 上传文件（使用绝对路径）
            abs_path1 = os.path.abspath(file1)
            abs_path2 = os.path.abspath(file2)
            
            print(f"   上传文件1: {abs_path1}")
            print(f"   上传文件2: {abs_path2}")
            
            await file_input1.set_input_files(abs_path1)
            await file_input2.set_input_files(abs_path2)
            print("   [OK] 文件上传完成")
            
            # 3. 等待比较完成
            print("\n[步骤 4] 执行文件比较")
            
            # 查找比较按钮
            compare_button = page.locator('button:has-text("比较")').first
            await compare_button.click()
            
            # 等待结果显示
            await page.wait_for_selector('.results.visible', timeout=15000)
            print("   [OK] 比较完成")
            
            # 4. 获取相似度结果
            print("\n[步骤 5] 查看比较结果")
            overall_sim = await page.locator('.metric-value').first.text_content()
            print(f"   整体相似度: {overall_sim}")
            
            # 5. 尝试导出Excel
            print("\n[步骤 6] 导出Excel报告")
            export_button = page.locator('#btnExport')
            
            if await export_button.is_visible():
                print("   点击导出按钮...")
                # 创建下载Promise
                async with page.expect_download() as download_info:
                    await export_button.click()
                
                download = await download_info.value
                excel_path = f"downloads/{download.suggested_filename}"
                
                # 确保downloads目录存在
                os.makedirs("downloads", exist_ok=True)
                
                # 保存文件
                await download.save_as(excel_path)
                print(f"   [OK] Excel 文件已下载: {excel_path}")
                
                # 显示文件信息
                if os.path.exists(excel_path):
                    file_size = os.path.getsize(excel_path)
                    print(f"   文件大小: {file_size} 字节")
            else:
                print("   [警告] 导出按钮不可见")
            
            print("\n" + "="*80)
            print("演示完成！")
            print("="*80)
            
        except Exception as e:
            print(f"\n[错误] 演示过程出错: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            # 等待用户观察（可取消）
            print("\n按 Ctrl+C 退出浏览器...")
            await asyncio.sleep(2)
            await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(demo_browser_automation())
    except KeyboardInterrupt:
        print("\n演示已取消")
    except Exception as e:
        print(f"\nFatal error: {e}")
