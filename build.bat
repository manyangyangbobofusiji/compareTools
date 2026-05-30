@echo off
chcp 65001 >nul
echo ========================================
echo   文件比较工具 - 构建可执行程序
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] 安装依赖...
pip install flask python-docx chardet pyinstaller -q

echo [2/3] 构建中...
pyinstaller --onefile ^
  --name "文件比较工具" ^
  --add-data "templates;templates" ^
  --hidden-import comparator ^
  --hidden-import docx ^
  --hidden-import chardet ^
  --clean ^
  --noconsole ^
  app.py

echo.
echo [3/3] 完成!
echo.
echo 可执行文件路径: dist\文件比较工具.exe
echo.
pause
