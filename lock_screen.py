"""
海洋水族馆锁屏程序 - Python 版本
功能：包含管理员密码管理系统的完整锁屏应用
"""

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import random
import os
import sys
import json
import hashlib
import ctypes
import ctypes.wintypes
from PIL import Image, ImageTk

# Windows API 常量
WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_SYSKEYDOWN = 0x0104
VK_TAB = 0x09
VK_MENU = 0x12  # Alt 键
VK_CONTROL = 0x11
VK_ESCAPE = 0x1B
VK_LWIN = 0x5B
VK_RWIN = 0x5C


class LockScreenApp:
    """海洋水族馆锁屏应用程序主类"""
    
    def __init__(self, root):
        """初始化应用程序"""
        self.root = root
        self.root.title("Ocean Aquarium Lock Screen")
        self.root.geometry("1000x700")
        self.root.configure(bg='#F0F8FF')
        
        # 设置窗口属性
        self.root.resizable(True, True)
        self.root.attributes('-topmost', True)
        
        # 动物列表
        self.animals = [
            "Fish", "Dolphin", "Whale", "Turtle",
            "Octopus", "Jellyfish", "Crab", "Lobster",
            "Starfish", "Seahorse", "Coral", "Shell"
        ]
        
        # 全局状态变量
        self.click_sequence = []
        self.locked = False
        self.lock_sequence = []
        self.showing_messagebox = False
        self.buttons = []
        self.positions = []
        
        # 管理员密码相关
        self.config_dir = self.get_config_dir()
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.admin_password_hash = None
        self.is_first_run = True
        
        # 键盘钩子相关
        self.keyboard_hook = None
        self.keyboard_func = None
        
        # 加载或初始化配置
        self.load_or_create_config()
        
        # 创建状态标签
        self.status_label = tk.Label(
            root,
            text="Status: Unlocked",
            font=("Arial", 14),
            bg='#F0F8FF',
            width=25,
            height=1,
            anchor='center'
        )
        
        # 创建锁定按钮
        self.lock_btn = tk.Button(
            root,
            text="Lock",
            font=("Arial", 12, "bold"),
            bg='orange',
            width=12,
            height=1,
            command=self.lock_screen
        )
        
        # 创建解锁按钮（初始隐藏）
        self.unlock_btn = tk.Button(
            root,
            text="Unlock",
            font=("Arial", 12, "bold"),
            bg='lightgreen',
            width=12,
            height=1,
            command=self.unlock_screen
        )
        
        # 创建管理员按钮（初始隐藏）
        self.admin_btn = tk.Button(
            root,
            text="Admin",
            font=("Arial", 12, "bold"),
            bg='#D3D3D3',
            width=12,
            height=1,
            command=self.show_admin_dialog
        )
        
        # 添加控件到窗口
        self.status_label.place(x=160, y=640)
        self.lock_btn.place(x=40, y=640)
        
        # 初始隐藏 Unlock 和 Admin 按钮
        self.unlock_btn.place_forget()
        self.admin_btn.place_forget()
        
        # 创建动物按钮
        self.create_animal_buttons()
        
        # 绑定窗口大小变化事件
        self.root.bind('<Configure>', self.on_resize)
        
        # 键盘事件绑定
        self.root.bind('<Key>', self.on_key_down)
        
        # 鼠标事件绑定
        self.root.bind('<Button-1>', self.on_mouse_down)
        
        # 创建定时器用于保持窗口置顶和全屏 (50ms)
        self.keep_topmost_timer()
        
        # 创建洗牌定时器 (8 秒 = 8000ms)
        self.shuffle_timer_id = None
        self.start_shuffle_timer()
        
        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def get_config_dir(self):
        """获取配置目录路径"""
        if sys.platform == 'win32':
            # Windows: 使用 APPDATA 目录
            appdata = os.getenv('APPDATA', '')
            if appdata:
                config_dir = os.path.join(appdata, 'LockScreen')
            else:
                # 回退到当前目录
                config_dir = os.path.join(os.path.expanduser('~'), 'LockScreen')
        else:
            # Linux/Mac: 使用家目录
            config_dir = os.path.join(os.path.expanduser('~'), '.lockscreen')
        
        # 确保目录存在
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
        
        return config_dir
    
    def get_resource_path(self, relative_path):
        """获取资源文件的绝对路径"""
        if hasattr(sys, '_MEIPASS'):
            # PyInstaller 打包后的路径
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.join(os.path.abspath("."), relative_path)
    
    def load_or_create_config(self):
        """加载或创建配置文件"""
        if os.path.exists(self.config_file):
            # 配置文件存在，加载
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.admin_password_hash = config.get('admin_password_hash')
                    self.is_first_run = config.get('is_first_run', False)
            except Exception as e:
                print(f"加载配置文件失败：{e}")
                self.admin_password_hash = None
                self.is_first_run = True
        else:
            # 配置文件不存在，首次运行
            self.admin_password_hash = None
            self.is_first_run = True
        
        # 如果是首次运行，显示设置对话框
        if self.is_first_run:
            self.show_first_run_dialog()
    
    def save_config(self):
        """保存配置文件"""
        try:
            config = {
                'admin_password_hash': self.admin_password_hash,
                'is_first_run': False
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"保存配置失败：{e}")
    
    def hash_password(self, password):
        """使用 SHA-256 哈希密码"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    def verify_password(self, password):
        """验证密码"""
        if not self.admin_password_hash:
            return False
        return self.hash_password(password) == self.admin_password_hash
    
    def show_first_run_dialog(self):
        """显示首次运行设置对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("首次运行设置")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # 标题
        title_label = tk.Label(
            dialog,
            text="欢迎使用海洋水族馆锁屏！",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=20)
        
        # 提示
        hint_label = tk.Label(
            dialog,
            text="请设置管理员密码（至少 4 位）：",
            font=("Arial", 10)
        )
        hint_label.pack(pady=5)
        
        # 密码输入框
        password_frame = tk.Frame(dialog)
        password_frame.pack(pady=10)
        
        tk.Label(password_frame, text="密码：").grid(row=0, column=0, padx=5, pady=5)
        password_entry = tk.Entry(password_frame, show="•", width=30)
        password_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # 确认密码输入框
        confirm_frame = tk.Frame(dialog)
        confirm_frame.pack(pady=10)
        
        tk.Label(confirm_frame, text="确认密码：").grid(row=0, column=0, padx=5, pady=5)
        confirm_entry = tk.Entry(confirm_frame, show="•", width=30)
        confirm_entry.grid(row=0, column=1, padx=5, pady=5)
        
        def on_submit():
            password = password_entry.get()
            confirm_password = confirm_entry.get()
            
            # 验证密码
            if len(password) < 4:
                messagebox.showerror("Error", "密码至少需要 4 位", parent=dialog)
                return
            
            if password != confirm_password:
                messagebox.showerror("Error", "两次输入的密码不一致", parent=dialog)
                return
            
            # 保存密码
            self.admin_password_hash = self.hash_password(password)
            self.is_first_run = False
            self.save_config()
            
            messagebox.showinfo("Success", "设置成功！", parent=dialog)
            dialog.destroy()
        
        # 确定按钮
        submit_btn = tk.Button(
            dialog,
            text="确定",
            font=("Arial", 12, "bold"),
            command=on_submit
        )
        submit_btn.pack(pady=20)
        
        # 禁止关闭对话框
        dialog.protocol("WM_DELETE_WINDOW", lambda: None)
    
    def show_admin_dialog(self):
        """显示管理员选项对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("管理员选项")
        dialog.geometry("300x200")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # 标题
        title_label = tk.Label(
            dialog,
            text="请选择操作",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=20)
        
        # 按钮框架
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=10)
        
        def on_unlock():
            dialog.destroy()
            self.show_password_unlock_dialog()
        
        def on_change_password():
            dialog.destroy()
            self.show_change_password_dialog()
        
        # 密码解锁按钮
        unlock_btn = tk.Button(
            btn_frame,
            text="🔓 密码解锁",
            font=("Arial", 12),
            width=15,
            height=2,
            command=on_unlock
        )
        unlock_btn.grid(row=0, column=0, padx=10, pady=10)
        
        # 修改密码按钮
        change_btn = tk.Button(
            btn_frame,
            text="✏️ 修改密码",
            font=("Arial", 12),
            width=15,
            height=2,
            command=on_change_password
        )
        change_btn.grid(row=0, column=1, padx=10, pady=10)
        
        # 取消按钮
        cancel_btn = tk.Button(
            dialog,
            text="取消",
            font=("Arial", 10),
            command=dialog.destroy
        )
        cancel_btn.pack(pady=10)
    
    def show_password_unlock_dialog(self):
        """显示密码解锁对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("密码解锁")
        dialog.geometry("350x150")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # 提示
        tk.Label(
            dialog,
            text="请输入管理员密码：",
            font=("Arial", 12)
        ).pack(pady=15)
        
        # 密码输入框
        password_entry = tk.Entry(dialog, show="•", width=30)
        password_entry.pack(pady=10)
        
        def on_submit():
            password = password_entry.get()
            
            if self.verify_password(password):
                # 密码正确，解锁
                self.locked = False
                self.status_label.config(text="Status: Unlocked", fg='black')
                self.stop_shuffle_timer()
                self.stop_lock()
                self.click_sequence = []
                for btn in self.buttons:
                    btn.config(bg='SystemButtonFace')
                
                self.unlock_btn.place_forget()
                self.admin_btn.place_forget()
                self.lock_btn.place(x=40, y=640)
                
                dialog.destroy()
                messagebox.showinfo("Information", "Unlock successful")
            else:
                # 密码错误
                messagebox.showerror("Error", "密码错误", parent=dialog)
                password_entry.delete(0, tk.END)
        
        # 确定按钮
        submit_btn = tk.Button(
            dialog,
            text="确定",
            font=("Arial", 12, "bold"),
            command=on_submit
        )
        submit_btn.pack(pady=10)
    
    def show_change_password_dialog(self):
        """显示修改密码对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("修改管理员密码")
        dialog.geometry("350x250")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # 原密码输入框
        old_frame = tk.Frame(dialog)
        old_frame.pack(pady=10)
        
        tk.Label(old_frame, text="原密码：", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        old_password_entry = tk.Entry(old_frame, show="•", width=25)
        old_password_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # 新密码输入框
        new_frame = tk.Frame(dialog)
        new_frame.pack(pady=10)
        
        tk.Label(new_frame, text="新密码：", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        new_password_entry = tk.Entry(new_frame, show="•", width=25)
        new_password_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # 确认新密码输入框
        confirm_frame = tk.Frame(dialog)
        confirm_frame.pack(pady=10)
        
        tk.Label(confirm_frame, text="确认新密码：", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        confirm_password_entry = tk.Entry(confirm_frame, show="•", width=25)
        confirm_password_entry.grid(row=0, column=1, padx=5, pady=5)
        
        def on_submit():
            old_password = old_password_entry.get()
            new_password = new_password_entry.get()
            confirm_password = confirm_password_entry.get()
            
            # 验证原密码
            if not self.verify_password(old_password):
                messagebox.showerror("Error", "原密码错误", parent=dialog)
                return
            
            # 验证新密码
            if len(new_password) < 4:
                messagebox.showerror("Error", "新密码至少需要 4 位", parent=dialog)
                return
            
            if new_password != confirm_password:
                messagebox.showerror("Error", "两次输入的新密码不一致", parent=dialog)
                return
            
            # 更新密码
            self.admin_password_hash = self.hash_password(new_password)
            self.save_config()
            
            messagebox.showinfo("Success", "密码修改成功！", parent=dialog)
            dialog.destroy()
        
        # 确定按钮
        submit_btn = tk.Button(
            dialog,
            text="确定",
            font=("Arial", 12, "bold"),
            command=on_submit
        )
        submit_btn.pack(pady=15)
    
    def create_animal_buttons(self):
        """创建 12 个动物按钮"""
        for i, animal in enumerate(self.animals):
            btn = tk.Button(
                self.root,
                text="",
                width=10,
                height=5,
                relief=tk.RAISED,
                bd=2,
                command=lambda idx=i: self.on_animal_click(idx)
            )
            
            # 加载图片
            try:
                image_path = self.get_resource_path(f"Images/{animal}.png")
                if os.path.exists(image_path):
                    image = Image.open(image_path)
                    # 先不设置固定大小，等布局确定后再调整
                    photo = ImageTk.PhotoImage(image)
                    btn.config(image=photo)
                    btn.image = photo  # 保持引用防止垃圾回收
                    btn.image_original = image  # 保存原始图片用于后续调整
                else:
                    btn.config(text=animal, font=("Arial", 10))
            except Exception:
                btn.config(text=animal, font=("Arial", 10))
            
            self.buttons.append(btn)
        
        # 初始布局更新
        self.update_button_layout()
    
    def update_button_layout(self):
        """更新所有控件的布局"""
        window_width = self.root.winfo_width()
        window_height = self.root.winfo_height()
        
        margin = 40
        columns = 4
        rows = 3
        
        available_width = window_width - (margin * 2)
        available_height = window_height - 100 - (margin * 2)
        
        button_width = int((available_width - (columns - 1) * 20) / columns)
        button_height = int((available_height - (rows - 1) * 20) / rows)
        
        if button_width < 100:
            button_width = 100
        if button_height < 100:
            button_height = 100
        
        total_button_width = columns * button_width + (columns - 1) * 20
        total_button_height = rows * button_height + (rows - 1) * 20
        start_x = (window_width - total_button_width) / 2
        start_y = (window_height - 100 - total_button_height) / 2
        
        # 计算并存储所有位置
        self.positions = []
        for i in range(len(self.buttons)):
            row = i // columns
            col = i % columns
            x = start_x + col * (button_width + 20)
            y = start_y + row * (button_height + 20)
            self.positions.append({
                'x': x, 'y': y,
                'width': button_width, 'height': button_height
            })
            
            # 更新按钮位置和大小
            btn = self.buttons[i]
            btn.place(
                x=int(x), y=int(y),
                width=button_width, height=button_height
            )
            
            # 调整图片大小以平铺在按钮上
            if hasattr(btn, 'image_original') and btn.image_original:
                try:
                    # 减去边框和内边距，计算图片实际可用空间
                    img_width = button_width - 10  # 减去边框
                    img_height = button_height - 10
                    # 调整图片大小
                    resized_img = btn.image_original.resize((img_width, img_height), Image.Resampling.LANCZOS)
                    new_photo = ImageTk.PhotoImage(resized_img)
                    btn.config(image=new_photo)
                    btn.image = new_photo  # 保持引用
                except Exception:
                    pass  # 如果调整失败，保持原样
        
        # 更新底部控件位置
        lock_y = window_height - 60
        
        if self.locked:
            # 锁定状态：显示 Unlock 和 Admin 按钮
            unlock_x = margin
            admin_x = unlock_x + 120 + 10  # Unlock 宽度 + 间距
            status_x = admin_x + 120 + 20  # Admin 宽度 + 间距
            
            self.unlock_btn.place(x=unlock_x, y=lock_y)
            self.admin_btn.place(x=admin_x, y=lock_y)
            self.status_label.place(x=status_x, y=window_height - 55)
        else:
            # 未锁定状态：只显示 Lock 按钮
            status_x = margin + 120 + 20
            self.lock_btn.place(x=margin, y=lock_y)
            self.status_label.place(x=status_x, y=window_height - 55)
    
    def on_animal_click(self, index):
        """处理动物按钮点击事件"""
        self.click_sequence.append(index)
        
        if not self.locked:
            # 未锁定状态：浅蓝色背景
            self.buttons[index].config(bg='#ADD8E6')  # LightBlue
        else:
            # 已锁定状态：浅绿色背景
            self.buttons[index].config(bg='#90EE90')  # LightGreen
    
    def lock_screen(self):
        """执行锁定操作"""
        if len(self.click_sequence) == 0:
            messagebox.showinfo(
                "Information",
                "Please select at least one ocean animal"
            )
            return
        
        # 保存锁定序列
        self.lock_sequence = self.click_sequence.copy()
        self.locked = True
        
        # 更新 UI 状态
        self.status_label.config(text="Status: Locked", fg='red')
        
        # 清空点击序列和按钮颜色
        self.click_sequence = []
        for btn in self.buttons:
            btn.config(bg='SystemButtonFace')
        
        # 切换按钮可见性
        self.lock_btn.place_forget()
        self.update_button_layout()  # 显示 Unlock 和 Admin 按钮
        
        # 执行锁定窗口设置
        self.start_lock()
    
    def unlock_screen(self):
        """执行解锁操作"""
        if not self.locked:
            return
        
        if self.click_sequence != self.lock_sequence:
            self.showing_messagebox = True
            messagebox.showerror(
                "Error",
                "Unlock failed, please try again"
            )
            self.showing_messagebox = False
            
            # 重置状态
            self.click_sequence = []
            for btn in self.buttons:
                btn.config(bg='SystemButtonFace')
        else:
            # 解锁成功
            self.locked = False
            self.status_label.config(text="Status: Unlocked", fg='black')
            
            # 停止洗牌定时器
            self.stop_shuffle_timer()
            
            # 恢复窗口
            self.stop_lock()
            
            # 重置状态
            self.click_sequence = []
            for btn in self.buttons:
                btn.config(bg='SystemButtonFace')
            
            # 切换按钮可见性
            self.update_button_layout()  # 显示 Lock 按钮
            
            messagebox.showinfo("Information", "Unlock successful")
    
    def start_lock(self):
        """开始锁定：设置窗口为全屏模式"""
        try:
            # 安装键盘钩子以拦截系统键
            self.install_keyboard_hook()
        except Exception as e:
            print(f"键盘钩子安装失败：{e}")
            # 即使钩子安装失败，也要继续锁定
        
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.overrideredirect(True)
        self.root.title("")
        self.root.focus_force()
        self.root.lift()
    
    def stop_lock(self):
        """停止锁定：恢复窗口正常状态并卸载键盘钩子"""
        try:
            # 卸载键盘钩子
            self.uninstall_keyboard_hook()
        except Exception as e:
            print(f"键盘钩子卸载失败：{e}")
        
        self.root.overrideredirect(False)
        self.root.title("Ocean Aquarium Lock Screen")
        self.root.attributes('-fullscreen', False)
        self.root.attributes('-topmost', False)
        self.root.geometry("1000x700")
        self.center_window()
    
    def center_window(self):
        """将窗口居中显示"""
        self.root.update_idletasks()
        width = 1000
        height = 700
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def start_shuffle_timer(self):
        """启动洗牌定时器 (8 秒间隔)"""
        self.shuffle_buttons()
        self.shuffle_timer_id = self.root.after(8000, self.start_shuffle_timer)
    
    def stop_shuffle_timer(self):
        """停止洗牌定时器"""
        if self.shuffle_timer_id:
            self.root.after_cancel(self.shuffle_timer_id)
            self.shuffle_timer_id = None
    
    def shuffle_buttons(self):
        """随机打乱按钮位置 (仅在锁定状态下执行)"""
        if (self.locked and 
            len(self.positions) == len(self.buttons)):
            # 复制位置列表并随机打乱
            shuffled_positions = self.positions.copy()
            random.shuffle(shuffled_positions)
            
            # 应用新的位置到按钮
            for i, btn in enumerate(self.buttons):
                pos = shuffled_positions[i]
                btn.place(
                    x=int(pos['x']), y=int(pos['y']),
                    width=pos['width'], height=pos['height']
                )
    
    def keep_topmost_timer(self):
        """保持窗口置顶的定时器 (50ms 间隔)"""
        if self.locked and not self.showing_messagebox:
            if not self.root.attributes('-fullscreen'):
                self.root.attributes('-fullscreen', True)
            self.root.attributes('-topmost', True)
            self.root.lift()
            self.root.focus_force()
        
        # 继续定时器
        self.root.after(50, self.keep_topmost_timer)
    
    def on_resize(self, event):
        """窗口大小变化事件处理"""
        if event.widget == self.root:
            self.update_button_layout()
    
    def on_key_down(self, event):
        """键盘按下事件处理 (锁定时拦截所有按键，包括系统键)"""
        if self.locked and not self.showing_messagebox:
            # 拦截所有按键，包括 Alt+Tab, Alt+F4, Win 键等系统键
            return 'break'
    
    def on_mouse_down(self, event):
        """鼠标按下事件处理"""
        if self.locked and not self.showing_messagebox:
            self.root.focus_force()
            self.root.lift()
    
    def low_level_keyboard_handler(self, nCode, wParam, lParam):
        """低级键盘钩子处理函数"""
        if nCode >= 0 and self.locked and not self.showing_messagebox:
            # 拦截所有按键
            return 1  # 阻止按键消息传递
        return ctypes.windll.user32.CallNextHookEx(self.keyboard_hook, nCode, wParam, lParam)
    
    def install_keyboard_hook(self):
        """安装低级键盘钩子"""
        # 定义钩子函数类型
        HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_int, ctypes.wintypes.WPARAM, ctypes.wintypes.LPARAM)
        self.keyboard_func = HOOKPROC(self.low_level_keyboard_handler)
        
        # 安装钩子
        self.keyboard_hook = ctypes.windll.user32.SetWindowsHookExW(
            WH_KEYBOARD_LL,
            self.keyboard_func,
            ctypes.windll.kernel32.GetModuleHandleW(None),
            0
        )
    
    def uninstall_keyboard_hook(self):
        """卸载键盘钩子"""
        if self.keyboard_hook:
            ctypes.windll.user32.UnhookWindowsHookEx(self.keyboard_hook)
            self.keyboard_hook = None
    
    def on_closing(self):
        """窗口关闭事件处理"""
        if self.locked:
            return
        # 卸载键盘钩子
        self.uninstall_keyboard_hook()
        self.root.destroy()


def main():
    """主函数"""
    root = tk.Tk()
    app = LockScreenApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
