#!/usr/bin/env python3
"""
图像处理器模块 - 包含人脸检测、皮肤识别、美颜算法等核心功能
使用NumPy向量化操作优化性能
"""

import cv2
import numpy as np
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QLabel


class ImageProcessor:
    """图像处理器类 - 封装所有图像处理和美颜算法"""
    
    def __init__(self):
        """初始化图像处理器"""
        self.raw_image = None          # 原始图像 (BGR格式)
        self.current_img = None        # 当前处理图像 (BGR格式)
        self.gray_image = None         # 灰度图像
        self.imgskin = None           # 皮肤蒙版 (与图像同尺寸，皮肤区域为1，非皮肤为0)
        self.faces = None             # 人脸检测结果 [(x, y, w, h), ...]
        
        # 加载Haar级联分类器
        self.face_cascade = None
        self._load_face_detector()
    
    def _load_face_detector(self):
        """加载人脸检测器"""
        try:
            self.face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
            if self.face_cascade.empty():
                print("警告: 无法加载人脸检测分类器，请确保haarcascade_frontalface_default.xml文件存在")
                self.face_cascade = None
        except Exception as e:
            print(f"加载人脸检测器失败: {e}")
            self.face_cascade = None
    
    def load_image(self, image_path):
        """加载图像"""
        try:
            self.raw_image = cv2.imread(image_path)
            if self.raw_image is None:
                return False
            self.current_img = self.raw_image.copy()
            self.gray_image = cv2.cvtColor(self.raw_image, cv2.COLOR_BGR2GRAY)
            self.imgskin = None  # 重置皮肤蒙版
            self.faces = None    # 重置人脸检测结果
            return True
        except Exception as e:
            print(f"加载图像失败: {e}")
            return False
    
    def reset_image(self):
        """恢复图像到原始状态"""
        if self.raw_image is not None:
            self.current_img = self.raw_image.copy()
            return True
        return False
    
    # ==================== 人脸检测 ====================
    
    def detect_face(self):
        """人脸识别 - 使用Haar级联分类器"""
        if self.raw_image is None:
            return None
        
        if self.face_cascade is None:
            print("人脸检测器未加载")
            return None
        
        # 转换为灰度图
        gray = cv2.cvtColor(self.raw_image, cv2.COLOR_BGR2GRAY)
        
        # 人脸检测
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        self.faces = faces
        return faces
    
    def mark_face(self, img=None):
        """在图像上标记人脸区域"""
        if img is None:
            if self.current_img is None:
                return None
            img = self.current_img.copy()
        
        if self.faces is None:
            self.detect_face()
        
        if self.faces is not None and len(self.faces) > 0:
            for (x, y, w, h) in self.faces:
                cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        return img
    
    # ==================== 皮肤检测 ====================
    
    def detect_skin(self):
        """皮肤识别 - 使用向量化操作优化性能
        
        基于RGB颜色空间的皮肤检测算法
        条件1: abs(R-G) > 15 and R > G and R > B
        条件2: R > 95 and G > 40 and B > 20 and max(R,G,B) - min(R,G,B) > 15
        条件3: R > 220 and G > 210 and B > 170
        """
        if self.raw_image is None:
            return None
        
        # 获取图像数据
        img = self.raw_image
        rows, cols, _ = img.shape
        
        # 提取RGB通道
        B = img[:, :, 0].astype(np.int32)
        G = img[:, :, 1].astype(np.int32)
        R = img[:, :, 2].astype(np.int32)
        
        # 初始化皮肤蒙版（全0）
        self.imgskin = np.zeros((rows, cols, 3), dtype=np.uint8)
        
        # 条件1: abs(R-G) > 15 and R > G and R > B
        cond1 = (np.abs(R - G) > 15) & (R > G) & (R > B)
        
        # 条件2: R > 95 and G > 40 and B > 20 and max(R,G,B) - min(R,G,B) > 15
        max_rgb = np.maximum(np.maximum(R, G), B)
        min_rgb = np.minimum(np.minimum(R, G), B)
        cond2 = (R > 95) & (G > 40) & (B > 20) & ((max_rgb - min_rgb) > 15)
        
        # 条件3: R > 220 and G > 210 and B > 170
        cond3 = (R > 220) & (G > 210) & (B > 170)
        
        # 合并条件
        skin_mask = cond1 & cond2 | cond3
        
        # 应用蒙版
        self.imgskin[skin_mask] = 1
        
        return self.imgskin
    
    # ==================== 美颜算法 ====================
    
    def dermabrasion(self, value1=3, value2=2):
        """皮肤磨皮算法
        
        Args:
            value1: 精细度 (影响双边滤波的d参数)
            value2: 程度 (影响高斯模糊的核大小)
        
        算法流程:
        1. 双边滤波平滑图像（保持边缘）
        2. 计算细节层 (滤波后 - 原图 + 128)
        3. 高斯模糊细节层
        4. 混合原图和细节层
        5. 应用皮肤蒙版
        """
        if self.current_img is None:
            return None
        
        if value1 == 0 and value2 == 0:
            return self.current_img
        
        # 参数调整
        if value2 == 0:
            value2 = 2
        if value1 == 0:
            value1 = 3
        
        img = self.current_img.copy()
        
        # 计算双边滤波参数
        dx = value1 * 5
        fc = value1 * 12.5
        p = 50  # 混合比例
        
        # 1. 双边滤波
        temp1 = cv2.bilateralFilter(img, dx, fc, fc)
        
        # 2. 计算细节层
        temp2 = temp1.astype(np.int32) - img.astype(np.int32) + 128
        temp2 = np.clip(temp2, 0, 255).astype(np.uint8)
        
        # 3. 高斯模糊
        ksize = 2 * value2 - 1
        temp3 = cv2.GaussianBlur(temp2, (ksize, ksize), 0, 0)
        
        # 4. 混合图像
        temp4 = img.astype(np.int32) + 2 * temp3.astype(np.int32) - 255
        temp4 = np.clip(temp4, 0, 255)
        
        dst = img.astype(np.float32) * (100 - p) / 100 + temp4.astype(np.float32) * (p / 100)
        dst = np.clip(dst, 0, 255).astype(np.uint8)
        
        # 5. 应用皮肤蒙版
        if self.imgskin is not None:
            # 反转蒙版
            imgskin_c = np.uint8(-(self.imgskin.astype(np.int32) - 1))
            # 只在皮肤区域应用磨皮
            dst = dst * self.imgskin + img * imgskin_c
            dst = np.clip(dst, 0, 255).astype(np.uint8)
        
        self.current_img = dst
        return dst
    
    def whitening_skin(self, value=30):
        """皮肤美白算法（基于皮肤识别）
        
        Args:
            value: 美白程度 (0-100)
        
        使用查找表(LUT)优化性能
        """
        if self.current_img is None:
            return None
        
        if self.imgskin is None:
            self.detect_skin()
        
        img = self.current_img.copy()
        
        # 创建查找表(LUT)
        midtones_add = np.zeros(256)
        for i in range(256):
            midtones_add[i] = 0.667 * (1 - ((i - 127.0) / 127) * ((i - 127.0) / 127))
        
        lookup = np.zeros(256, dtype=np.uint8)
        for i in range(256):
            red = i + int(value * midtones_add[i])
            red = max(0, min(255, red))
            lookup[i] = red
        
        # 应用LUT到皮肤区域
        if self.imgskin is not None:
            skin_mask = (self.imgskin[:, :, 0] == 1)
            
            # 对每个通道应用LUT
            for c in range(3):
                channel = img[:, :, c].copy()
                channel[skin_mask] = lookup[channel[skin_mask]]
                img[:, :, c] = channel
        
        self.current_img = img
        return img
    
    def whitening_face(self, value=30):
        """人脸美白算法（基于人脸识别，带边缘羽化）
        
        Args:
            value: 美白程度 (0-100)
        """
        if self.current_img is None:
            return None
        
        img = self.current_img.copy()
        
        # 创建查找表(LUT)
        midtones_add = np.zeros(256)
        for i in range(256):
            midtones_add[i] = 0.667 * (1 - ((i - 127.0) / 127) * ((i - 127.0) / 127))
        
        lookup = np.zeros(256, dtype=np.uint8)
        for i in range(256):
            red = i + int(value * midtones_add[i])
            red = max(0, min(255, red))
            lookup[i] = red
        
        # 如果没有检测到人脸，应用到整张图像
        if self.faces is None or len(self.faces) == 0:
            # 应用到所有像素
            for c in range(3):
                img[:, :, c] = lookup[img[:, :, c]]
        else:
            # 扩展到人脸区域（扩大检测框）
            x, y, w, h = self.faces[0]
            x = max(int(x - (w * np.sqrt(2) - w) / 2), 0)
            y = max(int(y - (h * np.sqrt(2) - h) / 2), 0)
            w = int(w * np.sqrt(2))
            h = int(h * np.sqrt(2))
            
            rows, cols, _ = img.shape
            x2 = min(x + w, cols)
            y2 = min(y + h, rows)
            
            # 应用美白到人脸区域
            for c in range(3):
                img[y:y2, x:x2, c] = lookup[img[y:y2, x:x2, c]]
            
            # 边缘羽化
            process_width = int(max(min(y2 - y, x2 - x) / 8, 2))
            for i in range(1, process_width):
                alpha = (i - 1) / process_width
                
                # 左右边缘
                img[y:y2, x+i-1] = (img[y:y2, x+i-1] * alpha + 
                                      self.current_img[y:y2, x+i-1] * (1 - alpha)).astype(np.uint8)
                img[y:y2, x2-i] = (img[y:y2, x2-i] * alpha + 
                                     self.current_img[y:y2, x2-i] * (1 - alpha)).astype(np.uint8)
                
                # 上下边缘
                img[y+i-1, x:x2] = (img[y+i-1, x:x2] * alpha + 
                                      self.current_img[y+i-1, x:x2] * (1 - alpha)).astype(np.uint8)
                img[y2-i, x:x2] = (img[y2-i, x:x2] * alpha + 
                                     self.current_img[y2-i, x:x2] * (1 - alpha)).astype(np.uint8)
        
        self.current_img = img
        return img
    
    # ==================== 滤镜效果 ====================
    
    def woodcut(self, value=0):
        """木刻滤镜 - 黑白高对比度效果
        
        Args:
            value: 阈值 (0-255，0表示恢复原图)
        """
        if self.raw_image is None:
            return None
        
        if value == 0:
            self.current_img = self.raw_image.copy()
            return self.current_img
        
        # 转换为灰度图
        gray = cv2.cvtColor(self.raw_image, cv2.COLOR_BGR2GRAY)
        
        # 阈值二值化
        threshold = 70 + value
        _, gray = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
        
        # 转换回BGR
        result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        self.current_img = result
        self.gray_image = gray
        
        return result
    
    def pencil_color(self, value=0):
        """铅笔画滤镜（彩色）
        
        Args:
            value: 强度 (0-100，0表示恢复原图)
        """
        if self.current_img is None:
            return None
        
        if value == 0:
            self.current_img = self.raw_image.copy()
            return self.current_img
        
        # 应用铅笔画效果
        sigma_r = value * 0.05
        _, dst_color = cv2.pencilSketch(
            self.current_img, 
            sigma_s=50, 
            sigma_r=sigma_r, 
            shade_factor=0.04
        )
        
        self.current_img = dst_color
        return dst_color
    
    # ==================== 辅助函数 ====================
    
    @staticmethod
    def cv2_to_qpixmap(img):
        """将OpenCV图像(BGR)转换为QPixmap"""
        if img is None:
            return None
        
        # BGR -> RGB
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # 创建QImage
        h, w, ch = rgb_img.shape
        bytes_per_line = ch * w
        qimg = QImage(rgb_img.data, w, h, bytes_per_line, QImage.Format_RGB888)
        
        # 转换为QPixmap
        return QPixmap.fromImage(qimg)
    
    @staticmethod
    def qpixmap_to_cv2(pixmap):
        """将QPixmap转换为OpenCV图像(BGR)"""
        if pixmap is None:
            return None
        
        # QPixmap -> QImage
        qimg = pixmap.toImage()
        
        # QImage -> numpy array
        w = qimg.width()
        h = qimg.height()
        
        # 获取图像数据
        ptr = qimg.bits()
        ptr.setsize(h * w * 4)  # RGBA格式
        
        # 转换为numpy array
        arr = np.array(ptr).reshape(h, w, 4)  # RGBA
        
        # RGBA -> BGR
        bgr = cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR)
        
        return bgr
    
    def get_image_info(self):
        """获取图像信息"""
        if self.raw_image is None:
            return "未加载图像"
        
        h, w, c = self.raw_image.shape
        return f"尺寸: {w}x{h}, 通道: {c}"
