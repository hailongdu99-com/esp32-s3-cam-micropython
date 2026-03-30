"""
ESP32-S3-CAM 摄像头测试示例
适用于 OV2640/OV5640 摄像头
"""

import camera
import time
import network
import socket
import gc

# 摄像头初始化配置
def init_camera():
    """
    初始化摄像头
    支持 OV2640 和 OV5640
    """
    try:
        # 尝试 OV2640 配置
        camera.init(0, format=camera.JPEG, fb_location=camera.PSRAM)
        print("摄像头初始化成功 (OV2640)")
        return True
    except Exception as e:
        print(f"OV2640 初始化失败: {e}")
        try:
            # 尝试 OV5640 配置
            camera.init(0, format=camera.JPEG, fb_location=camera.PSRAM, 
                       framesize=camera.FRAME_SVGA, 
                       xclk_freq=camera.XCLK_20MHz)
            print("摄像头初始化成功 (OV5640)")
            return True
        except Exception as e2:
            print(f"OV5640 初始化失败: {e2}")
            return False

# 拍照并保存
def take_photo(filename="photo.jpg", quality=10):
    """
    拍摄照片并保存到文件
    quality: JPEG质量 (1-63, 越小质量越好)
    """
    try:
        # 拍摄照片
        buf = camera.capture()
        print(f"照片大小: {len(buf)} 字节")
        
        # 保存到文件
        with open(filename, "wb") as f:
            f.write(buf)
        
        print(f"照片已保存: {filename}")
        return True
    except Exception as e:
        print(f"拍照失败: {e}")
        return False

# 设置WiFi
def connect_wifi(ssid, password):
    """
    连接WiFi网络
    """
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        print(f"正在连接 WiFi: {ssid}")
        wlan.connect(ssid, password)
        
        # 等待连接
        for i in range(20):
            if wlan.isconnected():
                break
            time.sleep(1)
            print(".", end="")
        
        print()
    
    if wlan.isconnected():
        print(f"WiFi连接成功!")
        print(f"IP地址: {wlan.ifconfig()[0]}")
        return wlan.ifconfig()[0]
    else:
        print("WiFi连接失败")
        return None

# 简单的HTTP服务器
def start_http_server(port=80):
    """
    启动简单的HTTP服务器
    """
    addr = socket.getaddrinfo('0.0.0.0', port)[0][-1]
    s = socket.socket()
    s.bind(addr)
    s.listen(1)
    
    print(f"HTTP服务器启动在: http://{addr[0]}:{port}")
    
    while True:
        try:
            cl, addr = s.accept()
            print(f"客户端连接: {addr}")
            
            request = cl.recv(1024)
            request_str = request.decode('utf-8')
            
            # 解析请求
            if "GET /photo.jpg" in request_str:
                # 返回照片
                try:
                    with open("photo.jpg", "rb") as f:
                        photo_data = f.read()
                    
                    response = (
                        "HTTP/1.1 200 OK\r\n"
                        "Content-Type: image/jpeg\r\n"
                        f"Content-Length: {len(photo_data)}\r\n"
                        "\r\n"
                    )
                    cl.send(response.encode())
                    cl.send(photo_data)
                    print("已发送照片")
                except:
                    cl.send("HTTP/1.1 404 Not Found\r\n\r\n")
            
            elif "GET /capture" in request_str:
                # 实时拍照并返回
                try:
                    buf = camera.capture()
                    response = (
                        "HTTP/1.1 200 OK\r\n"
                        "Content-Type: image/jpeg\r\n"
                        f"Content-Length: {len(buf)}\r\n"
                        "\r\n"
                    )
                    cl.send(response.encode())
                    cl.send(buf)
                    print("已发送实时照片")
                except Exception as e:
                    cl.send(f"HTTP/1.1 500 Error\r\n\r\nError: {e}")
            
            elif "GET /" in request_str:
                # 返回HTML页面
                html = """
                <!DOCTYPE html>
                <html>
                <head>
                    <title>ESP32-S3-CAM 摄像头</title>
                    <meta name="viewport" content="width=device-width, initial-scale=1">
                    <style>
                        body { font-family: Arial, sans-serif; margin: 20px; }
                        .container { max-width: 800px; margin: 0 auto; }
                        h1 { color: #333; }
                        .button {
                            display: inline-block;
                            padding: 10px 20px;
                            margin: 10px;
                            background: #007bff;
                            color: white;
                            text-decoration: none;
                            border-radius: 5px;
                        }
                        .button:hover { background: #0056b3; }
                        img { max-width: 100%; margin: 20px 0; border: 1px solid #ddd; }
                    </style>
                </head>
                <body>
                    <div class="container">
                        <h1>ESP32-S3-CAM 摄像头控制</h1>
                        <p>
                            <a class="button" href="/capture">实时拍照</a>
                            <a class="button" href="/photo.jpg">查看保存的照片</a>
                        </p>
                        <div id="image-container">
                            <p>点击上方按钮查看照片</p>
                        </div>
                    </div>
                </body>
                </html>
                """
                response = (
                    "HTTP/1.1 200 OK\r\n"
                    "Content-Type: text/html\r\n"
                    f"Content-Length: {len(html)}\r\n"
                    "\r\n"
                ) + html
                cl.send(response.encode())
            
            else:
                cl.send("HTTP/1.1 404 Not Found\r\n\r\n")
            
            cl.close()
            
        except KeyboardInterrupt:
            print("\n服务器停止")
            break
        except Exception as e:
            print(f"服务器错误: {e}")
            cl.close()

