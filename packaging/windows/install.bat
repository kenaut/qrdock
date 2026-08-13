@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title qrdock 安装程序

echo ============================================
echo   qrdock 安装程序 (Windows)
echo ============================================
echo.

REM ============================================
REM 检查 Python 是否安装
REM ============================================
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10 或更高版本。
    echo 下载地址: https://www.python.org/downloads/
    echo 安装时请勾选 "Add Python to PATH"。
    echo.
    pause
    exit /b 1
)

REM 检查 Python 版本
for /f "tokens=2 delims= " %%v in ('python --version 2^>^&1') do set PYVER=%%v
echo [信息] 检测到 Python %PYVER%
echo.

REM ============================================
REM 选择安装方式
REM ============================================
echo 请选择安装方式:
echo   [1] 全局安装（推荐，安装到用户目录）
echo   [2] 虚拟环境安装（隔离，不污染系统）
echo.
set /p CHOICE=请输入选项 (1 或 2): 

if "%CHOICE%"=="1" goto global_install
if "%CHOICE%"=="2" goto venv_install
echo [错误] 无效选项，退出。
pause
exit /b 1

:global_install
echo.
echo [信息] 开始全局安装...
echo.

REM 安装依赖
echo [信息] 安装依赖 (PyQt6, lupa)...
python -m pip install --user PyQt6 lupa
if %errorlevel% neq 0 (
    echo [错误] 依赖安装失败。
    pause
    exit /b 1
)

REM 安装 qrdock
echo [信息] 安装 qrdock...
python -m pip install --user .
if %errorlevel% neq 0 (
    echo [错误] qrdock 安装失败。
    pause
    exit /b 1
)

REM 定位安装路径
for /f "delims=" %%i in ('python -c "import site; print(site.USER_BASE)"') do set USER_BASE=%%i
set QRDOCK_EXE=%USER_BASE%\Scripts\qrdock.exe

goto create_shortcut

:venv_install
echo.
echo [信息] 创建虚拟环境...
if not exist ".venv" (
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo [错误] 虚拟环境创建失败。
        pause
        exit /b 1
    )
)

echo [信息] 安装依赖 (PyQt6, lupa)...
call .venv\Scripts\pip install PyQt6 lupa
if %errorlevel% neq 0 (
    echo [错误] 依赖安装失败。
    pause
    exit /b 1
)

echo [信息] 安装 qrdock...
call .venv\Scripts\pip install .
if %errorlevel% neq 0 (
    echo [错误] qrdock 安装失败。
    pause
    exit /b 1
)

set QRDOCK_EXE=%CD%\.venv\Scripts\qrdock.exe

:create_shortcut
echo.
echo [信息] 创建桌面快捷方式...

REM 获取桌面路径
for /f "delims=" %%i in ('powershell -NoProfile -Command "[Environment]::GetFolderPath('Desktop')"') do set DESKTOP=%%i

REM 创建快捷方式
powershell -NoProfile -Command ^
    "$ws = New-Object -ComObject WScript.Shell; " ^
    "$sc = $ws.CreateShortcut('%DESKTOP%\qrdock.lnk'); " ^
    "$sc.TargetPath = '%QRDOCK_EXE%'; " ^
    "$sc.WorkingDirectory = '%~dp0'; " ^
    "$sc.Description = 'qrdock - 系统操作启动器'; " ^
    "$sc.Save()"

if %errorlevel% neq 0 (
    echo [警告] 快捷方式创建失败，但安装已完成。
) else (
    echo [信息] 桌面快捷方式已创建。
)

echo.
echo ============================================
echo   安装完成！
echo ============================================
echo   启动方式:
echo     - 双击桌面 "qrdock" 快捷方式
echo     - 或在命令行输入: qrdock
echo.
echo   配置文件位置:
echo     %%APPDATA%%\qrdock\config.lua
echo.
pause
exit /b 0
