import tkinter as tk
from tkinter import messagebox
import random
import os
import sys
from PIL import Image, ImageTk

class LockScreenApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ocean Aquarium Lock Screen")
        self.root.geometry("1000x700")
        self.root.configure(bg='#F0F8FF')
        
        # 设置窗口居中
        self.center_window()
        
        # 动物列表
        self.animals = [
            "Fish", "Dolphin", "Whale", "Turtle",
            "Octopus", "Jellyfish", "Crab", "Lobster",
            "Starfish", "Seahorse", "Coral", "Shell"
        ]
        
        # 全局状态
        self.click_sequence = []
        self.locked = False
        self.lock_sequence = []
        self.buttons = []
        self.positions = []
        
        # 创建状态标签
        self.status_label = tk.Label(
            root, 
            text="Status: Unlocked", 
            font=("Arial", 14),
            bg='#F0F8FF',
            width=20
        )
        self.status_label.place(x=160, y=640)
        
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
        self.lock_btn.place(x=40, y=635)
        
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
        self.unlock_btn.place(x=40, y=635)
        self.unlock_btn.place_forget()
        
        # 创建动物按钮
        self.create_animal_buttons()
        
        # 绑定窗口大小变化事件
        self.root.bind('<Configure>', self.on_resize)
        
        # 创建定时器用于保持窗口置顶
        self.keep_topmost()
        
        # 创建洗牌定时器
        self.shuffle_timer = None
        
        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def center_window(self):
        """将窗口居中显示"""
        self.root.update_idletasks()
        width = 1000
        height = 700
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def get_resource_path(self, relative_path):
        """获取资源文件的绝对路径"""
        if hasattr(sys, '_MEIPASS'):
            # PyInstaller打包后的路径
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.join(os.path.abspath("."), relative_path)
    
    def create_animal_buttons(self):
        """创建动物按钮"""
        for i, animal in enumerate(self.animals):
            btn = tk.Button(
                self.root,
                text="",
                width=10,
                height=5,
                command=lambda idx=i: self.on_animal_click(idx)
            )
            
            # 加载图片
            try:
                image_path = self.get_resource_path(f"Images/{animal}.png")
                if os.path.exists(image_path):
                    image = Image.open(image_path)
                    image = image.resize((80, 80), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image)
                    btn.config(image=photo)
                    btn.image = photo  # 保持引用
                else:
                    btn.config(text=animal)
            except Exception as e:
                btn.config(text=animal)
            
            self.buttons.append(btn)
        
        self.update_button_layout()
    
    def update_button_layout(self):
        """更新按钮布局"""
        window_width = self.root.winfo_width()
        window_height = self.root.winfo_height()
        
        margin = 40
        columns = 4
        rows = 3
        
        available_width = window_width - (margin * 2)
        available_height = window_height - 100 - (margin * 2)
        
        button_width = max(100, (available_width - (columns - 1) * 20) // columns)
        button_height = max(100, (available_height - (rows - 1) * 20) // rows)
        
        total_button_width = columns * button_width + (columns - 1) * 20
        total_button_height = rows * button_height + (rows - 1) * 20
        start_x = (window_width - total_button_width) // 2
        start_y = (window_height - 100 - total_button_height) // 2
        
        self.positions = []
        for i in range(12):
            row = i // columns
            col = i % columns
            x = start_x + col * (button_width + 20)
            y = start_y + row * (button_height + 20)
            self.positions.append((x, y, button_width, button_height))
            
            if i < len(self.buttons):
                btn = self.buttons[i]
                btn.place(x=x, y=y, width=button_width, height=button_height)
    
    def on_animal_click(self, index):
        """动物按钮点击事件"""
        self.click_sequence.append(index)
        
        if not self.locked:
            self.buttons[index].config(bg='lightblue')
        else:
            self.buttons[index].config(bg='lightgreen')
    
    def lock_screen(self):
        """锁定屏幕"""
        if len(self.click_sequence) == 0:
            messagebox.showinfo("Information", "Please select at least one ocean animal")
            return
        
        self.lock_sequence = self.click_sequence.copy()
        self.locked = True
        self.status_label.config(text="Status: Locked", fg='red')
        
        self.click_sequence = []
        for btn in self.buttons:
            btn.config(bg='SystemButtonFace')
        
        self.lock_btn.place_forget()
        self.unlock_btn.place(x=40, y=635)
        
        # 进入全屏模式
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        
        # 启动洗牌定时器
        self.start_shuffle_timer()
    
    def unlock_screen(self):
        """解锁屏幕"""
        if not self.locked:
            return
        
        if self.click_sequence != self.lock_sequence:
            messagebox.showerror("Error", "Unlock failed, please try again")
            self.click_sequence = []
            for btn in self.buttons:
                btn.config(bg='SystemButtonFace')
        else:
            self.locked = False
            self.status_label.config(text="Status: Unlocked", fg='black')
            
            # 停止洗牌定时器
            self.stop_shuffle_timer()
            
            # 恢复窗口
            self.root.attributes('-fullscreen', False)
            self.root.attributes('-topmost', False)
            self.root.geometry("1000x700")
            self.center_window()
            
            self.click_sequence = []
            for btn in self.buttons:
                btn.config(bg='SystemButtonFace')
            
            self.unlock_btn.place_forget()
            self.lock_btn.place(x=40, y=635)
            
            messagebox.showinfo("Information", "Unlock successful")
    
    def start_shuffle_timer(self):
        """启动洗牌定时器"""
        self.shuffle_buttons()
        self.shuffle_timer = self.root.after(2000, self.start_shuffle_timer)
    
    def stop_shuffle_timer(self):
        """停止洗牌定时器"""
        if self.shuffle_timer:
            self.root.after_cancel(self.shuffle_timer)
            self.shuffle_timer = None
    
    def shuffle_buttons(self):
        """随机洗牌按钮位置"""
        if self.locked and len(self.positions) == len(self.buttons):
            # 随机打乱位置
            shuffled_positions = self.positions.copy()
            random.shuffle(shuffled_positions)
            
            for i, btn in enumerate(self.buttons):
                x, y, width, height = shuffled_positions[i]
                btn.place(x=x, y=y, width=width, height=height)
    
    def keep_topmost(self):
        """保持窗口置顶"""
        if self.locked:
            self.root.attributes('-topmost', True)
            if not self.root.attributes('-fullscreen'):
                self.root.attributes('-fullscreen', True)
        self.root.after(50, self.keep_topmost)
    
    def on_resize(self, event):
        """窗口大小变化事件"""
        if event.widget == self.root:
            self.update_button_layout()
    
    def on_closing(self):
        """关闭窗口事件"""
        if self.locked:
            return
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = LockScreenApp(root)
    root.mainloop()
