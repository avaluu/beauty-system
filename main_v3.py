#!/usr/bin/env python3
"""
美颜系统主窗口 - PyQt5实现
包含菜单栏、工具栏、图像显示区、控制面板
"""

import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QSlider, QGroupBox, QFormLayout,
                             QFileDialog, QMessageBox, QScrollArea, QStatusBar,
                             QMenuBar, QToolBar, QAction, QComboBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap, QImage, QIcon, QFont

from image_processor import ImageProcessor
from connect import DatabaseManager


class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self, db_manager=None, user_id=None, username=None):
        super().__init__()
        self.db = db_manager if db_manager else DatabaseManager()
        self.user_id = user_id
        self.username = username
        self.processor = ImageProcessor()
        
        self.init_ui()
        self.bind_signals()
        self.update_status(f'欢迎使用美颜系统 - {username if username else "游客"}')
    
    def init_ui(self):
        """初始化UI界面"""
        self.setWindowTitle('美颜系统')
        self.setGeometry(100, 100, 1400, 900)
        
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局（水平）
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # ========== 左侧：图像显示区 ==========
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        # 图像显示标签
        self.image_label = QLabel('请打开一张图片')
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                background-color: #F5F5F5;
                font-size: 16px;
                color: #999999;
            }
        """)
        self.image_label.setMinimumSize(800, 600)
        
        # 滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.image_label)
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; }")
        
        left_layout.addWidget(scroll_area)
        main_layout.addWidget(left_widget, stretch=7)  # 70%宽度
        
        # ========== 右侧：控制面板 ==========
        right_widget = QWidget()
        right_widget.setFixedWidth(350)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setSpacing(15)
        right_layout.setContentsMargins(10, 10, 10, 10)
        
        # 标题
        title_label = QLabel('控制面板')
        title_label.setFont(QFont('PingFang SC', 16, QFont.Bold))
        title_label.setStyleSheet('color: #062E9A;')
        right_layout.addWidget(title_label)
        
        # 用户信息
        if self.username:
            user_label = QLabel(f'用户: {self.username}')
            user_label.setStyleSheet('color: #666666;')
            right_layout.addWidget(user_label)
        
        right_layout.addSpacing(10)
        
        # ========== 美颜控制组 ==========
        beauty_group = QGroupBox('美颜功能')
        beauty_layout = QFormLayout(beauty_group)
        beauty_layout.setSpacing(12)
        
        # 磨皮精细度
        self.slider_derm_fineness = QSlider(Qt.Horizontal)
        self.slider_derm_fineness.setRange(0, 10)
        self.slider_derm_fineness.setValue(3)
        self.label_derm_fineness = QLabel('3')
        derm_layout = QHBoxLayout()
        derm_layout.addWidget(self.slider_derm_fineness)
        derm_layout.addWidget(self.label_derm_fineness)
        beauty_layout.addRow('磨皮精细度:', derm_layout)
        
        # 磨皮程度
        self.slider_derm_intensity = QSlider(Qt.Horizontal)
        self.slider_derm_intensity.setRange(0, 10)
        self.slider_derm_intensity.setValue(2)
        self.label_derm_intensity = QLabel('2')
        derm2_layout = QHBoxLayout()
        derm2_layout.addWidget(self.slider_derm_intensity)
        derm2_layout.addWidget(self.label_derm_intensity)
        beauty_layout.addRow('磨皮程度:', derm2_layout)
        
        # 皮肤美白
        self.slider_skin_whitening = QSlider(Qt.Horizontal)
        self.slider_skin_whitening.setRange(0, 100)
        self.slider_skin_whitening.setValue(30)
        self.label_skin_whitening = QLabel('30')
        skin_layout = QHBoxLayout()
        skin_layout.addWidget(self.slider_skin_whitening)
        skin_layout.addWidget(self.label_skin_whitening)
        beauty_layout.addRow('皮肤美白:', skin_layout)
        
        # 人脸美白
        self.slider_face_whitening = QSlider(Qt.Horizontal)
        self.slider_face_whitening.setRange(0, 100)
        self.slider_face_whitening.setValue(30)
        self.label_face_whitening = QLabel('30')
        face_layout = QHBoxLayout()
        face_layout.addWidget(self.slider_face_whitening)
        face_layout.addWidget(self.label_face_whitening)
        beauty_layout.addRow('人脸美白:', face_layout)
        
        right_layout.addWidget(beauty_group)
        
        # ========== 滤镜控制组 ==========
        filter_group = QGroupBox('滤镜效果')
        filter_layout = QFormLayout(filter_group)
        filter_layout.setSpacing(12)
        
        # 木刻滤镜
        self.slider_woodcut = QSlider(Qt.Horizontal)
        self.slider_woodcut.setRange(0, 100)
        self.slider_woodcut.setValue(0)
        self.label_woodcut = QLabel('0')
        wood_layout = QHBoxLayout()
        wood_layout.addWidget(self.slider_woodcut)
        wood_layout.addWidget(self.label_woodcut)
        filter_layout.addRow('木刻滤镜:', wood_layout)
        
        # 铅笔画
        self.slider_pencil = QSlider(Qt.Horizontal)
        self.slider_pencil.setRange(0, 100)
        self.slider_pencil.setValue(0)
        self.label_pencil = QLabel('0')
        pencil_layout = QHBoxLayout()
        pencil_layout.addWidget(self.slider_pencil)
        pencil_layout.addWidget(self.label_pencil)
        filter_layout.addRow('铅笔画:', pencil_layout)
        
        right_layout.addWidget(filter_group)
        
        # ========== 功能按钮组 ==========
        button_group = QGroupBox('功能操作')
        button_layout = QVBoxLayout(button_group)
        button_layout.setSpacing(10)
        
        # 人脸识别按钮
        self.btn_detect_face = QPushButton('人脸识别')
        self.btn_detect_face.setFixedHeight(35)
        self.btn_detect_face.setStyleSheet(self._get_button_style())
        button_layout.addWidget(self.btn_detect_face)
        
        # 皮肤识别按钮
        self.btn_detect_skin = QPushButton('皮肤识别')
        self.btn_detect_skin.setFixedHeight(35)
        self.btn_detect_skin.setStyleSheet(self._get_button_style())
        button_layout.addWidget(self.btn_detect_skin)
        
        # 应用美颜按钮
        self.btn_apply_beauty = QPushButton('应用美颜')
        self.btn_apply_beauty.setFixedHeight(40)
        self.btn_apply_beauty.setStyleSheet(self._get_primary_button_style())
        button_layout.addWidget(self.btn_apply_beauty)
        
        # 恢复按钮
        self.btn_reset = QPushButton('恢复原图')
        self.btn_reset.setFixedHeight(35)
        self.btn_reset.setStyleSheet(self._get_secondary_button_style())
        button_layout.addWidget(self.btn_reset)
        
        right_layout.addWidget(button_group)
        right_layout.addStretch()
        
        main_layout.addWidget(right_widget, stretch=3)  # 30%宽度
        
        # 创建菜单栏和工具栏
        self.create_menu_bar()
        self.create_tool_bar()
        
        # 状态栏
        self.statusBar().showMessage('准备就绪')
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件')
        
        open_action = QAction('打开', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        save_action = QAction('保存', self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('退出', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu('编辑')
        
        reset_action = QAction('恢复', self)
        reset_action.setShortcut('Ctrl+R')
        reset_action.triggered.connect(self.reset_image)
        edit_menu.addAction(reset_action)
        
        # 功能菜单
        func_menu = menubar.addMenu('功能')
        
        face_action = QAction('人脸识别', self)
        face_action.triggered.connect(self.detect_face)
        func_menu.addAction(face_action)
        
        skin_action = QAction('皮肤识别', self)
        skin_action.triggered.connect(self.detect_skin)
        func_menu.addAction(skin_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu('帮助')
        
        about_action = QAction('关于', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_tool_bar(self):
        """创建工具栏"""
        toolbar = QToolBar('工具栏', self)
        self.addToolBar(Qt.TopToolBarArea, toolbar)
        
        # 打开文件
        open_action = QAction('打开', self)
        open_action.triggered.connect(self.open_file)
        toolbar.addAction(open_action)
        
        # 保存文件
        save_action = QAction('保存', self)
        save_action.triggered.connect(self.save_file)
        toolbar.addAction(save_action)
        
        toolbar.addSeparator()
        
        # 拍照（预留功能）
        camera_action = QAction('拍照', self)
        camera_action.triggered.connect(self.show_camera)
        toolbar.addAction(camera_action)
    
    def _get_button_style(self):
        """普通按钮样式"""
        return """
            QPushButton {
                background-color: #F5F5F5;
                border: 1px solid #CCCCCC;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #E8E8E8;
            }
        """
    
    def _get_primary_button_style(self):
        """主要按钮样式"""
        return """
            QPushButton {
                background-color: #062E9A;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #073AB5;
            }
            QPushButton:pressed {
                background-color: #084DCD;
            }
        """
    
    def _get_secondary_button_style(self):
        """次要按钮样式"""
        return """
            QPushButton {
                background-color: #FFFFFF;
                color: #062E9A;
                border: 2px solid #062E9A;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #F5F5F5;
            }
        """
    
    def bind_signals(self):
        """绑定信号槽"""
        # 滑动条值改变事件
        self.slider_derm_fineness.valueChanged.connect(
            lambda v: self.on_slider_changed('derm_fineness', v))
        self.slider_derm_intensity.valueChanged.connect(
            lambda v: self.on_slider_changed('derm_intensity', v))
        self.slider_skin_whitening.valueChanged.connect(
            lambda v: self.on_slider_changed('skin_whitening', v))
        self.slider_face_whitening.valueChanged.connect(
            lambda v: self.on_slider_changed('face_whitening', v))
        self.slider_woodcut.valueChanged.connect(
            lambda v: self.on_slider_changed('woodcut', v))
        self.slider_pencil.valueChanged.connect(
            lambda v: self.on_slider_changed('pencil', v))
        
        # 按钮点击事件
        self.btn_detect_face.clicked.connect(self.detect_face)
        self.btn_detect_skin.clicked.connect(self.detect_skin)
        self.btn_apply_beauty.clicked.connect(self.apply_beauty)
        self.btn_reset.clicked.connect(self.reset_image)
    
    def on_slider_changed(self, slider_name, value):
        """滑动条值改变事件处理（带防抖）"""
        # 更新标签显示
        label_map = {
            'derm_fineness': self.label_derm_fineness,
            'derm_intensity': self.label_derm_intensity,
            'skin_whitening': self.label_skin_whitening,
            'face_whitening': self.label_face_whitening,
            'woodcut': self.label_woodcut,
            'pencil': self.label_pencil
        }
        
        if slider_name in label_map:
            label_map[slider_name].setText(str(value))
        
        # 防抖处理：延迟100ms执行
        if hasattr(self, '_timer'):
            self._timer.stop()
        
        self._timer = QTimer()
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(lambda: self.apply_realtime_beauty(slider_name))
        self._timer.start(100)
    
    def apply_realtime_beauty(self, trigger_slider):
        """实时应用美颜效果"""
        if self.processor.raw_image is None:
            return
        
        # 重置到原图
        self.processor.reset_image()
        
        # 获取所有滑动条的值
        derm_fineness = self.slider_derm_fineness.value()
        derm_intensity = self.slider_derm_intensity.value()
        skin_whitening = self.slider_skin_whitening.value()
        face_whitening = self.slider_face_whitening.value()
        woodcut = self.slider_woodcut.value()
        pencil = self.slider_pencil.value()
        
        # 按顺序应用效果
        try:
            # 1. 皮肤识别（如果需要）
            if skin_whitening > 0 or derm_fineness > 0:
                if self.processor.imgskin is None:
                    self.processor.detect_skin()
            
            # 2. 磨皮
            if derm_fineness > 0 or derm_intensity > 0:
                self.processor.dermabrasion(derm_fineness, derm_intensity)
            
            # 3. 皮肤美白
            if skin_whitening > 0:
                self.processor.whitening_skin(skin_whitening)
            
            # 4. 人脸美白
            if face_whitening > 0:
                if self.processor.faces is None:
                    self.processor.detect_face()
                self.processor.whitening_face(face_whitening)
            
            # 5. 木刻滤镜
            if woodcut > 0:
                self.processor.woodcut(woodcut)
            
            # 6. 铅笔画
            if pencil > 0:
                self.processor.pencil_color(pencil)
            
            # 显示结果
            self.display_image(self.processor.current_img)
            self.update_status('实时预览已更新')
        
        except Exception as e:
            print(f"实时预览错误: {e}")
    
    def apply_beauty(self):
        """应用美颜（按钮点击）"""
        self.apply_realtime_beauty(None)
        self.update_status('美颜效果已应用')
    
    # ==================== 功能函数 ====================
    
    def open_file(self):
        """打开图片文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, '打开图片', '', 
            'Image Files (*.png *.jpg *.jpeg *.bmp *.gif)'
        )
        
        if file_path:
            if self.processor.load_image(file_path):
                self.display_image(self.processor.raw_image)
                self.update_status(f'已加载图片: {os.path.basename(file_path)}')
                
                # 保存记录到数据库
                if self.user_id:
                    self.db.save_image_record(self.user_id, file_path)
            else:
                QMessageBox.warning(self, '警告', '无法加载图片！')
    
    def save_file(self):
        """保存图片"""
        if self.processor.current_img is None:
            QMessageBox.warning(self, '警告', '没有图片可保存！')
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, '保存图片', '', 
            'JPEG (*.jpg *.jpeg);;PNG (*.png);;BMP (*.bmp)'
        )
        
        if file_path:
            try:
                cv2.imwrite(file_path, self.processor.current_img)
                self.update_status(f'图片已保存: {os.path.basename(file_path)}')
                QMessageBox.information(self, '成功', '图片保存成功！')
                
                # 更新数据库记录
                if self.user_id:
                    # 这里可以更新processed_path字段
                    pass
            except Exception as e:
                QMessageBox.critical(self, '错误', f'保存失败: {e}')
    
    def reset_image(self):
        """恢复原图"""
        if self.processor.reset_image():
            self.display_image(self.processor.raw_image)
            self.update_status('已恢复原图')
    
    def detect_face(self):
        """人脸识别"""
        if self.processor.raw_image is None:
            QMessageBox.warning(self, '警告', '请先打开一张图片！')
            return
        
        faces = self.processor.detect_face()
        
        if faces is not None and len(faces) > 0:
            # 在图像上标记人脸
            marked_img = self.processor.mark_face()
            self.display_image(marked_img)
            self.update_status(f'检测到 {len(faces)} 张人脸')
        else:
            QMessageBox.information(self, '提示', '未检测到人脸')
            self.update_status('未检测到人脸')
    
    def detect_skin(self):
        """皮肤识别"""
        if self.processor.raw_image is None:
            QMessageBox.warning(self, '警告', '请先打开一张图片！')
            return
        
        imgskin = self.processor.detect_skin()
        
        if imgskin is not None:
            # 创建皮肤区域可视化
            skin_vis = self.processor.raw_image.copy()
            skin_mask = (imgskin[:, :, 0] == 1)
            skin_vis[skin_mask] = [0, 0, 255]  # 红色标记皮肤区域
            
            self.display_image(skin_vis)
            self.update_status('皮肤区域已标记（红色）')
    
    def show_camera(self):
        """显示摄像头（预留功能）"""
        QMessageBox.information(self, '提示', '摄像头功能开发中...')
    
    def display_image(self, img):
        """显示图像到QLabel"""
        if img is None:
            return
        
        # 转换并显示
        pixmap = self.processor.cv2_to_qpixmap(img)
        
        if pixmap:
            # 缩放以适应标签大小
            scaled_pixmap = pixmap.scaled(
                self.image_label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
    
    def update_status(self, message):
        """更新状态栏"""
        self.statusBar().showMessage(message)
    
    def show_about(self):
        """显示关于对话框"""
        QMessageBox.about(self, '关于', 
            '美颜系统 v1.0\n\n'
            '基于PyQt5的图像美颜处理系统\n'
            '功能：人脸识别、皮肤识别、磨皮、美白、滤镜\n'
            '© 2026 美颜系统开发团队'
        )
    
    def resizeEvent(self, event):
        """窗口大小改变事件"""
        super().resizeEvent(event)
        # 重新显示图像以适应新大小
        if self.processor.current_img is not None:
            self.display_image(self.processor.current_img)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