# MJPEG流服务器
def start_mjpeg_stream(port=8080):
    """
    启动MJPEG流服务器
    """
    addr = socket.getaddrinfo('0.0.0.0', port)[0][-1]
    s = socket.socket()
    s.bind(addr)
    s.listen(1)
    
    print(f"MJPEG流服务器启动在: http://{addr[0]}:{port}/stream")
    
    boundary = "frame"
    mjpeg_header = (
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: multipart/x-mixed-replace; boundary=" + boundary + "\r\n"
        "\r\n"
    )
    
    while True:
        try:
            cl, addr = s.accept()
            print(f"MJPEG客户端连接: {addr}")
            
            request = cl.recv(1024)
            
            # 发送MJPEG头
            cl.send(mjpeg_header.encode())
            
            # 持续发送帧
            frame_count = 0
            while True:
                try:
                    buf = camera.capture()
                    frame = (
                        "--" + boundary + "\r\n"
                        "Content-Type: image/jpeg\r\n"
                        "Content-Length: " + str(len(buf)) + "\r\n"
                        "\r\n"
                    )
                    cl.send(frame.encode())
                    cl.send(buf)
                    cl.send("\r\n".encode())
                    
                    frame_count += 1
                    if frame_count % 10 == 0:
                        print(f"已发送 {frame_count} 帧")
                    
                    time.sleep(0.1)  # 约10 FPS
                    
                except Exception as e:
                    print(f"帧捕获失败: {e}")
                    break
            
            cl.close()
            print("MJPEG客户端断开")
            
        except KeyboardInterrupt:
            print("\nMJPEG服务器停止")
            break
        except Exception as e:
            print(f"MJPEG服务器错误: {e}")

# 主函数
def main():
    print("=" * 50)
    print("ESP32-S3-CAM 摄像头测试")
    print("=" * 50)
    
    # 初始化摄像头
    if not init_camera():
        print("摄像头初始化失败，请检查硬件连接")
        return
    
    # 拍照测试
    print("\n1. 拍照测试...")
    take_photo("test_photo.jpg")
    
    # 连接WiFi（需要配置）
    print("\n2. WiFi连接...")
    # 请修改为你的WiFi信息
    # ip = connect_wifi("你的WiFi名称", "你的WiFi密码")
    
    # 启动服务器
    print("\n3. 启动服务器...")
    print("按 Ctrl+C 停止")
    
    # 注意：由于内存限制，不能同时运行多个服务器
    # 取消注释以下你想要运行的功能：
    
    # 选项1: HTTP服务器
    # start_http_server(80)
    
    # 选项2: MJPEG流服务器
    # start_mjpeg_stream(8080)
    
    print("\n测试完成!")

if __name__ == "__main__":
    main()