@echo off
echo 正在安装 ESP32 开发工具...
echo.

REM 安装 esptool
py -m pip install esptool

REM 安装 MicroPython 构建工具
py -m pip install mpy-cross

REM 安装其他依赖
py -m pip install pyserial
py -m pip install adafruit-ampy

echo.
echo 安装完成！
echo.
echo 请确保已安装以下工具：
echo 1. Git (用于克隆 MicroPython 源码)
echo 2. ESP-IDF 工具链 (可选，用于编译)
echo 3. Python 3.8+
pause