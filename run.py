#!/usr/bin/env python3
"""
美颜系统 - 程序入口
启动登录窗口，连接数据库
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtGui import QIcon

from login_window import LoginWindow
from connect import DatabaseManager


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setApplicationName('美颜系统')
    app.setApplicationDisplayName('美颜系统')
    
    # 设置应用程序图标（如果存在）
    icon_path = os.path.join(os.path.dirname(__file__), 'icon.png')
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    # 创建数据库管理器
    # 注意：请根据你的MySQL配置修改以下参数
    db_config = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': 'your_password',  # 修改为你的MySQL密码
        'database': 'beauty_system'
    }
    
    db_manager = DatabaseManager(**db_config)
    
    # 尝试连接数据库
    if not db_manager.connect():
        reply = QMessageBox.question(
            None,
            '数据库连接失败',
            '无法连接到数据库，是否继续以离线模式运行？\n\n'
            '（部分功能可能不可用）',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.No:
            return 1
    
    # 创建并显示登录窗口
    login_window = LoginWindow(db_manager)
    login_window.show()
    
    # 运行应用程序
    return app.exec_()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        print(f"程序运行错误: {e}")
        sys.exit(1)
    finally:
        # 清理资源
        pass
