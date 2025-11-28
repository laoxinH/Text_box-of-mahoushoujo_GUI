@echo off
chcp 65001 >nul
echo ========================================
echo   魔法少女文本框生成器 - 打包脚本
echo ========================================
echo.

REM 检查 Python 环境
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.10+
    pause
    exit /b 1
)

REM 检查 PyInstaller
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装 PyInstaller...
    pip install pyinstaller
)

echo.
echo [1/3] 清理旧的构建文件...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo.
echo [2/3] 开始打包...
echo.
pyinstaller build_gui.spec --clean

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo [3/3] 打包完成！
echo.
echo 输出文件: dist\魔法少女文本框生成器.exe
echo.

REM 显示文件大小
for %%A in ("dist\魔法少女文本框生成器.exe") do (
    set size=%%~zA
    echo 文件大小: %%~zA bytes
)

echo.
echo ========================================
echo   打包成功！
echo ========================================
pause
