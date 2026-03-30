@echo off
echo ESP32-S3-CAM MicroPython 固件编译工具
echo ========================================
echo.

REM 检查Docker是否安装
docker --version >nul 2>nul
if errorlevel 1 (
    echo 错误: 未安装Docker
    echo 请先安装Docker Desktop: https://www.docker.com/products/docker-desktop/
    echo 或者使用在线编译服务
    pause
    exit /b 1
)

echo 1. 创建编译目录...
if not exist build mkdir build
cd build

echo 2. 克隆MicroPython源码...
if not exist micropython (
    git clone --recursive https://github.com/micropython/micropython.git
) else (
    cd micropython
    git pull
    cd ..
)

echo 3. 使用Docker编译固件...
echo 正在编译ESP32-S3-CAM固件，这可能需要10-20分钟...
echo.

REM 使用ESP-IDF v5.1 Docker镜像编译
docker run --rm -v "%CD%\micropython:/micropython" -w /micropython espressif/idf:release-v5.1 bash -c "
    # 安装必要工具
    apt-get update && apt-get install -y cmake ninja-build ccache
    
    # 进入ESP32端口目录
    cd ports/esp32
    
    # 更新子模块
    make submodules
    
    # 配置ESP32-S3-CAM
    echo '配置ESP32-S3-CAM...'
    
    # 创建自定义配置
    cat > boards/ESP32_S3_CAM/board.h << 'EOF'
#ifndef MICROPY_INCLUDED_ESP32_BOARDS_ESP32_S3_CAM_BOARD_H
#define MICROPY_INCLUDED_ESP32_BOARDS_ESP32_S3_CAM_BOARD_H

#define MICROPY_HW_BOARD_NAME \"ESP32-S3-CAM\"
#define MICROPY_HW_MCU_NAME \"ESP32S3\"

// 摄像头引脚配置 (OV2640/OV5640)
#define CAMERA_MODEL_ESP32_S3_CAM
#define CAMERA_PIN_PWDN    -1  // 电源控制
#define CAMERA_PIN_RESET   -1  // 复位
#define CAMERA_PIN_XCLK    15  // 时钟
#define CAMERA_PIN_SIOD    18  // I2C SDA
#define CAMERA_PIN_SIOC    23  // I2C SCL
#define CAMERA_PIN_D7      5   // 数据7
#define CAMERA_PIN_D6      17  // 数据6
#define CAMERA_PIN_D5      16  // 数据5
#define CAMERA_PIN_D4      14  // 数据4
#define CAMERA_PIN_D3      12  // 数据3
#define CAMERA_PIN_D2      11  // 数据2
#define CAMERA_PIN_D1      10  // 数据1
#define CAMERA_PIN_D0      9   // 数据0
#define CAMERA_PIN_VSYNC   6   // 垂直同步
#define CAMERA_PIN_HREF    7   // 水平参考
#define CAMERA_PIN_PCLK    13  // 像素时钟

// PSRAM配置 (16MB)
#define BOARD_HAS_PSRAM
#define MICROPY_HW_PSRAM_SIZE (16 * 1024 * 1024)
#define MICROPY_HW_PSRAM_CS   10

// Flash配置 (8MB)
#define MICROPY_HW_FLASH_SIZE (8 * 1024 * 1024)

// 启用摄像头模块
#define MICROPY_PY_CAMERA (1)

// 其他配置
#define MICROPY_HW_ENABLE_SDCARD (1)
#define MICROPY_HW_ENABLE_WIFI (1)
#define MICROPY_HW_ENABLE_BLUETOOTH (0)

#endif
EOF

    # 创建板级定义文件
    cat > boards/ESP32_S3_CAM/mpconfigboard.mk << 'EOF'
# ESP32-S3-CAM 板级配置

# MCU设置
MCU = esp32s3
BOARD = ESP32_S3_CAM

# Flash设置
FLASH_SIZE = 8MB
FLASH_MODE = qio
FLASH_FREQ = 80m

# PSRAM设置
BOARD_HAS_PSRAM = yes
PSRAM_SIZE = 16MB
PSRAM_MODE = qio
PSRAM_FREQ = 80m

# 分区表
PARTITION_TABLE = partitions_8mb.csv

# 功能启用
ENABLE_CAMERA = 1
ENABLE_PSRAM = 1
ENABLE_WIFI = 1
ENABLE_BLUETOOTH = 0
ENABLE_SDCARD = 1

# 优化选项
CFLAGS += -DCONFIG_SPIRAM_USE_MALLOC=1
CFLAGS += -DCONFIG_SPIRAM_USE_CAPS_ALLOC=1
CFLAGS += -DCONFIG_SPIRAM_MALLOC_ALWAYSINTERNAL=16384
EOF

    # 创建分区表
    cat > boards/ESP32_S3_CAM/partitions_8mb.csv << 'EOF'
# Name,   Type, SubType, Offset,  Size, Flags
nvs,      data, nvs,     0x9000,  0x6000,
phy_init, data, phy,     0xf000,  0x1000,
factory,  app,  factory, 0x10000, 0x300000,
storage,  data, spiffs,  0x310000, 0x100000,
ota_0,    app,  ota_0,   0x410000, 0x300000,
ota_1,    app,  ota_1,   0x710000, 0x300000,
EOF

    # 编译固件
    echo '开始编译...'
    make BOARD=ESP32_S3_CAM USER_C_MODULES=../../../examples/camera/micropython.cmake clean
    make BOARD=ESP32_S3_CAM USER_C_MODULES=../../../examples/camera/micropython.cmake -j4
    
    echo '编译完成!'
    
    # 复制固件文件
    cp build-ESP32_S3_CAM/firmware.bin /micropython/ports/esp32/esp32-s3-cam-micropython.bin
"

if exist "build\micropython\ports\esp32\esp32-s3-cam-micropython.bin" (
    echo.
    echo ✓ 固件编译成功!
    echo.
    echo 固件位置: build\micropython\ports\esp32\esp32-s3-cam-micropython.bin
    echo.
    echo 复制到 firmware 目录...
    copy "build\micropython\ports\esp32\esp32-s3-cam-micropython.bin" "..\firmware\esp32-s3-cam-micropython.bin"
    echo.
    echo 现在可以运行 flash_firmware.bat 烧录固件了!
) else (
    echo.
    echo ✗ 固件编译失败
    echo 请检查Docker是否运行，网络是否正常
)

echo.
pause