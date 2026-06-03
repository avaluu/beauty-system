#!/usr/bin/env python3
"""
数据库连接模块 - 管理MySQL数据库连接
"""

import pymysql
from pymysql import Error


class DatabaseManager:
    """数据库管理类"""
    
    def __init__(self, host='localhost', port=3306, user='root', 
                 password='', database='beauty_system'):
        """初始化数据库连接参数"""
        self.config = {
            'host': host,
            'port': port,
            'user': user,
            'password': password,
            'database': database,
            'charset': 'utf8mb4',
            'cursorclass': pymysql.cursors.DictCursor
        }
        self.connection = None
    
    def connect(self):
        """连接数据库"""
        try:
            self.connection = pymysql.connect(**self.config)
            print(f"✓ 数据库连接成功: {self.config['database']}")
            return True
        except Error as e:
            print(f"✗ 数据库连接失败: {e}")
            return False
    
    def disconnect(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            self.connection = None
            print("✓ 数据库连接已关闭")
    
    def execute_query(self, query, params=None, fetch=True):
        """执行SQL查询
        
        Args:
            query: SQL查询语句
            params: 查询参数
            fetch: 是否获取结果
        
        Returns:
            查询结果或受影响行数
        """
        if not self.connection:
            if not self.connect():
                return None
        
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                
                if fetch:
                    result = cursor.fetchall()
                else:
                    self.connection.commit()
                    result = cursor.rowcount
                
                return result
        except Error as e:
            print(f"✗ 查询执行失败: {e}")
            self.connection.rollback()
            return None
    
    # ==================== 用户管理 ====================
    
    def register_user(self, username, phone, password):
        """注册新用户
        
        Returns:
            (success, message, user_id)
        """
        # 检查用户名是否已存在
        check_query = "SELECT user_id FROM users WHERE username = %s"
        result = self.execute_query(check_query, (username,))
        
        if result and len(result) > 0:
            return False, "用户名已存在", None
        
        # 检查手机号是否已存在
        check_phone = "SELECT user_id FROM users WHERE phone = %s"
        result = self.execute_query(check_phone, (phone,))
        
        if result and len(result) > 0:
            return False, "手机号已注册", None
        
        # 插入新用户
        insert_query = """
            INSERT INTO users (username, phone, password)
            VALUES (%s, %s, %s)
        """
        result = self.execute_query(insert_query, (username, phone, password), fetch=False)
        
        if result and result > 0:
            # 获取新用户ID
            get_id_query = "SELECT LAST_INSERT_ID() as user_id"
            result = self.execute_query(get_id_query)
            user_id = result[0]['user_id'] if result else None
            return True, "注册成功", user_id
        else:
            return False, "注册失败", None
    
    def login_user(self, username, password):
        """用户登录
        
        Returns:
            (success, message, user_id)
        """
        query = """
            SELECT user_id, username, phone, password 
            FROM users 
            WHERE username = %s AND password = %s
        """
        result = self.execute_query(query, (username, password))
        
        if result and len(result) > 0:
            user = result[0]
            return True, f"登录成功，欢迎 {user['username']}!", user['user_id']
        else:
            return False, "用户名或密码错误", None
    
    def get_password(self, username, phone):
        """通过用户名和手机号找回密码
        
        Returns:
            (success, message, password)
        """
        query = """
            SELECT password 
            FROM users 
            WHERE username = %s AND phone = %s
        """
        result = self.execute_query(query, (username, phone))
        
        if result and len(result) > 0:
            return True, "密码找回成功", result[0]['password']
        else:
            return False, "用户名或手机号错误", None
    
    def update_password(self, username, old_password, new_password):
        """修改密码
        
        Returns:
            (success, message)
        """
        # 验证旧密码
        check_query = """
            SELECT user_id 
            FROM users 
            WHERE username = %s AND password = %s
        """
        result = self.execute_query(check_query, (username, old_password))
        
        if not result or len(result) == 0:
            return False, "原密码错误"
        
        # 更新密码
        update_query = """
            UPDATE users 
            SET password = %s 
            WHERE username = %s
        """
        result = self.execute_query(update_query, (new_password, username), fetch=False)
        
        if result and result > 0:
            return True, "密码修改成功"
        else:
            return False, "密码修改失败"
    
    # ==================== 图片记录管理 ====================
    
    def save_image_record(self, user_id, original_path, processed_path=None, beauty_functions=None):
        """保存图片处理记录
        
        Returns:
            (success, message, image_id)
        """
        query = """
            INSERT INTO image_records (user_id, original_path, processed_path, beauty_functions)
            VALUES (%s, %s, %s, %s)
        """
        result = self.execute_query(query, (user_id, original_path, processed_path, beauty_functions), fetch=False)
        
        if result and result > 0:
            # 获取新记录ID
            get_id_query = "SELECT LAST_INSERT_ID() as image_id"
            result = self.execute_query(get_id_query)
            image_id = result[0]['image_id'] if result else None
            return True, "记录保存成功", image_id
        else:
            return False, "记录保存失败", None
    
    def get_user_records(self, user_id, limit=50):
        """获取用户的处理记录
        
        Returns:
            记录列表
        """
        query = """
            SELECT * 
            FROM image_records 
            WHERE user_id = %s 
            ORDER BY created_at DESC 
            LIMIT %s
        """
        result = self.execute_query(query, (user_id, limit))
        return result if result else []
    
    def __del__(self):
        """析构函数 - 关闭数据库连接"""
        self.disconnect()


# 测试代码
if __name__ == "__main__":
    # 创建数据库管理器
    db = DatabaseManager(
        host='localhost',
        port=3306,
        user='root',
        password='your_password',  # 修改为你的密码
        database='beauty_system'
    )
    
    # 测试连接
    if db.connect():
        print("\n=== 测试用户注册 ===")
        success, msg, user_id = db.register_user('test2', '13800138001', '123456')
        print(f"结果: {msg}, user_id: {user_id}")
        
        print("\n=== 测试用户登录 ===")
        success, msg, user_id = db.login_user('test2', '123456')
        print(f"结果: {msg}, user_id: {user_id}")
        
        print("\n=== 测试密码找回 ===")
        success, msg, password = db.get_password('test2', '13800138001')
        print(f"结果: {msg}, password: {password}")
        
        print("\n=== 测试密码修改 ===")
        success, msg = db.update_password('test2', '123456', '654321')
        print(f"结果: {msg}")
        
        print("\n=== 测试保存图片记录 ===")
        success, msg, image_id = db.save_image_record(
            user_id=1,
            original_path='/path/to/original.jpg',
            processed_path='/path/to/processed.jpg',
            beauty_functions='{"dermabrasion": true, "whitening": 30}'
        )
        print(f"结果: {msg}, image_id: {image_id}")
        
        print("\n=== 测试获取用户记录 ===")
        records = db.get_user_records(user_id=1, limit=10)
        print(f"记录数: {len(records)}")
        for record in records[:3]:
            print(f"  - {record['image_id']}: {record['original_path']}")
        
        # 关闭连接
        db.disconnect()
