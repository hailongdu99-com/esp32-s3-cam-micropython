"""
ESP32-S3-CAM 摄像头驱动模块
支持 OV2640 和 OV5640
"""

import machine
import gc
import time

# 摄像头寄存器定义
class CameraRegisters:
    # OV2640 寄存器
    OV2640_REG = {
        'reset': 0xFF,
        'pid': 0x0A,
        'ver': 0x0B,
    }
    
    # OV5640 寄存器
    OV5640_REG = {
        'reset': 0x3008,
        'pid': 0x300A,
        'ver': 0x300B,
    }

class ESP32S3Camera:
    def __init__(self, i2c_bus=0, sda_pin=18, scl_pin=23, xclk_pin=15):
        """
        初始化摄像头
        :param i2c_bus: I2C总线号
        :param sda_pin: SDA引脚
        :param scl_pin: SCL引脚
        :param xclk_pin: XCLK引脚
        """
        self.i2c = None
        self.camera_type = None
        self.initialized = False
        
        # 引脚配置
        self.pins = {
            'd0': 9, 'd1': 10, 'd2': 11, 'd3': 12,
            'd4': 14, 'd5': 16, 'd6': 17, 'd7': 5,
            'vsync': 6, 'href': 7, 'pclk': 13,
            'xclk': xclk_pin, 'sda': sda_pin, 'scl': scl_pin
        }
        
        # 初始化I2C
        self._init_i2c(i2c_bus, sda_pin, scl_pin)
        
    def _init_i2c(self, bus, sda, scl):
        """初始化I2C总线"""
        try:
            self.i2c = machine.I2C(bus, sda=machine.Pin(sda), scl=machine.Pin(scl), freq=400000)
            print(f"I2C初始化成功 (SDA:{sda}, SCL:{scl})")
            return True
        except Exception as e:
            print(f"I2C初始化失败: {e}")
            return False
    
    def detect_camera(self):
        """检测摄像头型号"""
        if not self.i2c:
            print("I2C未初始化")
            return None
        
        try:
            # 尝试检测OV2640 (地址0x30)
            addr = 0x30
            self.i2c.writeto(addr, bytes([0xFF, 0x01]))
            pid = self.i2c.readfrom_mem(addr, 0x0A, 1)[0]
            ver = self.i2c.readfrom_mem(addr, 0x0B, 1)[0]
            
            if pid == 0x26 and (ver == 0x41 or ver == 0x42):
                print(f"检测到 OV2640 (PID:0x{pid:02X}, VER:0x{ver:02X})")
                self.camera_type = 'OV2640'
                return 'OV2640'
        
        except:
            pass
        
        try:
            # 尝试检测OV5640 (地址0x3C)
            addr = 0x3C
            pid_h = self.i2c.readfrom_mem(addr, 0x300A, 1)[0]
            pid_l = self.i2c.readfrom_mem(addr, 0x300B, 1)[0]
            pid = (pid_h << 8) | pid_l
            
            if pid == 0x5640:
                print(f"检测到 OV5640 (PID:0x{pid:04X})")
                self.camera_type = 'OV5640'
                return 'OV5640'
        
        except:
            pass
        
        print("未检测到摄像头")
        return None
    
    def init(self, format='JPEG', framesize='SVGA', quality=10):
        """
        初始化摄像头
        :param format: 图像格式 ('JPEG', 'RGB565', 'GRAYSCALE')
        :param framesize: 分辨率 ('QQVGA', 'QVGA', 'VGA', 'SVGA', 'XGA', 'SXGA', 'UXGA')
        :param quality: JPEG质量 (1-63)
        """
        if not self.camera_type:
            print("请先检测摄像头型号")
            return False
        
        print(f"初始化 {self.camera_type} 摄像头...")
        print(f"  格式: {format}")
        print(f"  分辨率: {framesize}")
        print(f"  质量: {quality}")
        
        # 设置摄像头参数
        try:
            if self.camera_type == 'OV2640':
                self._init_ov2640(format, framesize, quality)
            elif self.camera_type == 'OV5640':
                self._init_ov5640(format, framesize, quality)
            
            self.initialized = True
            print("摄像头初始化成功")
            return True
            
        except Exception as e:
            print(f"摄像头初始化失败: {e}")
            return False
    
    def _init_ov2640(self, format, framesize, quality):
        """初始化OV2640摄像头"""
        addr = 0x30
        
        # 复位摄像头
        self.i2c.writeto_mem(addr, 0xFF, bytes([0x01]))
        self.i2c.writeto_mem(addr, 0x12, bytes([0x80]))
        time.sleep(0.1)
        
        # 设置JPEG格式
        if format == 'JPEG':
            # OV2640 JPEG模式配置
            jpeg_regs = [
                (0xFF, 0x00),
                (0x2C, 0xFF),
                (0x2E, 0xDF),
                (0xFF, 0x01),
                (0x3C, 0x32),
                (0x11, 0x00),  # 时钟分频
                (0x09, 0x02),  # 曝光控制
                (0x04, 0x28),  # 镜像翻转
                (0x13, 0xE5),  # COM8
                (0x14, 0x48),  # COM9
                (0x2C, 0x0C),
                (0x33, 0x78),
                (0x3A, 0x33),
                (0x3B, 0xFB),
                (0x3E, 0x00),
                (0x43, 0x11),
                (0x16, 0x10),
                (0x39, 0x92),
                (0x35, 0xDA),
                (0x22, 0x1A),
                (0x37, 0xC3),
                (0x23, 0x00),
                (0x34, 0xC0),
                (0x36, 0x1A),
                (0x06, 0x88),
                (0x07, 0xC0),
                (0x0D, 0x87),
                (0x0E, 0x41),
                (0x4C, 0x00),
                (0x48, 0x00),
                (0x5B, 0x00),
                (0x42, 0x03),
                (0x4A, 0x81),
                (0x21, 0x99),
                (0x24, 0x40),
                (0x25, 0x38),
                (0x26, 0x82),
                (0x5C, 0x00),
                (0x63, 0x00),
                (0x46, 0x22),
                (0x0C, 0x3A),
                (0x5D, 0x55),
                (0x5E, 0x7D),
                (0x5F, 0x7D),
                (0x60, 0x55),
                (0x61, 0x70),
                (0x62, 0x80),
                (0x7C, 0x05),
                (0x20, 0x80),
                (0x28, 0x30),
                (0x6C, 0x00),
                (0x6D, 0x80),
                (0x6E, 0x00),
                (0x70, 0x02),
                (0x71, 0x94),
                (0x73, 0xC1),
                (0x3D, 0x34),
                (0x12, 0x04),  # COM7 - 设置JPEG模式
                (0x40, 0xD0),  # COM15
                (0xFF, 0x00),
                (0xE0, 0x14),
                (0xE1, 0x77),
                (0xE5, 0x1F),
                (0xD7, 0x03),
                (0xDA, 0x10),
                (0xE0, 0x00),
            ]
            
            for reg, val in jpeg_regs:
                self.i2c.writeto_mem(addr, reg, bytes([val]))
        
        # 设置分辨率
        resolution_regs = self._get_resolution_regs_ov2640(framesize)
        for reg, val in resolution_regs:
            self.i2c.writeto_mem(addr, reg, bytes([val]))
        
        # 设置质量
        self.i2c.writeto_mem(addr, 0x44, bytes([quality & 0x3F]))
    
    def _init_ov5640(self, format, framesize, quality):
        """初始化OV5640摄像头"""
        addr = 0x3C
        
        # 复位摄像头
        self.i2c.writeto_mem(addr, 0x3008, bytes([0x82]))
        time.sleep(0.1)
        self.i2c.writeto_mem(addr, 0x3008, bytes([0x42]))
        time.sleep(0.1)
        
        # 基础配置
        if format == 'JPEG':
            # OV5640 JPEG模式配置
            jpeg_regs = [
                (0x3103, 0x03),  # 系统时钟分频
                (0x3008, 0x82),  # 复位
                (0x3103, 0x03),
                (0x3017, 0xFF),
                (0x3018, 0xFF),
                (0x3034, 0x1A),
                (0x3037, 0x13),
                (0x3108, 0x01),
                (0x3630, 0x36),
                (0x3631, 0x0E),
                (0x3632, 0xE2),
                (0x3633, 0x12),
                (0x3621, 0xE0),
                (0x3704, 0xA0),
                (0x3703, 0x5A),
                (0x3715, 0x78),
                (0x3717, 0x01),
                (0x370B, 0x60),
                (0x3705, 0x1A),
                (0x3905, 0x02),
                (0x3906, 0x10),
                (0x3901, 0x0A),
                (0x3731, 0x12),
                (0x3600, 0x08),
                (0x3601, 0x33),
                (0x302D, 0x60),
                (0x3620, 0x52),
                (0x371B, 0x20),
                (0x471C, 0x50),
                (0x3A13, 0x43),
                (0x3634, 0x87),
                (0x3622, 0x01),
                (0x3A01, 0x34),
                (0x3A00, 0x78),
                (0x3A18, 0x00),
                (0x3A19, 0xF8),
                (0x3635, 0x13),
                (0x3636, 0x03),
                (0x3634, 0x40),
                (0x3620, 0x42),
                (0x3A1F, 0x10),
                (0x3A1B, 0x14),
                (0x3A1E, 0x0E),
                (0x3A11, 0x40),
                (0x3A1F, 0x10),
                (0x3016, 0x10),
                (0x3621, 0x17),
                (0x3800, 0x00),
                (0x3801, 0x00),
                (0x3802, 0x00),
                (0x3803, 0x06),
                (0x3804, 0x0A),
                (0x3805, 0x3F),
                (0x3806, 0x07),
                (0x3807, 0x9D),
                (0x3808, 0x02),  # 输出宽度高字节
                (0x3809, 0x80),  # 输出宽度低字节
                (0x380A, 0x01),  # 输出高度高字节
                (0x380B, 0xE0),  # 输出高度低字节
                (0x380C, 0x07),
                (0x380D, 0x64),
                (0x380E, 0x02),
                (0x380F, 0xE4),
                (0x3810, 0x00),
                (0x3811, 0x10),
                (0x3812, 0x00),
                (0x3813, 0x06),
                (0x3618, 0x00),
                (0x3612, 0x29),
                (0x3708, 0x64),
                (0x3709, 0x52),
                (0x370C, 0x03),
                (0x3A02, 0x03),
                (0x3A03, 0xD8),
                (0x3A08, 0x01),
                (0x3A09, 0x27),
                (0x3A0A, 0x00),
                (0x3A0B, 0xF6),
                (0x3A0D, 0x04),
                (0x3A0E, 0x03),
                (0x3A0F, 0x58),
                (0x3A10, 0x50),
                (0x3A1B, 0x58),
                (0x3A1E, 0x50),
                (0x3A11, 0x60),
                (0x3A1F, 0x28),
                (0x3A00, 0x78),
                (0x3500, 0x00),
                (0x3501, 0x00),
                (0x3502, 0x00),
                (0x350A, 0x00),
                (0x350B, 0x00),
                (0x3503, 0x00),
                (0x3824, 0x11),
                (0x3501, 0x1F),
                (0x3502, 0x80),
                (0x3820, 0x46),
                (0x3821, 0x00),
                (0x3814, 0x31),
                (0x3815, 0x31),
                (0x3800, 0x00),
                (0x3801, 0x00),
                (0x3802, 0x00),
                (0x3803, 0x04),
                (0x3804, 0x0A),
                (0x3805, 0x3F),
                (0x3806, 0x07),
                (0x3807, 0x9B),
                (0x3808, 0x02),
                (0x3809, 0x80),
                (0x380A, 0x01),
                (0x380B, 0xE0),
                (0x380C, 0x07),
                (0x380D, 0x68),
                (0x380E, 0x03),
                (0x380F, 0xD8),
                (0x3810, 0xC0),
                (0x3818, 0xC0),
                (0x381C, 0x10),
                (0x381D, 0xA0),
                (0x381E, 0x05),
                (0x381F, 0x80),
                (0x3820, 0x00),
                (0x3821,