# Python 版本海洋水族馆锁屏程序 Spec

## Why
将现有的 PowerShell 锁屏程序（LockScreen.ps1）改写为 Python 版本，并使用 PyInstaller 打包为独立的可执行文件（.exe），使其可以在任何 Windows 电脑上运行，无需依赖 PowerShell 或 Python 环境。

## What Changes
- 使用 Python 3.x + Tkinter 重写锁屏程序
- 使用 Pillow (PIL) 处理图片加载和显示
- 使用 PyInstaller 打包为单文件独立 exe
- 将图片资源嵌入到 exe 文件中
- **新增：管理员密码管理系统**

## Impact
- 新增：lock_screen.py（Python 源代码）
- 新增：lock_screen.spec（PyInstaller 配置文件）
- 新增：dist/LockScreen_Python.exe（独立可执行文件）
- 保持：Images/目录下的 12 个海洋动物图片
- **新增：配置文件存储（用于保存管理员密码）**

---

## 功能需求详细规格

### 1. 界面布局

#### 1.1 主窗口属性
| 属性 | 值 |
|------|-----|
| 标题 | "Ocean Aquarium Lock Screen" |
| 初始大小 | 1000 x 700 像素 |
| 启动位置 | 屏幕居中 (CenterScreen) |
| 边框样式 | Sizable（可调整大小） |
| 允许最大化 | 是 (MaximizeBox=true) |
| 允许最小化 | 否 (MinimizeBox=false) |
| 窗口置顶 | 是 (TopMost=true) |
| 背景颜色 | #F0F8FF (AliceBlue) |

#### 1.2 动物按钮区域（界面中间）
- **数量**：12 个动物按钮
- **布局**：4 列 x 3 行 网格
- **边距**：左右各 40 像素
- **按钮间距**：20 像素
- **最小尺寸**：100x100 像素
- **位置计算**：水平垂直居中

**12 种海洋动物列表**：
```
Fish, Dolphin, Whale, Turtle,
Octopus, Jellyfish, Crab, Lobster,
Starfish, Seahorse, Coral, Shell
```

#### 1.3 底部控制栏（高度 30 像素区域）

**未锁定状态**：
| 控件 | 位置 | 尺寸 | 样式 |
|------|------|------|------|
| Lock 按钮 | 左下角 (40, y) | 100x30 | 橙色背景，Arial 12 号粗体 |
| 状态标签 | Lock 按钮右侧 +20px | 200x30 | 居中对齐，Arial 14 号 |

