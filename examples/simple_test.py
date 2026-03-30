"""
ESP32-S3-CAM 简单测试脚本
快速验证摄像头功能
"""

import camera
import time
import gc

print("ESP32-S3-CAM 摄像头测试")
print("=" * 40)

# 释放内存
gc.collect()
print(f"可用内存: {gc.mem_free()} 字节")

# 尝试不同的摄像头配置
configs = [
    {"name": "OV2640 默认", "framesize": camera.FRAME_SVGA, "xclk_freq": camera.XCLK_20MHz},
    {"name": "OV2640 QVGA", "framesize": camera.FRAME_QVGA, "xclk_freq": camera.XCLK_10MHz},
    {"name": "OV5640 默认", "framesize": camera.FRAME_UXGA, "xclk_freq": camera.XCLK_20MHz},
]

for config in configs:
    print(f"\n尝试配置: {config['name']}")
    try:
        # 初始化摄像头
        camera.deinit()  # 先释放之前的配置
        time.sleep(0.1)
        
        camera.init(0, 
                   format=camera.JPEG,
                   fb_location=camera.PSRAM,
                   framesize=config["framesize"],
                   xclk_freq=config["xclk_freq"])
        
        print(f"  ✓ 初始化成功")
        
        # 拍照测试
        for i in range(3):
            try:
                buf = camera.capture()
                print(f"  ✓ 拍照 {i+1}: {len(buf)} 字节")
                time.sleep(0.5)
            except Exception as e:
                print(f"  ✗ 拍照失败: {e}")
                break
        
        # 保存一张照片
        filename = f"photo_{config['name'].replace(' ', '_')}.jpg"
        with open(filename, "wb") as f:
            f.write(buf)
        print(f"  ✓ 照片已保存: {filename}")
        
        break  # 找到可用的配置
        
    except Exception as e:
        print(f"  ✗ 配置失败: {e}")
        continue

print("\n" + "=" * 40)
print("测试完成!")
print("请检查生成的照片文件")

# 显示摄像头信息
try:
    print("\n摄像头信息:")
    print(f"  分辨率: {camera.framesize()}")
    print(f"  格式: {camera.format()}")
    print(f"  质量: {camera.quality()}")
except:
    print("无法获取摄像头信息")