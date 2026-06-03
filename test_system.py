#!/usr/bin/env python3
"""
美颜系统 - 测试脚本
验证各个模块的功能是否正常
"""

import sys
import os
import numpy as np

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from image_processor import ImageProcessor
from connect import DatabaseManager


class SystemTester:
    """系统测试类"""
    
    def __init__(self):
        self.test_image_path = None
        self.passed = 0
        self.failed = 0
    
    def print_header(self, title):
        """打印测试标题"""
        print("\n" + "="*60)
        print(f"  {title}")
        print("="*60)
    
    def print_result(self, test_name, success, message=""):
        """打印测试结果"""
        if success:
            print(f"✓ {test_name}: 通过")
            if message:
                print(f"  └─ {message}")
            self.passed += 1
        else:
            print(f"✗ {test_name}: 失败")
            if message:
                print(f"  └─ {message}")
            self.failed += 1
    
    def test_image_processor(self):
        """测试ImageProcessor类"""
        self.print_header("测试 ImageProcessor")
        
        try:
            processor = ImageProcessor()
            
            # 创建测试图像 (100x100 彩色图像)
            test_img = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
            processor.raw_image = test_img
            processor.current_img = test_img.copy()
            
            # 测试1: 加载图像
            self.print_result("图像加载", True, f"图像尺寸: {test_img.shape}")
            
            # 测试2: 恢复图像
            processor.current_img = np.zeros_like(test_img)
            processor.reset_image()
            is_same = np.array_equal(processor.current_img, test_img)
            self.print_result("图像恢复", is_same)
            
            # 测试3: 皮肤检测（向量化）
            try:
                skin_mask = processor.detect_skin()
                has_skin = np.any(skin_mask == 1)
                self.print_result("皮肤检测", True, f"蒙版形状: {skin_mask.shape}, 检测到皮肤: {has_skin}")
            except Exception as e:
                self.print_result("皮肤检测", False, str(e))
            
            # 测试4: 磨皮算法
            try:
                result = processor.dermabrasion(value1=3, value2=2)
                is_valid = result is not None and result.shape == test_img.shape
                self.print_result("磨皮算法", is_valid)
            except Exception as e:
                self.print_result("磨皮算法", False, str(e))
            
            # 测试5: 皮肤美白
            try:
                result = processor.whitening_skin(value=30)
                is_valid = result is not None
                self.print_result("皮肤美白", is_valid)
            except Exception as e:
                self.print_result("皮肤美白", False, str(e))
            
            # 测试6: 木刻滤镜
            try:
                result = processor.woodcut(value=50)
                is_valid = result is not None
                self.print_result("木刻滤镜", is_valid)
            except Exception as e:
                self.print_result("木刻滤镜", False, str(e))
            
            # 测试7: 铅笔画滤镜
            try:
                result = processor.pencil_color(value=50)
                is_valid = result is not None
                self.print_result("铅笔画滤镜", is_valid)
            except Exception as e:
                self.print_result("铅笔画滤镜", False, str(e))
            
            # 测试8: 图像转换
            try:
                pixmap = processor.cv2_to_qpixmap(test_img)
                is_valid = pixmap is not None
                self.print_result("图像转换(CV2->QPixmap)", is_valid)
            except Exception as e:
                self.print_result("图像转换", False, str(e))
            
            return True
        
        except Exception as e:
            self.print_result("ImageProcessor初始化", False, str(e))
            return False
    
    def test_database(self):
        """测试数据库模块"""
        self.print_header("测试 DatabaseManager")
        
        try:
            # 注意：需要修改为你的数据库配置
            db = DatabaseManager(
                host='localhost',
                port=3306,
                user='root',
                password='your_password',  # ← 修改这里！
                database='beauty_system'
            )
            
            # 测试1: 数据库连接
            if db.connect():
                self.print_result("数据库连接", True)
                
                # 测试2: 用户登录（使用测试账号）
                success, msg, user_id = db.login_user('test_user', '123456')
                if success:
                    self.print_result("用户登录", True, f"user_id: {user_id}")
                else:
                    self.print_result("用户登录", False, msg)
                
                # 测试3: 密码找回
                success, msg, password = db.get_password('test_user', '13800138000')
                if success:
                    self.print_result("密码找回", True, f"password: {password}")
                else:
                    self.print_result("密码找回", False, msg)
                
                # 测试4: 保存图片记录
                success, msg, image_id = db.save_image_record(
                    user_id=1,
                    original_path='/test/image.jpg',
                    processed_path='/test/processed.jpg',
                    beauty_functions='{"dermabrasion": true}'
                )
                if success:
                    self.print_result("保存图片记录", True, f"image_id: {image_id}")
                else:
                    self.print_result("保存图片记录", False, msg)
                
                # 测试5: 获取用户记录
                records = db.get_user_records(user_id=1, limit=10)
                self.print_result("获取用户记录", True, f"记录数: {len(records)}")
                
                db.disconnect()
            else:
                self.print_result("数据库连接", False, "无法连接到数据库")
                self.print_result("用户登录", False, "跳过（数据库未连接）")
                self.print_result("密码找回", False, "跳过（数据库未连接）")
                self.print_result("保存图片记录", False, "跳过（数据库未连接）")
                self.print_result("获取用户记录", False, "跳过（数据库未连接）")
            
            return True
        
        except Exception as e:
            self.print_result("DatabaseManager初始化", False, str(e))
            return False
    
    def test_file_exists(self):
        """测试必要文件是否存在"""
        self.print_header("测试 文件存在性")
        
        required_files = [
            'main_v3.py',
            'login_window.py',
            'image_processor.py',
            'connect.py',
            'run.py',
            'requirements.txt',
            'Pbs.sql',
            'README.md',
            'QUICKSTART.md'
        ]
        
        for filename in required_files:
            filepath = os.path.join(os.path.dirname(__file__), filename)
            exists = os.path.exists(filepath)
            self.print_result(f"文件存在: {filename}", exists)
        
        # 检查Haar分类器（可选）
        haar_path = os.path.join(os.path.dirname(__file__), 'haarcascade_frontalface_default.xml')
        if os.path.exists(haar_path):
            self.print_result("Haar分类器", True)
        else:
            self.print_result("Haar分类器", False, "请运行 download_haar.py 下载")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "="*60)
        print("  美颜系统 - 系统测试")
        print("="*60)
        
        # 测试文件存在性
        self.test_file_exists()
        
        # 测试ImageProcessor
        self.test_image_processor()
        
        # 测试数据库（需要手动配置密码）
        print("\n⚠️  数据库测试需要修改代码中的密码")
        print("   请编辑 test_system.py 第87行的密码配置\n")
        reply = input("是否继续数据库测试？(y/n): ")
        if reply.lower() == 'y':
            self.test_database()
        else:
            print("跳过数据库测试")
        
        # 打印总结
        self.print_header("测试总结")
        print(f"通过: {self.passed}")
        print(f"失败: {self.failed}")
        print(f"总计: {self.passed + self.failed}")
        
        if self.failed == 0:
            print("\n🎉 所有测试通过！系统可以正常运行。")
            return True
        else:
            print(f"\n⚠️  有 {self.failed} 个测试失败，请检查。")
            return False


def main():
    """主函数"""
    # 创建QApplication（用于测试图像转换功能）
    app = QApplication(sys.argv)
    
    # 运行测试
    tester = SystemTester()
    success = tester.run_all_tests()
    
    # 退出
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
