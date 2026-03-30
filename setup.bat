@echo off
echo ESP32-S3-CAM MicroPython 项目设置工具
echo ========================================
echo.

echo 1. 创建目录结构...
if not exist firmware mkdir firmware
if not exist scripts mkdir scripts
if not exist examples mkdir examples
if not exist docs mkdir docs

echo 2. 检查Python环境...
python --version >nul 2>nul
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo 3. 安装必要工具...
call scripts\install_requirements.bat

echo.
echo 设置完成！
echo.
echo 下一步:
echo 1. 将MicroPython固件放入 firmware\ 目录
echo 2. 运行 scripts\flash_firmware.bat 烧录固件
echo 3. 参考 docs\QUICK_START_CN.md 进行开发
echo.
pause