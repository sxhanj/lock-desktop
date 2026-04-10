# 🐠 海洋水族馆锁屏程序

一款基于 Python + Tkinter 开发的锁屏工具，以 12 种可爱的海洋动物图标作为解锁密码，支持管理员密码保护、Windows 系统级按键拦截，可打包为独立 exe 文件运行。

## ✨ 功能特点

### 🖱️ 直观的动物密码解锁
- 12 种精美海洋动物图标（F鱼、D海豚、W鲸龟、海章、水母、蟹、龙、星星鱼、海马、珊瑚、贝）
- 任意选择至少一个动物作为解锁密码
- 密码序列完全自定义，保密性强

### 🔐 管理员密码保护
- 首次运行需设置管理员密码（SHA-256 加密存储）
- 支持密码解锁、修改密码功能
- 配置数据存储在用户 AppData 目录

### 🛡️ 系统级安全锁定
- 全屏覆盖显示，无法通过常规方式退出
- Windows 低级键盘钩子拦截 Alt+Tab、Win 键等系统快捷键
- 锁定状态下点击任意位置自动激活锁屏窗口

### 🎲 动态防猜测机制
- 锁定后动物位置每 8 秒自动随机打乱
- 防止通过记忆位置快速尝试解锁

### 📦 独立运行
- PyInstaller 打包为单文件 exe
- 无需安装 Python 环境
- 图片资源内置，无需额外文件

## 📁 项目结构

```
LockDestop/
├── lock_screen.py          # Python 源代码
├── lock_screen.spec       # PyInstaller 配置文件
├── Images/                # 12 个海洋动物 PNG 图片
│   ├── Fish.png
│   ├── Dolphin.png
│   ├── Whale.png
│   ├── Turtle.png
│   ├── Octopus.png
│   ├── Jellyfish.png
│   ├── Crab.png
│   ├── Lobster.png
│   ├── Starfish.png
│   ├── Seahorse.png
│   ├── Coral.png
│   └── Shell.png
└── dist/
    └── LockScreen_Python.exe  # 打包后的可执行文件
```

## 🚀 快速开始

### 运行源码（需要 Python 3.x 环境）

```bash
# 安装依赖
pip install pillow pyinstaller

# 运行程序
python lock_screen.py
```

### 使用打包好的 exe

```bash
# 直接运行独立 exe
dist/LockScreen_Python.exe
```

> ⚠️ **注意**：程序需要管理员权限来安装键盘钩子以拦截系统快捷键，首次运行时会自动请求 UAC 权限。

## 📖 使用说明

### 首次运行
1. 启动程序后弹出"首次运行设置"对话框
2. 设置管理员密码（至少 4 位）
3. 确认密码后即可使用

### 基本操作流程
1. **选择动物**：点击一个或多个海洋动物按钮（按钮变蓝色表示选中）
2. **点击锁定**：按下"锁定"按钮进入锁屏状态
3. **解锁方式**：
   - 动物解锁：按相同顺序点击动物按钮，然后点击"解锁"
   - 密码解锁：点击"管理员"→"密码解锁"，输入管理员密码

### 修改密码
1. 锁定状态下点击"管理员"按钮
2. 选择"修改密码"
3. 输入原密码、新密码、确认新密码

## ⚙️ 技术规格

| 项目 | 规格 |
|------|------|
| 开发语言 | Python 3.x |
| GUI 框架 | Tkinter |
| 图片处理 | Pillow (PIL) |
| 打包工具 | PyInstaller |
| 键盘拦截 | Windows Low-Level Keyboard Hook (WH_KEYBOARD_LL) |
| 密码加密 | SHA-256 |
| 最低 Windows 版本 | Windows 10 |

## 🔧 构建打包

```bash
# 清理旧的构建文件
pyinstaller --clean lock_screen.spec

# 打包完成后 exe 位于 dist/ 目录
```

## 📝 界面预览

- **主界面**：4×3 网格布局的海洋动物按钮
- **锁定状态**：全屏显示，动物位置每 8 秒随机变化
- **底部控制栏**：锁定/解锁按钮、状态显示、管理员按钮

## ⚠️ 已知限制

1. **管理员权限必需**：键盘钩子需要管理员权限才能正常工作，否则 Alt+Tab 等快捷键无法被拦截
2. **Windows 专用**：本程序仅支持 Windows 操作系统
3. ** Delfi 键盘钩子兼容性**：在某些安全软件环境下可能存在兼容性问题

## 📄 开源协议

本项目采用 MIT 协议开源，欢迎提交 Issue 和 Pull Request！

## 🙏 致谢

- 动物图标由本项目作者生成
- 使用 [Pillow](https://github.com/python-pillow/Pillow) 进行图片处理
- 使用 [PyInstaller](https://github.com/pyinstaller/pyinstaller) 进行打包
