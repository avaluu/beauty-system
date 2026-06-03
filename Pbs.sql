-- 美颜系统数据库初始化脚本
-- 数据库名: beauty_system
-- 创建时间: 2026-06-03

-- 创建数据库
CREATE DATABASE IF NOT EXISTS beauty_system
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE beauty_system;

-- 删除已存在的表（用于重新初始化）
DROP TABLE IF EXISTS image_records;
DROP TABLE IF EXISTS users;

-- 用户表
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    phone VARCHAR(20) NOT NULL UNIQUE COMMENT '手机号',
    password VARCHAR(255) NOT NULL COMMENT '密码（建议加密存储）',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username),
    INDEX idx_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户信息表';

-- 图片处理记录表
CREATE TABLE image_records (
    image_id INT AUTO_INCREMENT PRIMARY KEY COMMENT '图片ID',
    user_id INT NOT NULL COMMENT '用户ID',
    original_path VARCHAR(500) NOT NULL COMMENT '原图路径',
    processed_path VARCHAR(500) COMMENT '处理后图片路径',
    beauty_functions TEXT COMMENT '使用的美颜功能（JSON格式存储）',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='图片处理记录表';

-- 插入测试用户（密码: 123456）
-- 注意：实际生产环境应使用加密密码
INSERT INTO users (username, phone, password) VALUES
('test_user', '13800138000', '123456');

-- 查看表结构
-- DESC users;
-- DESC image_records;

-- 查看测试数据
-- SELECT * FROM users;
