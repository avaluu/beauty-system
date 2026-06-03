#!/usr/bin/env python3
"""
登录窗口模块 - 提供用户登录、注册、密码找回功能
"""

import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QMessageBox, QFormLayout, QDialog)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon

from connect import DatabaseManager


class LoginWindow(QMainWindow):
    """登录窗口类"""
    
    def __init__(self, db_manager=None):
        super().__init__()
        self.db = db_manager if db_manager else DatabaseManager()
        self.current_user_id = None
        self.current_username = None
        self.init_ui()
    
    def init_ui(self):
        """初始化UI界面"""
        self.setWindowTitle('美颜系统 - 登录')
        self.setFixedSize(400, 500)
        
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(50, 50, 50, 50)
        
        # 标题
        title_label = QLabel('美颜系统')
        title_label.setFont(QFont('PingFang SC', 24, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet('color: #062E9A;')
        main_layout.addWidget(title_label)
        
        # 副标题
        subtitle_label = QLabel('图像处理与美颜工具')
        subtitle_label.setFont(QFont('PingFang SC', 12))
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setStyleSheet('color: #666666;')
        main_layout.addWidget(subtitle_label)
        
        main_layout.addSpacing(30)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        # 用户名输入
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('请输入用户名')
        self.username_input.setFixedHeight(40)
        self.username_input.setStyleSheet(self._get_input_style())
        form_layout.addRow('用户名:', self.username_input)
        
        # 密码输入
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('请输入密码')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(40)
        self.password_input.setStyleSheet(self._get_input_style())
        form_layout.addRow('密码:', self.password_input)
        
        main_layout.addLayout(form_layout)
        main_layout.addSpacing(20)
        
        # 按钮布局
        button_layout = QVBoxLayout()
        button_layout.setSpacing(10)
        
        # 登录按钮
        self.login_btn = QPushButton('登录')
        self.login_btn.setFixedHeight(45)
        self.login_btn.setStyleSheet(self._get_primary_button_style())
        self.login_btn.clicked.connect(self.handle_login)
        button_layout.addWidget(self.login_btn)
        
        # 注册按钮
        self.register_btn = QPushButton('注册新用户')
        self.register_btn.setFixedHeight(45)
        self.register_btn.setStyleSheet(self._get_secondary_button_style())
        self.register_btn.clicked.connect(self.open_register_dialog)
        button_layout.addWidget(self.register_btn)
        
        # 找回密码按钮
        self.forgot_btn = QPushButton('忘记密码？')
        self.forgot_btn.setFixedHeight(35)
        self.forgot_btn.setStyleSheet(self._get_link_button_style())
        self.forgot_btn.clicked.connect(self.open_forgot_password_dialog)
        button_layout.addWidget(self.forgot_btn)
        
        main_layout.addLayout(button_layout)
        main_layout.addStretch()
        
        # 状态栏
        self.statusBar().showMessage('准备登录...')
    
    def _get_input_style(self):
        """输入框样式"""
        return """
            QLineEdit {
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 10px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #062E9A;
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
                font-size: 16px;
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
                background-color: #F5F5F5;
                color: #062E9A;
                border: 2px solid #062E9A;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #E8E8E8;
            }
        """
    
    def _get_link_button_style(self):
        """链接按钮样式"""
        return """
            QPushButton {
                background-color: transparent;
                color: #062E9A;
                border: none;
                font-size: 12px;
            }
            QPushButton:hover {
                text-decoration: underline;
            }
        """
    
    def handle_login(self):
        """处理登录"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, '警告', '请输入用户名和密码！')
            return
        
        # 连接数据库
        if not self.db.connection:
            if not self.db.connect():
                QMessageBox.critical(self, '错误', '数据库连接失败！')
                return
        
        # 验证登录
        success, message, user_id = self.db.login_user(username, password)
        
        if success:
            self.current_user_id = user_id
            self.current_username = username
            self.statusBar().showMessage(f'登录成功，欢迎 {username}!')
            QMessageBox.information(self, '成功', message)
            
            # 打开主窗口
            self.open_main_window()
        else:
            QMessageBox.warning(self, '失败', message)
    
    def open_register_dialog(self):
        """打开注册对话框"""
        dialog = RegisterDialog(self, self.db)
        dialog.exec_()
    
    def open_forgot_password_dialog(self):
        """打开找回密码对话框"""
        dialog = ForgotPasswordDialog(self, self.db)
        dialog.exec_()
    
    def open_main_window(self):
        """打开主窗口"""
        from main_v3 import MainWindow  # 延迟导入避免循环导入
        
        self.main_window = MainWindow(
            db_manager=self.db,
            user_id=self.current_user_id,
            username=self.current_username
        )
        self.main_window.show()
        self.close()


class RegisterDialog(QDialog):
    """注册对话框"""
    
    def __init__(self, parent=None, db_manager=None):
        super().__init__(parent)
        self.db = db_manager
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle('注册新用户')
        self.setFixedSize(400, 350)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        title_label = QLabel('用户注册')
        title_label.setFont(QFont('PingFang SC', 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet('color: #062E9A;')
        main_layout.addWidget(title_label)
        
        main_layout.addSpacing(10)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        # 用户名
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('请输入用户名')
        self.username_input.setFixedHeight(35)
        form_layout.addRow('用户名:', self.username_input)
        
        # 手机号
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText('请输入手机号')
        self.phone_input.setFixedHeight(35)
        form_layout.addRow('手机号:', self.phone_input)
        
        # 密码
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('请输入密码')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(35)
        form_layout.addRow('密码:', self.password_input)
        
        # 确认密码
        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText('请再次输入密码')
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setFixedHeight(35)
        form_layout.addRow('确认密码:', self.confirm_input)
        
        main_layout.addLayout(form_layout)
        main_layout.addSpacing(15)
        
        # 按钮布局
        button_layout = QHBoxLayout()
        
        # 注册按钮
        register_btn = QPushButton('注册')
        register_btn.setFixedHeight(40)
        register_btn.setStyleSheet(LoginWindow()._get_primary_button_style())
        register_btn.clicked.connect(self.handle_register)
        button_layout.addWidget(register_btn)
        
        # 取消按钮
        cancel_btn = QPushButton('取消')
        cancel_btn.setFixedHeight(40)
        cancel_btn.setStyleSheet(LoginWindow()._get_secondary_button_style())
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        main_layout.addLayout(button_layout)
    
    def handle_register(self):
        """处理注册"""
        username = self.username_input.text().strip()
        phone = self.phone_input.text().strip()
        password = self.password_input.text().strip()
        confirm = self.confirm_input.text().strip()
        
        # 验证输入
        if not username or not phone or not password:
            QMessageBox.warning(self, '警告', '请填写所有字段！')
            return
        
        if password != confirm:
            QMessageBox.warning(self, '警告', '两次输入的密码不一致！')
            return
        
        if len(password) < 6:
            QMessageBox.warning(self, '警告', '密码长度至少6位！')
            return
        
        # 连接数据库
        if not self.db.connection:
            if not self.db.connect():
                QMessageBox.critical(self, '错误', '数据库连接失败！')
                return
        
        # 注册用户
        success, message, user_id = self.db.register_user(username, phone, password)
        
        if success:
            QMessageBox.information(self, '成功', message)
            self.accept()
        else:
            QMessageBox.warning(self, '失败', message)


class ForgotPasswordDialog(QDialog):
    """找回密码对话框"""
    
    def __init__(self, parent=None, db_manager=None):
        super().__init__(parent)
        self.db = db_manager
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle('找回密码')
        self.setFixedSize(400, 250)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        title_label = QLabel('找回密码')
        title_label.setFont(QFont('PingFang SC', 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet('color: #062E9A;')
        main_layout.addWidget(title_label)
        
        main_layout.addSpacing(10)
        
        # 提示信息
        hint_label = QLabel('请输入用户名和手机号验证身份')
        hint_label.setAlignment(Qt.AlignCenter)
        hint_label.setStyleSheet('color: #666666;')
        main_layout.addWidget(hint_label)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        # 用户名
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('请输入用户名')
        self.username_input.setFixedHeight(35)
        form_layout.addRow('用户名:', self.username_input)
        
        # 手机号
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText('请输入手机号')
        self.phone_input.setFixedHeight(35)
        form_layout.addRow('手机号:', self.phone_input)
        
        main_layout.addLayout(form_layout)
        main_layout.addSpacing(15)
        
        # 找回按钮
        retrieve_btn = QPushButton('找回密码')
        retrieve_btn.setFixedHeight(40)
        retrieve_btn.setStyleSheet(LoginWindow()._get_primary_button_style())
        retrieve_btn.clicked.connect(self.handle_retrieve)
        main_layout.addWidget(retrieve_btn)
    
    def handle_retrieve(self):
        """处理密码找回"""
        username = self.username_input.text().strip()
        phone = self.phone_input.text().strip()
        
        if not username or not phone:
            QMessageBox.warning(self, '警告', '请填写用户名和手机号！')
            return
        
        # 连接数据库
        if not self.db.connection:
            if not self.db.connect():
                QMessageBox.critical(self, '错误', '数据库连接失败！')
                return
        
        # 找回密码
        success, message, password = self.db.get_password(username, phone)
        
        if success:
            QMessageBox.information(self, '成功', f'您的密码是: {password}')
            self.accept()
        else:
            QMessageBox.warning(self, '失败', message)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())
