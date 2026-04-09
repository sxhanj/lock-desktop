import tkinter as tk

# 测试tkinter是否正常工作
print("Testing tkinter...")
try:
    root = tk.Tk()
    root.title("Test")
    root.geometry("200x100")
    label = tk.Label(root, text="Tkinter works!")
    label.pack(pady=20)
    print("Tkinter initialized successfully")
    # 不进入主循环，直接退出
    root.destroy()
    print("Test completed successfully")
except Exception as e:
    print(f"Error: {e}")
