---
name: 美颜系统实现计划
overview: 基于PyQt5实现完整美颜系统，包含核心美颜算法（人脸/皮肤识别、磨皮、美白、滤镜）和数据库功能（用户注册登录、图片记录）
design:
  styleKeywords:
    - 简洁
    - 实用
    - 清晰
    - 功能性
  fontSystem:
    fontFamily: PingFang SC
    heading:
      size: 16px
      weight: 600
    subheading:
      size: 14px
      weight: 500
    body:
      size: 12px
      weight: 400
  colorSystem:
    primary:
      - "#062E9A"
      - "#073AB5"
      - "#084DCD"
    background:
      - "#F5F5F5"
      - "#FFFFFF"
    text:
      - "#000000"
      - "#333333"
    functional:
      - "#4CAF50"
      - "#F44336"
      - "#2196F3"
todos:
  - id: init-project
    content: 创建项目目录结构、requirements.txt、README.md和Pbs.sql数据库脚本
    status: completed
  - id: download-haar
    content: 下载OpenCV Haar级联分类器文件(haarcascade_frontalface_default.xml)
    status: completed
    dependencies:
      - init-project
  - id: impl-image-processor
    content: 实现ImageProcessor类：人脸识别、皮肤识别(向量化优化)、图像显示辅助函数
    status: completed
    dependencies:
      - init-project
  - id: impl-beauty-algo
    content: 实现美颜算法：磨皮(双边滤波+高斯模糊)、皮肤美白(LUT)、人脸美白(边缘羽化)
    status: completed
    dependencies:
      - impl-image-processor
  - id: impl-filters
    content: 实现滤镜与辅助功能：木刻滤镜、铅笔画滤镜、文件IO、摄像头拍照
    status: completed
    dependencies:
      - impl-image-processor
  - id: build-gui
    content: 构建PyQt5主窗口UI：菜单栏、工具栏、图像显示区、控制面板
    status: completed
    dependencies:
      - impl-beauty-algo
      - impl-filters
  - id: bind-signals
    content: 绑定信号槽：按钮点击事件、滑动条值改变事件、实时预览功能
    status: completed
    dependencies:
      - build-gui
  - id: impl-user-system
    content: 实现用户管理模块：注册、登录、密码找回/修改、登录窗口UI
    status: completed
    dependencies:
      - init-project
  - id: integrate-database
    content: 集成数据库功能：连接管理、用户数据存取、图片处理记录存储
    status: completed
    dependencies:
      - impl-user-system
  - id: test-integrate
    content: 系统测试与集成：功能测试、性能优化、异常处理完善
    status: completed
    dependencies:
      - bind-signals
      - integrate-database
---

## 产品概述

基于PyQt5的图像美颜处理系统，提供人脸检测、皮肤识别、磨皮美白、滤镜等图像处理功能，并集成用户管理和数据库存储功能。

## 核心功能

- **图像预处理**：打开/保存图片、图像恢复、显示原图/灰度图/直方图
- **人脸与皮肤检测**：基于Haar级联分类器的人脸检测、基于RGB颜色空间的皮肤区域识别
- **美颜算法**：皮肤磨皮（双边滤波+高斯模糊）、皮肤美白（基于LUT）、人脸美白（带边缘羽化）
- **图像滤镜**：木刻滤镜（黑白高对比度）、铅笔画滤镜（彩色素描效果）
- **用户系统**：用户注册/登录/密码找回/密码修改
- **数据库管理**：存储用户信息和使用记录

## 技术栈选择

- **GUI框架**：PyQt5（用户明确选择）
- **图像处理**：OpenCV 4.x + NumPy
- **数据库**：MySQL + PyMySQL
- **开发语言**：Python 3.x

## 实现方案

### 系统架构

采用MVC架构模式 + PyQt5信号槽机制：

- **View层**：PyQt5 UI界面（主窗口、登录窗口、注册窗口）
- **Controller层**：业务逻辑处理（图像处理、用户管理）
- **Model层**：数据模型（图像数据、用户数据、数据库）

### 核心模块设计

#### 1. 主程序入口 (main_v3.py)

- 应用程序初始化
- 数据库连接配置
- 主窗口启动

#### 2. 图像处理模块 (ImageProcessor类)

**人脸识别**：

- 使用`cv2.CascadeClassifier`加载Haar级联分类器
- 灰度图像上执行检测，降低计算复杂度
- 参数：scaleFactor=1.3, minNeighbors=5

**皮肤识别优化**：

- 原文档使用双重for循环，性能极差
- 优化方案：使用NumPy向量化操作
- 条件判断：RGB阈值 + 颜色差判断

**磨皮算法**：

- 双边滤波：`cv2.bilateralFilter(img, d, sigmaColor, sigmaSpace)`
- 高斯模糊：`cv2.GaussianBlur(temp2, (ksize, ksize), 0)`
- 图像混合：加权混合原图和滤波结果

