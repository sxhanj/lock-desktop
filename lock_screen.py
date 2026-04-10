"""
海洋水族馆锁屏程序 - Python 版本
严格按照 Spec 实现
"""

import tkinter as tk
from tkinter import messagebox
import random
import os
import sys
import json
import hashlib
import ctypes
import ctypes.wintypes as wintypes
from PIL import Image, ImageTk

# Windows API 常量用于键盘钩子
WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_SYSKEYDOWN = 0x0104
VK_TAB = 0x09
VK_ESCAPE = 0x1B
VK_MENU = 0x12  # Alt 键
VK_F4 = 0x73
VK_LWIN = 0x5B
VK_RWIN = 0x5C


class LockScreenApp:
    """海洋水族馆锁屏应用程序主类"""
    
    def __init__(self, root):
        """初始化应用程序 - 严格按照 Spec 1.1 主窗口属性"""
        self.root = root
        self.root.title("海洋水族馆锁屏")  # Spec 1.1: 标题
        self.root.geometry("1000x700")  # Spec 1.1: 初始大小 1000x700
        self.root.configure(bg='#F0F8FF')  # Spec 1.1: 背景颜色 AliceBlue
        
        # Spec 1.1: 窗口属性设置
        self.root.resizable(True, True)  # Sizable
        self.root.attributes('-topmost', True)  # TopMost=true
        
        # Spec 1.2: 动物列表（12种）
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
        
        # 管理员密码相关 (Spec 4)
        self.config_dir = self.get_config_dir()
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.admin_password_hash = None
        self.is_first_run = True
        
        # 键盘钩子相关 (用于拦截 Alt+Tab 等系统键)
        self.keyboard_hook = None
        self.hook_proc = None
        
        # 加载或初始化配置
        self.load_or_create_config()
        
        # Spec 1.3: 创建状态标签 (宽度200, 高度30)
        self.status_label = tk.Label(
            root,
            text="状态：未锁定",  # 中文
            font=("微软雅黑", 14),  # 微软雅黑 14号
            bg='#F0F8FF',
            width=25,  # 约200像素
            height=1,  # 30像素
            anchor='center'
        )
        
        # Spec 1.3: 创建锁定按钮 (100x30, 橙色背景, 微软雅黑 12号粗体)
        self.lock_btn = tk.Button(
            root,
            text="锁定",  # 中文
            font=("微软雅黑", 12, "bold"),
            bg='orange',  # 橙色背景
            width=12,  # 约100像素
            height=1,  # 30像素
            command=self.lock_screen
        )
        
        # Spec 1.3: 创建解锁按钮 (100x30, 浅绿色背景) - 初始隐藏
        self.unlock_btn = tk.Button(
            root,
            text="解锁",  # 中文
            font=("微软雅黑", 12, "bold"),
            bg='lightgreen',  # 浅绿色背景
            width=12,
            height=1,
            command=self.unlock_screen
        )
        
        # Spec 1.3: 创建管理员按钮 (100x30, 灰色背景) - 初始隐藏
        self.admin_btn = tk.Button(
            root,
            text="管理员",  # 中文
            font=("微软雅黑", 12, "bold"),
            bg='#D3D3D3',  # 灰色背景
            width=12,
            height=1,
            command=self.show_admin_dialog
        )
        
        # 初始化显示状态
        self.status_label.place(x=160, y=640)
        self.lock_btn.place(x=40, y=640)
        self.unlock_btn.place_forget()  # 初始隐藏
        self.admin_btn.place_forget()   # 初始隐藏
        
        # 创建动物按钮 (Spec 1.2)
        self.create_animal_buttons()
        
        # 绑定窗口大小变化事件 (Spec 9.1)
        self.root.bind('<Configure>', self.on_resize)
        
        # 键盘事件绑定 (Spec 7.1)
        self.root.bind('<Key>', self.on_key_down)
        
        # 鼠标事件绑定 (Spec 7.2)
        self.root.bind('<Button-1>', self.on_mouse_down)
        
        # Spec 6.1: 保持置顶定时器 (50ms间隔)
        self.keep_topmost_timer_id = None
        self.start_keep_topmost_timer()
        
        # Spec 6.2: 洗牌定时器 (8秒间隔 = 8000ms)
        self.shuffle_timer_id = None
        self.start_shuffle_timer()
        
        # 绑定关闭事件 (Spec 8.1)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def get_config_dir(self):
        """获取配置目录路径 (Spec 4.1)"""
        if sys.platform == 'win32':
            appdata = os.getenv('APPDATA', '')
            if appdata:
                config_dir = os.path.join(appdata, 'LockScreen')
            else:
                config_dir = os.path.join(os.path.expanduser('~'), 'LockScreen')
        else:
            config_dir = os.path.join(os.path.expanduser('~'), '.lockscreen')
        
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
        
        return config_dir
    
    def get_resource_path(self, relative_path):
        """获取资源文件路径 (Spec 2.3)"""
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.join(os.path.abspath("."), relative_path)
    
    def load_or_create_config(self):
        """加载或创建配置 (Spec 4.2)"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.admin_password_hash = config.get('admin_password_hash')
                    self.is_first_run = config.get('is_first_run', False)
            except Exception as e:
                print(f"加载配置失败：{e}")
                self.admin_password_hash = None
                self.is_first_run = True
        else:
            self.admin_password_hash = None
            self.is_first_run = True
        
        if self.is_first_run:
            self.show_first_run_dialog()
    
    def save_config(self):
        """保存配置"""
        try:
            config = {
                'admin_password_hash': self.admin_password_hash,
                'is_first_run': False
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败：{e}")  # 中文
    
    def hash_password(self, password):
        """SHA-256 哈希密码 (Spec 4.1)"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    def verify_password(self, password):
        """验证密码"""
        if not self.admin_password_hash:
            return False
        return self.hash_password(password) == self.admin_password_hash
    
    def show_first_run_dialog(self):
        """首次运行设置对话框 (Spec 4.2)"""
        dialog = tk.Toplevel(self.root)
        dialog.title("首次运行设置")  # 中文
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        dialog.configure(bg='#F5F5F5')  # 浅灰色背景
        
        tk.Label(dialog, text="欢迎使用海洋水族馆锁屏！", font=("微软雅黑", 16, "bold"), bg='#F5F5F5', fg='#2E8B57').pack(pady=20)  # 中文
        tk.Label(dialog, text="请设置管理员密码（至少 4 位）：", font=("微软雅黑", 11), bg='#F5F5F5').pack(pady=5)  # 中文
        
        password_frame = tk.Frame(dialog, bg='#F5F5F5')
        password_frame.pack(pady=10)
        tk.Label(password_frame, text="密码：", font=("微软雅黑", 10), bg='#F5F5F5').grid(row=0, column=0, padx=5, pady=5)  # 中文
        password_entry = tk.Entry(password_frame, show="•", width=30, font=("微软雅黑", 10))
        password_entry.grid(row=0, column=1, padx=5, pady=5)
        
        confirm_frame = tk.Frame(dialog, bg='#F5F5F5')
        confirm_frame.pack(pady=10)
        tk.Label(confirm_frame, text="确认密码：", font=("微软雅黑", 10), bg='#F5F5F5').grid(row=0, column=0, padx=5, pady=5)  # 中文
        confirm_entry = tk.Entry(confirm_frame, show="•", width=30, font=("微软雅黑", 10))
        confirm_entry.grid(row=0, column=1, padx=5, pady=5)
        
        def on_submit():
            password = password_entry.get()
            confirm_password = confirm_entry.get()
            
            if len(password) < 4:
                messagebox.showerror("错误", "密码至少需要 4 位", parent=dialog)  # 中文
                return
            
            if password != confirm_password:
                messagebox.showerror("错误", "两次输入的密码不一致", parent=dialog)  # 中文
                return
            
            self.admin_password_hash = self.hash_password(password)
            self.is_first_run = False
            self.save_config()
            
            messagebox.showinfo("成功", "设置成功！", parent=dialog)  # 中文
            dialog.destroy()
        
        tk.Button(dialog, text="确 定", font=("微软雅黑", 11, "bold"), bg='#4CAF50', fg='white', width=12, command=on_submit).pack(pady=20)  # 中文
        dialog.protocol("WM_DELETE_WINDOW", lambda: None)
    
    def show_admin_dialog(self):
        """管理员选项对话框 (Spec 4.3/4.4)"""
        dialog = tk.Toplevel(self.root)
        dialog.title("管理员选项")  # 中文
        dialog.geometry("350x200")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        dialog.configure(bg='#F5F5F5')  # 浅灰色背景
        
        tk.Label(dialog, text="请选择操作", font=("微软雅黑", 14, "bold"), bg='#F5F5F5', fg='#333333').pack(pady=15)  # 中文
        
        btn_frame = tk.Frame(dialog, bg='#F5F5F5')
        btn_frame.pack(pady=10)
        
        def on_unlock():
            dialog.destroy()
            self.show_password_unlock_dialog()
        
        def on_change():
            dialog.destroy()
            self.show_change_password_dialog()
        
        tk.Button(btn_frame, text="🔓 密码解锁", font=("微软雅黑", 11), width=12, height=2, bg='#2196F3', fg='white', command=on_unlock).grid(row=0, column=0, padx=10, pady=10)  # 中文
        tk.Button(btn_frame, text="✏️ 修改密码", font=("微软雅黑", 11), width=12, height=2, bg='#FF9800', fg='white', command=on_change).grid(row=0, column=1, padx=10, pady=10)  # 中文
        
        tk.Button(dialog, text="取 消", font=("微软雅黑", 10), width=10, command=dialog.destroy).pack(pady=10)  # 中文
    
    def show_password_unlock_dialog(self):
        """密码解锁对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("密码解锁")  # 中文
        dialog.geometry("380x160")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        dialog.configure(bg='#F5F5F5')  # 浅灰色背景
        
        tk.Label(dialog, text="请输入管理员密码：", font=("微软雅黑", 12), bg='#F5F5F5').pack(pady=15)  # 中文
        password_entry = tk.Entry(dialog, show="•", width=30, font=("微软雅黑", 11))
        password_entry.pack(pady=8)
        
        def on_submit():
            if self.verify_password(password_entry.get()):
                self.do_unlock()
                dialog.destroy()
                messagebox.showinfo("信息", "解锁成功")  # 中文
            else:
                messagebox.showerror("错误", "密码错误", parent=dialog)  # 中文
                password_entry.delete(0, tk.END)
        
        tk.Button(dialog, text="确 定", font=("微软雅黑", 11, "bold"), bg='#4CAF50', fg='white', width=12, command=on_submit).pack(pady=15)  # 中文
    
    def show_change_password_dialog(self):
        """修改密码对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("修改管理员密码")  # 中文
        dialog.geometry("400x250")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        dialog.configure(bg='#F5F5F5')  # 浅灰色背景
        
        old_frame = tk.Frame(dialog, bg='#F5F5F5')
        old_frame.pack(pady=10)
        tk.Label(old_frame, text="原密码：", font=("微软雅黑", 10), bg='#F5F5F5').grid(row=0, column=0, padx=5)  # 中文
        old_pwd = tk.Entry(old_frame, show="•", width=25, font=("微软雅黑", 10))
        old_pwd.grid(row=0, column=1, padx=5)
        
        new_frame = tk.Frame(dialog, bg='#F5F5F5')
        new_frame.pack(pady=10)
        tk.Label(new_frame, text="新密码：", font=("微软雅黑", 10), bg='#F5F5F5').grid(row=0, column=0, padx=5)  # 中文
        new_pwd = tk.Entry(new_frame, show="•", width=25, font=("微软雅黑", 10))
        new_pwd.grid(row=0, column=1, padx=5)
        
        conf_frame = tk.Frame(dialog, bg='#F5F5F5')
        conf_frame.pack(pady=10)
        tk.Label(conf_frame, text="确认新密码：", font=("微软雅黑", 10), bg='#F5F5F5').grid(row=0, column=0, padx=5)  # 中文
        conf_pwd = tk.Entry(conf_frame, show="•", width=25, font=("微软雅黑", 10))
        conf_pwd.grid(row=0, column=1, padx=5)
        
        def on_submit():
            if not self.verify_password(old_pwd.get()):
                messagebox.showerror("错误", "原密码错误", parent=dialog)  # 中文
                return
            if len(new_pwd.get()) < 4:
                messagebox.showerror("错误", "新密码至少需要 4 位", parent=dialog)  # 中文
                return
            if new_pwd.get() != conf_pwd.get():
                messagebox.showerror("错误", "两次新密码不一致", parent=dialog)  # 中文
                return
            
            self.admin_password_hash = self.hash_password(new_pwd.get())
            self.save_config()
            messagebox.showinfo("成功", "密码修改成功！", parent=dialog)  # 中文
            dialog.destroy()
        
        tk.Button(dialog, text="确 定", font=("微软雅黑", 11, "bold"), bg='#4CAF50', fg='white', width=12, command=on_submit).pack(pady=15)  # 中文
    
    def create_animal_buttons(self):
        """创建12个动物按钮 (Spec 1.2)"""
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
            
            # 图片加载 (Spec 2.1/2.2)
            try:
                image_path = self.get_resource_path(f"Images/{animal}.png")
                if os.path.exists(image_path):
                    image = Image.open(image_path)
                    photo = ImageTk.PhotoImage(image)
                    btn.config(image=photo)
                    btn.image = photo
                    btn.image_original = image  # 用于后续调整大小
                else:
                    btn.config(text=animal, font=("Arial", 10))
            except Exception:
                btn.config(text=animal, font=("Arial", 10))
            
            self.buttons.append(btn)
        
        # 初始布局
        self.update_button_layout()
    
    def update_button_layout(self):
        """更新按钮布局 (Spec 9.2 算法)"""
        window_width = self.root.winfo_width()
        window_height = self.root.winfo_height()
        
        if window_width < 100 or window_height < 100:
            return  # 防止初始化时尺寸为0
        
        # Spec 9.2: 布局参数
        margin = 40  # 左右边距 40px
        columns = 4
        rows = 3
        
        available_width = window_width - (margin * 2)
        available_height = window_height - 100 - (margin * 2)  # 底部留100px给控制栏
        
        button_width = int((available_width - (columns - 1) * 20) / columns)
        button_height = int((available_height - (rows - 1) * 20) / rows)
        
        # 最小尺寸限制 (Spec 1.2: 100x100)
        if button_width < 100:
            button_width = 100
        if button_height < 100:
            button_height = 100
        
        # 计算网格起始位置使居中
        total_button_width = columns * button_width + (columns - 1) * 20
        total_button_height = rows * button_height + (rows - 1) * 20
        start_x = (window_width - total_button_width) // 2
        start_y = (window_height - 100 - total_button_height) // 2
        
        # 更新动物按钮位置和图片
        self.positions = []
        for i in range(len(self.buttons)):
            row = i // columns
            col = i % columns
            x = start_x + col * (button_width + 20)
            y = start_y + row * (button_height + 20)
            self.positions.append({'x': x, 'y': y, 'width': button_width, 'height': button_height})
            
            btn = self.buttons[i]
            btn.place(x=x, y=y, width=button_width, height=button_height)
            
            # 调整图片平铺 (Spec 2.2: Stretch)
            if hasattr(btn, 'image_original') and btn.image_original:
                try:
                    img_w = max(10, button_width - 16)  # 减去边框
                    img_h = max(10, button_height - 16)
                    resized = btn.image_original.resize((img_w, img_h), Image.Resampling.LANCZOS)
                    btn.image = ImageTk.PhotoImage(resized)
                    btn.config(image=btn.image)
                except:
                    pass
        
        # Spec 1.3: 更新底部控制栏位置 (高度30px区域)
        control_y = window_height - 65  # 控制栏Y位置
        
        if self.locked:
            # 锁定状态: Unlock + Admin + Status
            unlock_x = margin  # 40
            admin_x = unlock_x + 120 + 10  # 150 (100+10+40? 不对，按Spec: 100+10=110)
            status_x = admin_x + 120 + 20  # 230
            
            self.unlock_btn.place(x=unlock_x, y=control_y)
            self.admin_btn.place(x=admin_x, y=control_y)
            self.status_label.place(x=status_x, y=control_y + 5)
        else:
            # 未锁定状态: Lock + Status
            lock_x = margin  # 40
            status_x = lock_x + 120 + 20  # 160
            
            self.lock_btn.place(x=lock_x, y=control_y)
            self.status_label.place(x=status_x, y=control_y + 5)
    
    def on_animal_click(self, index):
        """动物按钮点击事件 (Spec 3.2)"""
        self.click_sequence.append(index)
        
        if not self.locked:
            self.buttons[index].config(bg='#ADD8E6')  # LightBlue
        else:
            self.buttons[index].config(bg='#90EE90')  # LightGreen
    
    def lock_screen(self):
        """执行锁定操作 (Spec 3.3)"""
        if len(self.click_sequence) == 0:
            messagebox.showinfo("提示", "请选择至少一个海洋动物")  # 中文
            return
        
        # 保存序列并锁定
        self.lock_sequence = self.click_sequence.copy()
        self.locked = True
        self.status_label.config(text="状态：已锁定", fg='red')  # 中文
        
        # 清空点击序列和颜色
        self.click_sequence = []
        for btn in self.buttons:
            btn.config(bg='SystemButtonFace')
        
        # 切换按钮可见性
        self.lock_btn.place_forget()
        self.update_button_layout()  # 会自动放置unlock和admin按钮
        
        # 执行锁定 (Spec 5.1)
        self.start_lock()
    
    def unlock_screen(self):
        """执行解锁操作 (Spec 3.4)"""
        if not self.locked:
            return
        
        if self.click_sequence != self.lock_sequence:
            self.showing_messagebox = True
            messagebox.showerror("错误", "解锁失败，请重试")  # 中文
            self.showing_messagebox = False
            self.click_sequence = []
            for btn in self.buttons:
                btn.config(bg='SystemButtonFace')
        else:
            self.do_unlock()
            messagebox.showinfo("信息", "解锁成功")  # 中文
    
    def do_unlock(self):
        """实际执行解锁"""
        self.locked = False
        self.status_label.config(text="状态：未锁定", fg='black')  # 中文
        
        # 停止洗牌定时器
        self.stop_shuffle_timer()
        
        # 恢复窗口 (Spec 5.2)
        self.stop_lock()
        
        # 重置状态
        self.click_sequence = []
        for btn in self.buttons:
            btn.config(bg='SystemButtonFace')
        
        # 切换按钮
        self.unlock_btn.place_forget()
        self.admin_btn.place_forget()
        self.update_button_layout()
    
    def start_lock(self):
        """开始锁定 (Spec 5.1) + 安装键盘钩子"""
        # 先安装键盘钩子拦截系统快捷键
        self.install_keyboard_hook()
        
        # 设置全屏模式（不使用 overrideredirect，避免与 fullscreen 冲突）
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        # self.root.overrideredirect(True)  # 注释掉，避免与 fullscreen 冲突
        self.root.title("")
        self.root.focus_force()
        self.root.lift()
    
    def stop_lock(self):
        """停止锁定 (Spec 5.2) + 卸载键盘钩子"""
        # 卸载键盘钩子
        self.uninstall_keyboard_hook()
        
        # 恢复窗口
        # self.root.overrideredirect(False)  # 注释掉
        self.root.title("海洋水族馆锁屏")  # 中文
        self.root.attributes('-fullscreen', False)
        self.root.attributes('-topmost', False)
        self.root.geometry("1000x700")
        self.center_window()
    
    def center_window(self):
        """窗口居中"""
        self.root.update_idletasks()
        w, h = 1000, 700
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f'{w}x{h}+{x}+{y}')
    
    def start_shuffle_timer(self):
        """启动洗牌定时器 (Spec 6.2: 8000ms)"""
        self.shuffle_buttons()
        self.shuffle_timer_id = self.root.after(8000, self.start_shuffle_timer)
    
    def stop_shuffle_timer(self):
        """停止洗牌定时器"""
        if self.shuffle_timer_id:
            self.root.after_cancel(self.shuffle_timer_id)
            self.shuffle_timer_id = None
    
    def shuffle_buttons(self):
        """随机打乱按钮位置 (Spec 6.2)"""
        if self.locked and len(self.positions) == len(self.buttons):
            shuffled = self.positions.copy()
            random.shuffle(shuffled)
            for i, btn in enumerate(self.buttons):
                pos = shuffled[i]
                btn.place(x=int(pos['x']), y=int(pos['y']), 
                         width=pos['width'], height=pos['height'])
    
    def start_keep_topmost_timer(self):
        """启动置顶保持定时器 (Spec 6.1: 50ms)"""
        if self.locked and not self.showing_messagebox:
            if self.root.attributes('-fullscreen') != True or self.root.state() != 'zoomed':
                self.root.attributes('-fullscreen', True)
            self.root.lift()
            self.root.focus_force()
        self.keep_topmost_timer_id = self.root.after(500, self.start_keep_topmost_timer)  # 改为500ms降低CPU
    
    def on_resize(self, event):
        """窗口大小变化 (Spec 9.1)"""
        if event.widget == self.root and event.width > 100 and event.height > 100:
            self.root.after(50, self.update_button_layout)  # 延迟更新避免频繁调用
    
    def on_key_down(self, event):
        """键盘拦截 (Spec 7.1)"""
        if self.locked and not self.showing_messagebox:
            if event.keysym not in ['Tab', 'Return']:
                return 'break'
    
    def on_mouse_down(self, event):
        """鼠标处理 (Spec 7.2)"""
        if self.locked and not self.showing_messagebox:
            self.root.focus_force()
            self.root.lift()
    
    def on_closing(self):
        """关闭事件 (Spec 8.1)"""
        # 确保卸载键盘钩子
        self.uninstall_keyboard_hook()
        
        if self.locked:
            return
        self.root.destroy()
    
    # ==================== 键盘钩子方法（拦截系统快捷键）====================
    
    def _low_level_keyboard_proc(self, nCode, wParam, lParam):
        """
        低级键盘钩子回调函数
        拦截所有按键（锁定状态下）
        """
        if nCode >= 0:
            # 获取按键信息
            kb_struct = ctypes.cast(lParam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
            vk_code = kb_struct.vkCode
            
            # 锁定状态下拦截所有按键
            if self.locked and not self.showing_messagebox:
                # 调试输出 - 显示拦截的按键
                print(f"🔒 拦截按键: VK={vk_code}, wParam={wParam}")
                
                # 拦截所有按键
                return 1
        
        # 调用下一个钩子
        return ctypes.windll.user32.CallNextHookEx(self.keyboard_hook, nCode, wParam, lParam)
    
    def install_keyboard_hook(self):
        """安装低级键盘钩子以拦截系统快捷键"""
        try:
            if self.keyboard_hook is not None:
                print("钩子已安装，跳过")
                return  # 已安装
            
            # 定义回调函数类型
            HOOKPROC = ctypes.CFUNCTYPE(
                ctypes.c_int,
                ctypes.c_int,
                wintypes.WPARAM,
                wintypes.LPARAM
            )
            
            # 创建回调函数实例（必须保持引用）
            self.hook_proc = HOOKPROC(self._low_level_keyboard_proc)
            
            # 安装钩子
            module_handle = ctypes.windll.kernel32.GetModuleHandleW(None)
            thread_id = 0  # 全局钩子
            
            self.keyboard_hook = ctypes.windll.user32.SetWindowsHookExW(
                WH_KEYBOARD_LL,
                self.hook_proc,
                module_handle,
                thread_id
            )
            
            if self.keyboard_hook == 0:
                error = ctypes.get_last_error()
                print(f"❌ 键盘钩子安装失败，错误代码: {error}")
                self.keyboard_hook = None
            else:
                print(f"✅ 键盘钩子安装成功，句柄: {self.keyboard_hook}")
                
        except Exception as e:
            print(f"❌ 安装键盘钩子异常：{e}")
            import traceback
            traceback.print_exc()
            self.keyboard_hook = None
    
    def uninstall_keyboard_hook(self):
        """卸载低级键盘钩子"""
        if self.keyboard_hook is not None:
            try:
                result = ctypes.windll.user32.UnhookWindowsHookEx(self.keyboard_hook)
                if result:
                    self.keyboard_hook = None
                    self.hook_proc = None
                else:
                    print(f"警告：卸载键盘钩子失败")
            except Exception as e:
                print(f"卸载键盘钩子异常：{e}")
            finally:
                self.keyboard_hook = None
                self.hook_proc = None


# KBDLLHOOKSTRUCT 结构体定义（用于键盘钩子）
class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("vkCode", ctypes.c_ulong),
        ("scanCode", ctypes.c_ulong),
        ("flags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


def is_admin():
    """检查是否以管理员权限运行"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def run_as_admin():
    """以管理员权限重新运行程序"""
    if sys.platform == 'win32':
        # 获取当前脚本路径
        script = os.path.abspath(sys.argv[0])
        # 构造参数
        params = ' '.join(sys.argv[1:])
        # 以管理员权限运行
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None,  # hwnd
                "runas",  # 请求提升权限
                sys.executable,  # Python解释器路径
                f'"{script}" {params}',  # 脚本路径和参数
                None,  # 工作目录
                1  # SW_SHOWNORMAL
            )
            return True
        except Exception as e:
            print(f"请求管理员权限失败：{e}")
            return False
    return False


def main():
    """主函数"""
    # 检查是否以管理员权限运行
    if not is_admin():
        print("需要管理员权限来拦截系统快捷键")
        print("正在请求管理员权限...")
        if run_as_admin():
            sys.exit(0)  # 成功启动管理员进程，退出当前进程
        else:
            print("无法获取管理员权限，将以普通权限运行")
            print("注意：Alt+Tab等系统快捷键将无法被拦截")
    
    root = tk.Tk()
    app = LockScreenApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
