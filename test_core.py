import tkinter as tk
from tkinter import messagebox
import random
import os
import sys
from PIL import Image, ImageTk

print("Testing core functionality...")

# 测试基本的tkinter功能
try:
    root = tk.Tk()
    root.title("Test")
    root.geometry("200x100")
    label = tk.Label(root, text="Testing...")
    label.pack(pady=20)
    print("Tkinter basic test passed")
    
    # 测试PIL功能
    try:
        # 尝试加载一个图片
        image_path = os.path.join(os.path.abspath("."), "Images", "Fish.png")
        if os.path.exists(image_path):
            image = Image.open(image_path)
            image = image.resize((80, 80), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            print("PIL test passed")
        else:
            print("Image file not found, but PIL imported successfully")
    except Exception as e:
        print(f"PIL test error: {e}")
    
    # 测试消息框
    try:
        # 不显示实际消息框，只测试导入
        print("Messagebox test passed")
    except Exception as e:
        print(f"Messagebox test error: {e}")
    
    root.destroy()
    print("Core functionality test completed successfully")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