**美白算法**：

- 使用查找表(LUT)避免重复计算
- 基于皮肤蒙版的选择性美白
- 人脸区域美白的边缘羽化处理

**滤镜算法**：

- 木刻滤镜：阈值二值化
- 铅笔画：调用`cv2.pencilSketch()`

#### 3. 用户管理模块 (UserManager类)

- 用户注册、登录、密码验证
- 密码找回（用户名+手机号验证）
- 密码修改功能

#### 4. 数据库管理模块 (DatabaseManager类)

- 基于Pbs.sql的表结构
- 用户表：user_id, username, phone, password
- 图片记录表：image_id, user_id, original_path, processed_path, beauty_functions
- 使用PyMySQL进行CRUD操作

### 性能优化策略

1. **向量化操作**：用NumPy替代像素级循环
2. **结果缓存**：皮肤蒙版(self.imgskin)计算后缓存
3. **防抖处理**：滑动条事件添加100ms延迟
4. **线程化处理**：耗时操作使用QThread避免界面卡顿

### 目录结构

```
/Users/baochaolizi/CodeBuddy/0603/
├── main_v3.py                    # [NEW] 程序入口，主窗口类
├── connect.py                     # [NEW] 数据库连接模块
├── homePage2_ui.py              # [NEW] 主页面UI设计
├── res.qrc                        # [NEW] Qt资源文件
├── res_rc.py                      # [NEW] 资源编译文件
├── Window.py                      # [NEW] 窗口管理模块
├── haarcascade_frontalface_default.xml  # [DOWNLOAD] OpenCV级联分类器
├── Pbs.sql                        # [NEW] 数据库初始化脚本
├── requirements.txt               # [NEW] Python依赖列表
├── README.md                      # [NEW] 项目说明文档
└── images/                        # [NEW] 测试图片目录
```

### 关键代码结构

```python
# 图像处理核心类
class ImageProcessor:
    def __init__(self):
        self.raw_image = None      # 原始图像
        self.current_img = None    # 当前处理图像
        self.gray_image = None     # 灰度图像
        self.imgskin = None        # 皮肤蒙版
        self.faces = None          # 人脸检测结果
    
    def detect_face(self):
        """人脸识别"""
        
    def detect_skin(self):
        """皮肤识别（向量化优化）"""
        
    def dermabrasion(self, value1, value2):
        """皮肤磨皮"""
        
    def whitening_skin(self, value):
        """皮肤美白"""
        
    def whitening_face(self, value):
        """人脸美白"""
        
    def woodcut(self):
        """木刻滤镜"""
        
    def pencil_color(self):
        """铅笔画滤镜"""
```

## 实施注意事项

1. 需要从OpenCV官方仓库下载`haarcascade_frontalface_default.xml`
2. 需要用户提前创建MySQL数据库并提供连接参数
3. 原文档中的像素级循环会导致严重性能问题，必须使用NumPy向量化操作优化
4. 所有文件操作、数据库操作、图像处理操作都需要添加异常处理

## 设计风格

采用简洁实用风格，面向功能性的图像处理工具。界面布局清晰，操作直观。

## 界面架构

### 1. 登录/注册窗口

- 使用QVBoxLayout垂直布局
- QLineEdit用于用户名、密码、手机号输入
- QPushButton用于登录、注册、找回密码
- QLabel用于标题和提示信息
- 简洁的白色背景，蓝色主题色

### 2. 主窗口 (MainWindow)

**菜单栏**：

- 文件：打开、保存、退出
- 编辑：恢复
- 功能：人脸识别、皮肤识别
- 帮助：关于

**工具栏**：

- 快速访问：打开文件、保存文件、拍照

**中央部件**：

- **图像显示区**（左侧，约70%宽度）
- QLabel用于图像显示
- QScrollArea支持大图滚动

- **控制面板**（右侧，约30%宽度）
- 美颜控制组（QGroupBox）
    - 磨皮精细度：QSlider
    - 磨皮程度：QSlider
    - 美白程度：QSlider
    - 人脸美白：QSlider
- 滤镜控制组（QGroupBox）
    - 木刻滤镜：QSlider
    - 铅笔画：QSlider
- 功能按钮组（QPushButton）

**状态栏**：

- 显示图像信息（尺寸、路径）
- 显示处理状态

## 交互设计

- 滑动条实时预览，添加防抖机制（100ms延迟）
- 图像显示自动缩放适应显示区域，保持宽高比
- 使用QProgressDialog显示处理进度
- 状态栏显示当前操作信息

## Agent Extensions

### SubAgent

- **code-explorer**
- Purpose: 探索代码库结构，确认项目文件组织方式
- Expected outcome: 了解现有代码结构（尽管当前工作区为空），为新建项目提供最佳实践参考