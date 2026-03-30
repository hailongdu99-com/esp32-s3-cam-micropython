@echo off
echo ESP32-S3-CAM MicroPython 固件烧录工具
echo ========================================
echo.

REM 设置串口端口（请根据实际情况修改）
set PORT=COM3
set FIRMWARE=esp32-s3-micropython-camera.bin

REM 检查esptool是否安装
where esptool.py >nul 2>nul
if errorlevel 1 (
    echo 错误: 未找到 esptool.py
    echo 请先运行: py -m pip install esptool
    pause
    exit /b 1
)

echo 检测到的串口:
mode

echo.
echo 请确保:
echo 1. ESP32-S3-CAM 已通过USB连接到电脑
echo 2. 按住了 BOOT 按钮
echo 3. 然后按一下 RST 按钮进入下载模式
echo.
set /p PORT="请输入串口端口 (默认: %PORT%): "
if "%PORT%"=="" set PORT=COM3

echo.
echo 正在擦除Flash...
esptool.py --chip esp32s3 --port %PORT% erase_flash
if errorlevel 1 (
    echo 擦除失败，请检查连接
    pause
    exit /b 1
)

echo.
echo 正在烧录固件...
esptool.py --chip esp32s3 --port %PORT% --baud 921600 write_flash -z 0x0 %FIRMWARE%
if errorlevel 1 (
    echo 烧录失败
    pause
    exit /b 1
)

echo.
echo ✓ 固件烧录成功!
echo.
echo 接下来:
echo 1. 断开USB连接
echo 2. 重新连接USB
echo 3. 使用串口工具连接 (115200 baud)
echo 4. 按RST按钮重启
echo.
pause