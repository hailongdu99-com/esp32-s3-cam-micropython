# ESP32-S3-CAM MicroPython 固件

## 硬件信息
- 开发板：ESP32-S3-CAM (ES6P32S3N16R8)
- 摄像头：OV2640 / OV5640
- 内存：16MB PSRAM
- Flash：8MB

## 固件特性
1. MicroPython v1.23.0 或更新版本
2. 摄像头驱动支持 (OV2640/OV5640)
3. PSRAM 支持
4. JPEG 图像捕捉
5. HTTP 服务器和 MJPEG 流
6. WiFi 支持
7. 文件系统支持

## 目录结构
```
esp32-s3-cam-micropython/
├── firmware/          # 编译好的固件文件
├── scripts/          # 烧录和测试脚本
├── examples/         # 示例代码
└── docs/            # 文档
```