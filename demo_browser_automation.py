import asyncio
import os
from playwright.async_api import async_playwright
from pathlib import Path

async def demo_file_compare_tool():
    # 初始化 Playwright
    async with async_playwright() as p:
        # 启动浏览器
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            accept_downloads=True,
            viewport={'width': 1280, 'height': 720}
        )
        page = await context.new_page()

        try:
            # 步骤1: 打开浏览器访问网站
            print("步骤1: 打开浏览器访问 http://127.0.0.1:5000")
            await page.goto("http://127.0.0.1:5000", wait_until="networkidle")

            # 步骤2: 等待页面完全加载
            print("步骤2: 等待页面完全加载")
            await page.wait_for_load_state("domcontentloaded")
            await page.wait_for_timeout(2000)  # 额外等待确保渲染完成

            # 步骤3: 截图保存初始状态
            print("步骤3: 截图保存初始状态")
            await page.screenshot(path="D:/05.Code/file-compare-tool/demo_screenshot_1.png", full_page=True)
            print("已保存: D:/05.Code/file-compare-tool/demo_screenshot_1.png")

            # 步骤4: 上传文件
            print("步骤4: 上传测试文件")
            file_input1 = page.locator('input[type="file"]').first
            file_input2 = page.locator('input[type="file"]').nth(1)

            # 使用绝对路径
            file1_path = "D:/05.Code/file-compare-tool/test_file1.txt"
            file2_path = "D:/05.Code/file-compare-tool/test_file2.txt"

            await file_input1.set_input_files(file1_path)
            await file_input2.set_input_files(file2_path)
            print(f"已上传: {file1_path}")
            print(f"已上传: {file2_path}")

            # 等待文件上传完成
            await page.wait_for_timeout(1000)

            # 步骤5: 点击"开始比较"按钮
            print("步骤5: 点击开始比较按钮")
            # 尝试多种可能的选择器
            start_button = page.locator('button:has-text("开始比较")')
            if await start_button.count() > 0:
                await start_button.click()
                print("已点击: 开始比较")
            else:
                # 尝试其他可能的选择器
                start_button = page.locator('button:has-text("比较")')
                if await start_button.count() > 0:
                    await start_button.first.click()
                    print("已点击: 比较")
                else:
                    print("未找到比较按钮，尝试点击第一个按钮")
                    await page.locator('button').first.click()

            # 步骤6: 等待比较完成
            print("步骤6: 等待比较完成")
            # 等待处理完成（检查按钮状态或结果显示）
            await page.wait_for_timeout(5000)  # 等待5秒让比较完成

            # 检查是否有加载指示器或进度条，如果有则等待其消失
            while True:
                loading = page.locator('text=/正在比较|处理中|Loading|loading/i')
                if await loading.count() > 0:
                    print("检测到加载中...")
                    await page.wait_for_timeout(2000)
                else:
                    break

            # 步骤7: 截图保存比较结果
            print("步骤7: 截图保存比较结果")
            await page.screenshot(path="D:/05.Code/file-compare-tool/demo_screenshot_2.png", full_page=True)
            print("已保存: D:/05.Code/file-compare-tool/demo_screenshot_2.png")

            # 步骤8: 查找并点击"导出 Excel 报告"按钮
            print("步骤8: 查找并点击导出按钮")
            export_button = page.locator('button:has-text("导出")')
            if await export_button.count() > 0:
                await export_button.click()
                print("已点击: 导出Excel报告")

                # 等待下载
                print("步骤9: 等待文件下载")
                await page.wait_for_timeout(3000)

                # 获取下载信息
                downloads = context.pages
                if downloads:
                    # 检查下载文件夹
                    download_path = Path.home() / "Downloads"
                    if download_path.exists():
                        excel_files = list(download_path.glob("*.xlsx")) + list(download_path.glob("*.xls"))
                        if excel_files:
                            latest_file = max(excel_files, key=os.path.getmtime)
                            print(f"下载的文件: {latest_file}")
                            print(f"文件大小: {os.path.getsize(latest_file)} 字节")
                        else:
                            print("未找到下载的 Excel 文件")
                    else:
                        print(f"下载目录不存在: {download_path}")

                # 步骤10: 截图保存导出后状态
                print("步骤10: 截图保存导出后状态")
                await page.screenshot(path="D:/05.Code/file-compare-tool/demo_screenshot_3.png", full_page=True)
                print("已保存: D:/05.Code/file-compare-tool/demo_screenshot_3.png")
            else:
                print("未找到导出按钮")

            # 步骤11: 关闭浏览器
            print("步骤11: 关闭浏览器")
            await browser.close()
            print("浏览器已关闭")

            print("\n=== 演示完成 ===")
            print("已生成截图文件:")
            print("1. demo_screenshot_1.png - 初始上传界面")
            print("2. demo_screenshot_2.png - 比较结果页面")
            print("3. demo_screenshot_3.png - 导出Excel后的状态")

        except Exception as e:
            print(f"发生错误: {str(e)}")
            import traceback
            traceback.print_exc()
            # 发生错误时也截图保存
            await page.screenshot(path="D:/05.Code/file-compare-tool/error_screenshot.png", full_page=True)
            await browser.close()

if __name__ == "__main__":
    asyncio.run(demo_file_compare_tool())
