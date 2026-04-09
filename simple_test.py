import tkinter as tk
from tkinter import messagebox

# 创建一个简单的测试窗口
print("Creating simple test window...")
root = tk.Tk()
root.title("Simple Test")
root.geometry("400x300")
root.configure(bg='#F0F8FF')

# 添加一个标签
label = tk.Label(root, text="Test Window", font=("Arial", 16))
label.pack(pady=20)

# 添加一个按钮
def on_button_click():
    messagebox.showinfo("Info", "Button clicked!")

button = tk.Button(root, text="Click Me", command=on_button_click)
button.pack(pady=10)

print("Window created, entering main loop...")
root.mainloop()
print("Main loop exited")
