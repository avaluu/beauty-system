# 美颜系统 (Beauty System)

基于PyQt5的图像美颜处理系统，提供人脸识别、皮肤识别、磨皮美白、滤镜等图像处理功能，并集成用户管理和数据库存储功能。

## 功能特性

### 核心美颜功能
- **人脸识别**：基于Haar级联分类器检测人脸区域
- **皮肤识别**：基于RGB颜色空间识别皮肤区域（向量化优化）
- **皮肤磨皮**：双边滤波+高斯模糊实现自然磨皮效果
- **美白算法**：支持皮肤区域美白和人脸区域美白（带边缘羽化）
- **图像滤镜**：木刻滤镜（黑白高对比度）、铅笔画滤镜（彩色素描）

### 用户系统
- 用户注册/登录
- 密码找回（用户名+手机号验证）
- 密码修改

### 数据库管理
- 存储用户信息
- 记录图片处理历史

## 技术栈

- **GUI框架**：PyQt5
- **图像处理**：OpenCV 4.x + NumPy
- **数据库**：MySQL + PyMySQL
- **开发语言**：Python 3.x

## 安装部署

### 1. 环境要求
- Python 3.8+
- MySQL 5.7+
- pip包管理器

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 数据库初始化
```bash
# 登录MySQL
mysql -u root -p

# 执行数据库脚本
source Pbs.sql

# 或使用命令行
mysql -u root -p < Pbs.sql
```

### 4. 配置数据库连接
编辑 `connect.py` 文件，修改数据库连接参数：
```python
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'your_password',
    'database': 'beauty_system',
    'charset': 'utf8mb4'
}
```

### 5. 下载Haar级联分类器
程序会自动下载 `haarcascade_frontalface_default.xml`，或手动下载：
```bash
# 从OpenCV GitHub仓库下载
wget https://github.com/opencv/opencv/raw/master/data/haarcascades/haarcascade_frontalface_default.xml
```

### 6. 运行程序
```bash
python main_v3.py
```

## 使用说明

### 1. 用户登录/注册
- 启动程序后，首先显示登录窗口
- 新用户需要先注册账号
- 忘记密码可通过"用户名+手机号"找回

### 2. 图像操作
- **打开图片**：文件菜单 -> 打开，或工具栏打开按钮
- **保存图片**：文件菜单 -> 保存，或工具栏保存按钮
- **恢复图片**：编辑菜单 -> 恢复，恢复原图

### 3. 美颜功能
- **人脸识别**：功能菜单 -> 人脸识别，标记人脸区域
- **皮肤识别**：功能菜单 -> 皮肤识别，标记皮肤区域
- **磨皮**：右侧控制面板调整"磨皮精细度"和"磨皮程度"滑动条
- **美白**：调整"皮肤美白"或"人脸美白"滑动条

### 4. 滤镜效果
- **木刻滤镜**：调整"木刻滤镜"滑动条
- **铅笔画**：调整"铅笔画"滑动条

### 5. 摄像头拍照
- 工具栏点击"拍照"按钮，捕获摄像头图像

## 项目结构

```
beauty_system/
├── main_v3.py                    # 程序入口，主窗口类
├── connect.py                     # 数据库连接模块
├── homePage2_ui.py              # 主页面UI设计
├── res.qrc                        # Qt资源文件
├── res_rc.py                      # 资源编译文件
├── Window.py                      # 窗口管理模块
├── haarcascade_frontalface_default.xml  # OpenCV级联分类器
├── Pbs.sql                        # 数据库初始化脚本
├── requirements.txt               # Python依赖列表
├── README.md                      # 项目说明文档
└── images/                        # 测试图片目录
```

## 性能优化

1. **向量化操作**：使用NumPy替代像素级循环，提升皮肤识别性能
2. **结果缓存**：皮肤蒙版计算结果缓存，避免重复计算
3. **防抖处理**：滑动条事件添加100ms延迟，减少频繁处理
4. **线程化处理**：耗时操作使用QThread避免界面卡顿

## 常见问题

### Q1: 程序启动报错"找不到haarcascade_frontalface_default.xml"
**A**: 程序会自动下载该文件，请确保网络连接正常。或手动下载并放到程序根目录。

### Q2: 数据库连接失败
**A**: 请检查：
1. MySQL服务是否启动
2. `connect.py`中的数据库配置是否正确
3. 数据库`beauty_system`是否已创建

### Q3: 皮肤识别很慢
**A**: 已使用NumPy向量化优化，如果图像尺寸过大（>2000x2000），建议先缩放再处理。

### Q4: 磨皮效果不自然
**A**: 调整"磨皮精细度"和"磨皮程度"两个参数，建议精细度3-5，程度2-4。

## 开发文档

### 核心类说明

#### ImageProcessor类
图像处理和美颜算法核心类，包含：
- `detect_face()`: 人脸识别
- `detect_skin()`: 皮肤识别
- `dermabrasion()`: 磨皮算法
- `whitening_skin()`: 皮肤美白
- `whitening_face()`: 人脸美白
- `woodcut()`: 木刻滤镜
- `pencil_color()`: 铅笔画滤镜

#### DatabaseManager类
数据库管理类，包含：
- `connect()`: 连接数据库
- `register_user()`: 注册用户
- `login_user()`: 用户登录
- `save_image_record()`: 保存图片记录

#### MainWindow类
主窗口UI类，包含：
- 菜单栏、工具栏、状态栏
- 图像显示区域
- 控制面板（滑动条、按钮）

## 许可证

本项目仅供学习和研究使用。

## 更新日志

### v1.0.0 (2026-06-03)
- 初始版本发布
- 实现核心美颜功能（人脸识别、皮肤识别、磨皮、美白）
- 实现滤镜功能（木刻、铅笔画）
- 实现用户系统和数据库集成
