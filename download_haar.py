#!/usr/bin/env python3
"""
下载OpenCV Haar级联分类器文件
"""
import urllib.request
import os

def download_haar_cascade():
    """下载haarcascade_frontalface_default.xml"""
    url = "https://github.com/opencv/opencv/raw/master/data/haarcascades/haarcascade_frontalface_default.xml"
    filename = "haarcascade_frontalface_default.xml"
    
    # 检查文件是否已存在
    if os.path.exists(filename):
        print(f"✓ {filename} 已存在，跳过下载")
        return True
    
    try:
        print(f"正在下载 {filename}...")
        urllib.request.urlretrieve(url, filename)
        print(f"✓ 下载成功: {filename}")
        return True
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        return False

if __name__ == "__main__":
    # 切换到脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # 下载文件
    success = download_haar_cascade()
    
    if success:
        print("\n文件下载完成！")
    else:
        print("\n下载失败，请手动下载以下文件：")
        print("https://github.com/opencv/opencv/raw/master/data/haarcascades/haarcascade_frontalface_default.xml")