**锁定状态**：
| 控件 | 位置 | 尺寸 | 样式 |
|------|------|------|------|
| Unlock 按钮 | 左下角 (40, y) | 100x30 | 浅绿色背景，Arial 12 号粗体 |
| Admin 按钮 | Unlock 右侧 +10px | 100x30 | 灰色背景 (#D3D3D3), Arial 12 号粗体 |
| 状态标签 | Admin 按钮右侧 +20px | 200x30 | 居中对齐，Arial 14 号 |

**Admin 按钮位置计算**：
```python
unlock_x = 40
admin_x = unlock_x + 100 + 10  # Unlock 宽度 + 间距
status_x = admin_x + 100 + 20  # Admin 宽度 + 间距
```

### 2. 图片加载功能

#### 2.1 图片路径规则
- **基础目录**：脚本所在目录的 `Images/` 子目录
- **文件命名**：`{AnimalName}.png`
- **示例**：`Images/Fish.png`, `Images/Dolphin.png`

#### 2.2 加载逻辑
```
IF 图片文件存在 THEN
    加载图片并设置为按钮背景图
    图片拉伸模式：Stretch（填满按钮）
ELSE
    显示动物英文名称作为文本
    字体：Arial 10 号
END IF
```

#### 2.3 PyInstaller 打包后的路径处理
```python
IF 运行在 PyInstaller 打包环境 (_MEIPASS) THEN
    使用 sys._MEIPASS 作为资源根目录
ELSE
    使用当前工作目录
END IF
```

### 3. 锁定/解锁功能

#### 3.1 数据结构
```python
click_sequence = []      # 当前点击序列
locked = False            # 锁定状态标志
lock_sequence = []       # 锁定时保存的序列
showing_messagebox = False  # 消息框显示标志
buttons = []             # 按钮对象列表
positions = []           # 按钮位置信息列表
admin_password = None    # 管理员密码（哈希存储）
```

#### 3.2 动物点击事件
```
ON 动物按钮点击 (index):
    将 index 追加到 click_sequence
    
    IF 未锁定状态 THEN
        设置按钮背景色为 LightBlue (#ADD8E6)
    ELSE  # 已锁定状态
        设置按钮背景色为 LightGreen (#90EE90)
    END IF
```

#### 3.3 锁定操作流程
```
ON 点击 Lock 按钮:
    IF click_sequence 为空 THEN
        弹出提示："Please select at least one ocean animal"
        RETURN
    END IF
    
    # 保存锁定序列
    lock_sequence = click_sequence 的副本
    locked = True
    
    # 更新 UI 状态
    status_label.text = "Status: Locked"
    status_label.fore_color = Red
    
    # 清空点击序列和按钮颜色
    click_sequence = []
    所有按钮背景色恢复默认
    
    # 切换按钮可见性
    lock_btn 隐藏
    unlock_btn 显示
    admin_btn 显示  # 新增：显示管理员按钮
    
    # 执行锁定窗口设置
    CALL Start-Lock()
```

#### 3.4 解锁操作流程
```
ON 点击 Unlock 按钮:
    IF 未锁定 THEN RETURN END IF
    
    IF click_sequence != lock_sequence THEN
        # 解锁失败
        showing_messagebox = True
        弹出错误提示："Unlock failed, please try again"
        showing_messagebox = False
        
        # 重置状态
        click_sequence = []
        所有按钮背景色恢复默认
    ELSE
        # 解锁成功
        locked = False
        status_label.text = "Status: Unlocked"
        status_label.fore_color = Black
        
        # 停止洗牌定时器
        CALL stop_shuffle_timer()
        
        # 恢复窗口
        CALL Stop-Lock()
        
        # 重置状态
        click_sequence = []
        所有按钮背景色恢复默认
        
        # 切换按钮可见性
        unlock_btn 隐藏
        admin_btn 隐藏
        lock_btn 显示
        
        弹出成功提示："Unlock successful"
    END IF
```

### 4. 管理员密码功能（新增）

#### 4.1 密码存储
- **存储位置**：用户 AppData 目录下的配置文件
- **存储格式**：使用 SHA-256 哈希加密存储
- **配置文件路径**：`%APPDATA%\LockScreen\config.json`
- **配置内容**：
```json
{
    "admin_password_hash": "哈希值",
    "is_first_run": false
}
```

#### 4.2 首次运行检测
```
ON 程序启动:
    检查配置文件是否存在
    
    IF 配置文件不存在 OR is_first_run = true THEN
        弹出"首次运行设置"对话框
        要求用户输入管理员密码（至少 4 位）
        确认密码（两次输入一致）
        
        IF 密码有效 THEN
            计算密码哈希
            保存配置文件
            is_first_run = false
        ELSE
            显示错误提示
            继续要求输入直到有效
        END IF
    END IF
```

#### 4.3 Admin 按钮点击事件
```
ON 点击 Admin 按钮 (锁定状态下):
    弹出"管理员选项"对话框
    
    对话框包含两个选项卡/按钮:
    1. "密码解锁" - 输入管理员密码解锁屏幕
    2. "修改密码" - 修改管理员密码
    
    # 选项卡 1: 密码解锁
    ON 选择"密码解锁":
        显示密码输入框
        用户输入密码
        
        IF 密码验证通过 THEN
            解锁屏幕（同正常解锁流程）
            关闭对话框
        ELSE
            显示错误提示："密码错误"
        END IF
    
    # 选项卡 2: 修改密码
    ON 选择"修改密码":
        显示"修改密码"对话框
        要求输入:
        - 原密码
        - 新密码
        - 确认新密码
        
        IF 原密码验证通过 THEN
            IF 新密码 = 确认新密码 THEN
                IF 新密码长度 >= 4 THEN
                    更新密码哈希
                    保存配置文件
                    显示成功提示
                    关闭对话框
                ELSE
                    显示错误："密码至少 4 位"
                END IF
            ELSE
                显示错误："两次新密码不一致"
            END IF
        ELSE
            显示错误："原密码错误"
        END IF
```

#### 4.4 管理员选项对话框设计

**主对话框**：
```
┌─────────────────────────────────┐
│     管理员选项                  │
├─────────────────────────────────┤
│                                 │
│  [🔓 密码解锁]    [✏️ 修改密码]  │
│                                 │
│         [取消]                  │
└─────────────────────────────────┘
```

**密码解锁子对话框**：
```
┌─────────────────────────────────┐
│     密码解锁                    │
├─────────────────────────────────┤
│  请输入管理员密码：             │
│  ┌─────────────────────────┐   │
│  │ ••••••••                │   │
│  └─────────────────────────┘   │
│                                 │
│      [确定]      [取消]         │
└─────────────────────────────────┘
```

**修改密码子对话框**：
```
┌─────────────────────────────────┐
│     修改管理员密码              │
├─────────────────────────────────┤
│  原密码：                       │
│  ┌─────────────────────────┐   │
│  │ ••••••••                │   │
│  └─────────────────────────┘   │
│                                 │
│  新密码：                       │
│  ┌─────────────────────────┐   │
│  │ ••••••••                │   │
│  └─────────────────────────┘   │
│                                 │
│  确认新密码：                   │
│  ┌─────────────────────────┐   │
│  │ ••••••••                │   │
│  └─────────────────────────┘   │
│                                 │
│      [确定]      [取消]         │
└─────────────────────────────────┘
```

**首次运行设置对话框**：
```
┌─────────────────────────────────┐
│     首次运行设置                │
├─────────────────────────────────┤
│  欢迎使用海洋水族馆锁屏！       │
│                                 │
│  请设置管理员密码（至少 4 位）： │
│  ┌─────────────────────────┐   │
│  │ ••••••••                │   │
│  └─────────────────────────┘   │
│                                 │
│  确认密码：                     │
│  ┌─────────────────────────┐   │
│  │ ••••••••                │   │
│  └─────────────────────────┘   │
│                                 │
│      [确定]                     │
└─────────────────────────────────┘
```

### 5. 锁定模式行为

#### 5.1 Start-Lock() 函数
```
FUNCTION Start-Lock():
    窗口状态设为 Maximized (全屏)
    窗口置顶 TopMost = True
    
    移除窗口边框 FormBorderStyle = None
    隐藏控制按钮 ControlBox = False
    禁用最大化 MaximizeBox = False
    禁用最小化 MinimizeBox = False
    清空标题 Text = ""
```

#### 5.2 Stop-Lock() 函数
```
FUNCTION Stop-Lock():
    恢复边框 FormBorderStyle = Sizable
    启用控制按钮 ControlBox = True
    启用最大化 MaximizeBox = True
    禁用最小化 MinimizeBox = False
    恢复标题 "Ocean Aquarium Lock Screen"
    
    窗口状态 Normal
    大小 1000x700
    位置 CenterScreen
```

### 6. 定时器功能

#### 6.1 保持置顶定时器 (timer)
| 属性 | 值 |
|------|-----|
| 名称 | timer |
| 间隔 | 50 毫秒 |
| 触发条件 | 始终运行 |

**执行逻辑**：
```
ON timer Tick:
    IF locked AND NOT showing_messagebox THEN
        IF 窗口状态 != Maximized THEN
            强制设置为 Maximized
        END IF
        激活窗口 Activate()
    END IF
```

#### 6.2 洗牌定时器 (shuffleTimer)
| 属性 | 值 |
|------|-----|
| 名称 | shuffleTimer |
| 间隔 | **8000 毫秒 (8 秒)** ⚠️ 注意：不是 2 秒！ |
| 触发条件 | 仅在锁定状态下有效 |

**执行逻辑**：
```
ON shuffleTimer Tick:
    IF locked AND positions.Count == buttons.Count THEN
        复制 positions 数组
        随机打乱数组顺序
        
        FOR i = 0 TO buttons.Length - 1:
            buttons[i].Location = shuffledPositions[i]
        NEXT
    END IF
```

### 7. 输入拦截功能

#### 7.1 键盘事件拦截
```
ON KeyDown 事件:
    IF locked AND NOT showing_messagebox THEN
        IF 按键不是 Tab AND 按键不是 Enter THEN
            阻止按键处理 (e.Handled = true)
        END IF
    END IF
```

**允许通过的键**：
- Tab 键
- Enter/Return 键

**阻止的键**：
- 所有其他键盘输入（字母、数字、功能键等）

#### 7.2 鼠标事件处理
```
ON MouseDown 事件:
    IF locked AND NOT showing_messagebox THEN
        激活窗口 (form.Activate())
    END IF
```

### 8. 防关闭机制

#### 8.1 窗口关闭事件
```
ON FormClosing 事件:
    IF locked THEN
        取消关闭 (e.Cancel = true)
        # 阻止窗口关闭
    ELSE
        允许正常关闭
    END IF
```

### 9. 响应式布局

#### 9.1 窗口大小变化事件
```
ON Resize 事件:
    调用 Update-ButtonLayout()
    
    # 重新计算所有控件位置和大小
    # 动物按钮网格自动适应窗口大小
    # 底部控件重新定位
```

#### 9.2 布局计算算法
```
FUNCTION Update-ButtonLayout():
    获取窗口客户区尺寸 (ClientSize)
    
    margin = 40
    columns = 4
    rows = 3
    
    availableWidth = windowWidth - (margin * 2)
    availableHeight = windowHeight - 100 - (margin * 2)
    
    buttonWidth = FLOOR((availableWidth - (columns-1)*20) / columns)
    buttonHeight = FLOOR((availableHeight - (rows-1)*20) / rows)
    
    # 最小尺寸限制
    IF buttonWidth < 100 THEN buttonWidth = 100
    IF buttonHeight < 100 THEN buttonHeight = 100
    
    # 计算起始位置使网格居中
    totalWidth = columns * buttonWidth + (columns-1) * 20
    totalHeight = rows * buttonHeight + (rows-1) * 20
    startX = (windowWidth - totalWidth) / 2
    startY = (windowHeight - 100 - totalHeight) / 2
    
    # 更新所有按钮位置
    # 更新底部控件位置
```

### 10. 打包要求

#### 10.1 PyInstaller 配置
- **输出格式**：单文件可执行文件 (--onefile)
- **控制台**：无控制台窗口 (--noconsole / --windowed)
- **名称**：LockScreen_Python.exe
- **图标**：可选

#### 10.2 资源嵌入
- **图片目录**：Images/
- **包含文件**：12 个 PNG 图片文件
- **嵌入方式**：使用 datas 参数将 Images 目录打包进 exe

#### 10.3 隐式导入
```
hiddenimports:
  - PIL._tkinter_finder  # PIL 与 Tkinter 集成支持
```

---

## 测试场景

### 场景 1：基本锁定解锁
1. 启动程序，看到 12 个动物按钮
2. 点击 "Fish" → 点击 "Dolphin"（按钮变蓝）
3. 点击 "Lock" 按钮
4. **预期结果**：
   - 窗口变为全屏
   - 状态显示 "Status: Locked"（红色）
   - Lock 按钮消失，Unlock 按钮和 Admin 按钮出现
   - 动物按钮每 8 秒随机变化位置

5. 点击 "Fish" → 点击 "Dolphin"（按钮变绿）
6. 点击 "Unlock" 按钮
7. **预期结果**：
   - 弹出 "Unlock successful" 提示
   - 窗口恢复正常大小
   - 状态显示 "Status: Unlocked"

### 场景 2：错误解锁
1. 锁定后，点击错误的动物顺序
2. 点击 "Unlock" 按钮
3. **预期结果**：
   - 弹出 "Unlock failed, please try again" 错误提示
   - 保持锁定状态

### 场景 3：空序列锁定
1. 不选择任何动物，直接点击 "Lock"
2. **预期结果**：
   - 弹出 "Please select at least one ocean animal" 提示
   - 不进入锁定状态

### 场景 4：防关闭测试
1. 进入锁定状态
2. 尝试按 Alt+F4 或点击关闭按钮
3. **预期结果**：
   - 窗口无法关闭
   - 保持锁定状态

### 场景 5：键盘拦截测试
1. 进入锁定状态
2. 尝试按任意键（除了 Tab 和 Enter）
3. **预期结果**：
   - 按键被拦截，无响应

### 场景 6：独立运行测试
1. 将 LockScreen_Python.exe 复制到其他 Windows 电脑
2. 双击运行
3. **预期结果**：
   - 正常启动并显示界面
   - 所有功能正常工作
   - 无需安装 Python 或其他依赖

### 场景 7：首次运行设置（新增）
1. 删除配置文件后首次运行程序
2. **预期结果**：
   - 弹出"首次运行设置"对话框
   - 要求输入管理员密码（至少 4 位）
   - 要求确认密码
   - 密码有效后保存配置

### 场景 8：管理员密码解锁（新增）
1. 锁定状态下点击 "Admin" 按钮
2. 选择"密码解锁"选项卡
3. 输入正确的管理员密码
4. **预期结果**：
   - 屏幕解锁
   - 恢复正常窗口状态
   - 显示"Unlock successful"提示

### 场景 9：管理员修改密码（新增）
1. 锁定状态下点击 "Admin" 按钮
2. 选择"修改密码"选项卡
3. 输入正确的原密码
4. 输入新密码（至少 4 位）
5. 确认新密码
6. **预期结果**：
   - 密码修改成功
   - 配置文件更新
   - 下次使用新密码解锁

### 场景 10：错误密码测试（新增）
1. 锁定状态下点击 "Admin" 按钮
2. 选择"密码解锁"，输入错误密码
3. **预期结果**：
   - 显示"密码错误"提示
   - 保持锁定状态

4. 选择"修改密码"，输入错误原密码
5. **预期结果**：
   - 显示"原密码错误"提示
   - 不允许修改
