# 美颜系统 - 快速开始指南

## ⚡ 快速开始

### 1. 安装依赖

```bash
cd /Users/baochaolizi/CodeBuddy/0603
pip install -r requirements.txt
```

### 2. 初始化数据库

登录MySQL并创建数据库：

```bash
mysql -u root -p
```

在MySQL命令行中执行：

```sql
source /Users/baochaolizi/CodeBuddy/0603/Pbs.sql
```

或直接执行：

```bash
mysql -u root -p < /Users/baochaolizi/CodeBuddy/0603/Pbs.sql
```

### 3. 配置数据库连接

编辑 `run.py` 文件，修改第23行的数据库密码：

```python
db_config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'your_password',  # ← 修改这里！
    'database': 'beauty_system'
}
```

### 4. 下载Haar级联分类器（人脸检测所需）

**方法1：使用提供的下载脚本**

```bash
cd /Users/baochaolizi/CodeBuddy/0603
python3 download_haar.py
```

**方法2：手动下载**

```bash
cd /Users/baochaolizi/CodeBuddy/0603
curl -L -o haarcascade_frontalface_default.xml \
  "https://github.com/opencv/opencv/raw/master/data/haarcascades/haarcascade_frontalface_default.xml"
```

**方法3：从本地OpenCV复制**

如果你已经安装了OpenCV，可以这样找到文件：

```bash
python3 -c "import cv2; import os; print(os.path.dirname(cv2.__file__))"
```

然后复制：

```bash
cp $(python3 -c "import cv2; import os; print(os.path.join(os.path.dirname(cv2.__file__), 'data/haarcascade_frontalface_default.xml'))") .
```

### 5. 运行程序

```bash
cd /Users/baochaolizi/CodeBuddy/0603
python3 run.py
```

## 🎯 使用流程

1. **启动程序** → 显示登录窗口
2. **注册/登录** → 使用用户名密码登录
3. **打开图片** → 点击"打开"按钮或拖拽图片
4. **应用美颜** → 调整右侧控制面板的滑动条
   - 磨皮精细度 + 磨皮程度 → 皮肤磨皮
   - 皮肤美白 → 皮肤区域美白
   - 人脸美白 → 人脸区域美白（需先检测人脸）
   - 木刻滤镜 → 黑白高对比度效果
   - 铅笔画 → 彩色素描效果
5. **保存图片** → 点击"保存"按钮

## 📝 测试账号

数据库初始化时会创建一个测试账号：

- 用户名: `test_user`
- 手机号: `13800138000`
- 密码: `123456`

你也可以注册新账号。

## ❓ 常见问题

### Q1: 提示"无法加载人脸检测分类器"

**A**: 缺少 `haarcascade_frontalface_default.xml` 文件，请参考步骤4下载该文件。

### Q2: 提示"数据库连接失败"

**A**: 请检查：
1. MySQL服务是否启动
2. `run.py`中的数据库密码是否正确
3. 数据库`beauty_system`是否已创建

### Q3: 程序卡顿或崩溃

**A**: 可能是图片过大导致内存不足，建议：
1. 使用较小尺寸的图片（<2000x2000）
2. 关闭其他占用内存的程序

### Q4: 皮肤识别很慢

**A**: 虽然已经使用NumPy向量化优化，但如果图片过大仍可能较慢。建议先缩小图片再处理。

## 🔧 开发模式（离线运行）

如果不想配置数据库，可以修改 `run.py` 让它以离线模式运行：

1. 打开 `run.py`
2. 找到第30-40行的数据库连接部分
3. 将 `return 1` 改为 `return 0`，这样即使数据库连接失败也会继续运行

注意：离线模式下无法使用用户登录和图片记录功能。

## 📚 项目结构

```
/Users/baochaolizi/CodeBuddy/0603/
├── run.py                          # 程序入口
├── main_v3.py                      # 主窗口UI
├── login_window.py                 # 登录/注册窗口
├── image_processor.py              # 图像处理和美颜算法
├── connect.py                      # 数据库连接管理
├── download_haar.py               # Haar分类器下载脚本
├── haarcascade_frontalface_default.xml  # 人脸检测模型（需下载）
├── Pbs.sql                        # 数据库初始化脚本
├── requirements.txt               # Python依赖
├── README.md                      # 项目说明
├── QUICKSTART.md                  # 本文件
└── images/                        # 测试图片目录
```

## 🎨 功能列表

- ✅ 人脸识别（Haar级联分类器）
- ✅ 皮肤识别（RGB颜色空间，向量化优化）
- ✅ 皮肤磨皮（双边滤波 + 高斯模糊）
- ✅ 皮肤美白（基于LUT）
- ✅ 人脸美白（带边缘羽化）
- ✅ 木刻滤镜（黑白高对比度）
- ✅ 铅笔画滤镜（彩色素描）
- ✅ 用户注册/登录
- ✅ 密码找回（用户名+手机号）
- ✅ 图片处理记录（数据库）
- ⏳ 摄像头拍照（开发中）

## 🚀 性能优化

- ✅ 使用NumPy向量化操作替代像素级循环
- ✅ 滑动条防抖处理（100ms延迟）
- ✅ 查找表(LUT)优化美白算法
- ⏳ 耗时操作使用QThread（待实现）

## 📞 支持

如有问题，请检查：
1. `README.md` - 详细文档
2. `QUICKSTART.md` - 本文件
3. 代码注释 - 每个函数都有详细注释

---

**祝使用愉快！** 🎉
