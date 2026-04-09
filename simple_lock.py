import tkinter as tk
from tkinter import messagebox
import random
import os
import sys
from PIL import Image, ImageTk

class SimpleLockScreen:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Lock Screen")
        self.root.geometry("800x600")
        self.root.configure(bg='#F0F8FF')
        
        # 状态
        self.locked = False
        
        # 创建锁定按钮
        self.lock_btn = tk.Button(
            root,
            text="Lock",
            font=("Arial", 12, "bold"),
            bg='orange',
            width=10,
            height=1,
            command=self.lock_screen
        )
        self.lock_btn.place(x=40, y=535)
        
        # 创建解锁按钮
        self.unlock_btn = tk.Button(
            root,
            text="Unlock",
            font=("Arial", 12, "bold"),
            bg='lightgreen',
            width=10,
            height=1,
            command=self.unlock_screen
        )
        self.unlock_btn.place(x=40, y=535)
        self.unlock_btn.place_forget()
        
        # 创建管理员按钮
        self.admin_btn = tk.Button(
            root,
            text="Admin",
            font=("Arial", 12, "bold"),
            bg='purple',
            width=10,
            height=1,
            command=self.admin_unlock
        )
        self.admin_btn.place(x=160, y=535)
        self.admin_btn.place_forget()
        
        # 管理员密码
        self.admin_password = "123456789"
        
        # 状态标签
        self.status_label = tk.Label(
            root,
            text="Status: Unlocked",
            font=("Arial", 14),
            bg='#F0F8FF'
        )
        self.status_label.place(x=280, y=540)
        
        # 绑定窗口大小变化事件
        self.root.bind('<Configure>', self.on_resize)
    
    def on_resize(self, event):
        """窗口大小变化事件"""
        if event.widget == self.root:
            window_height = self.root.winfo_height()
            if self.lock_btn.winfo_exists():
                self.lock_btn.place(x=40, y=window_height - 65)
            if self.unlock_btn.winfo_exists():
                self.unlock_btn.place(x=40, y=window_height - 65)
            if self.admin_btn.winfo_exists():
                self.admin_btn.place(x=160, y=window_height - 65)
            if self.status_label.winfo_exists():
                self.status_label.place(x=280, y=window_height - 60)
    
    def lock_screen(self):
        """锁定屏幕"""
        self.locked = True
        self.status_label.config(text="Status: Locked", fg='red')
        
        self.lock_btn.place_forget()
        # 进入全屏模式
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        # 放置解锁按钮和管理员按钮
        window_height = self.root.winfo_height()
        self.unlock_btn.place(x=40, y=window_height - 65)
        self.admin_btn.place(x=160, y=window_height - 65)
    
    def unlock_screen(self):
        """解锁屏幕"""
        self.locked = False
        self.status_label.config(text="Status: Unlocked", fg='black')
        
        # 恢复窗口
        self.root.attributes('-fullscreen', False)
        self.root.attributes('-topmost', False)
        self.root.geometry("800x600")
        
        self.unlock_btn.place_forget()
        self.admin_btn.place_forget()
        # 放置锁定按钮
        window_height = self.root.winfo_height()
        self.lock_btn.place(x=40, y=window_height - 65)
        
        messagebox.showinfo("Information", "Unlock successful")
    
    def admin_unlock(self):
        """管理员密码解锁"""
        # 创建密码输入窗口
        password_window = tk.Toplevel(self.root)
        password_window.title("Admin Unlock")
        password_window.geometry("300x150")
        password_window.resizable(False, False)
        password_window.attributes('-topmost', True)
        
        # 密码标签
        tk.Label(password_window, text="Enter Admin Password:", font=("Arial", 12)).pack(pady=10)
        
        # 密码输入框
        password_var = tk.StringVar()
        password_entry = tk.Entry(password_window, textvariable=password_var, show="*", font=("Arial", 12), width=20)
        password_entry.pack(pady=5)
        password_entry.focus_set()
        
        def check_password():
            """检查密码"""
            entered_password = password_var.get()
            if entered_password == self.admin_password:
                # 密码正确，解锁屏幕
                self.unlock_screen()
                password_window.destroy()
            else:
                messagebox.showerror("Error", "Invalid password")
        
        # 确认按钮
        tk.Button(password_window, text="OK", command=check_password, font=("Arial", 12), width=10).pack(pady=10)
        
        # 绑定回车键
        password_entry.bind('<Return>', lambda event: check_password())

if __name__ == "__main__":
    print("Starting SimpleLockScreen...")
    try:
        root = tk.Tk()
        app = SimpleLockScreen(root)
        print("App initialized, entering main loop...")
        root.mainloop()
        print("Main loop exited")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
