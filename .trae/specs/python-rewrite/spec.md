# Python版本海洋水族馆锁屏程序 Spec

## Why
将现有的PowerShell锁屏程序改写为Python版本，并使用PyInstaller打包为独立的可执行文件，使其可以在任何Windows电脑上运行，无需依赖PowerShell或Python环境。

## What Changes
- 使用Python + Tkinter/PyQt5重写锁屏程序
- 实现12个海洋动物按钮的4x3网格布局
- 实现锁定/解锁功能，支持自定义解锁序列
- 实现锁定状态下动物位置每2秒随机变化
- 使用PyInstaller打包为独立的exe文件
- 将图片资源嵌入到exe中

## Impact
- 新增Python源代码文件
- 新增PyInstaller配置文件
- 新增独立的可执行文件
- 保持原有的Images图片资源

## ADDED Requirements
### Requirement: Python锁屏程序
The system SHALL provide a Python-based lock screen application with all features from the PowerShell version.

#### Scenario: 界面布局
- **WHEN** 程序启动
- **THEN** 显示12个海洋动物按钮的4x3网格布局
- **AND** 显示锁定/解锁按钮和状态标签

#### Scenario: 锁定功能
- **WHEN** 用户选择一个或多个动物后点击锁定按钮
- **THEN** 程序进入锁定状态，记录解锁序列
- **AND** 窗口变为全屏，隐藏边框
- **AND** 动物按钮位置每2秒随机变化

#### Scenario: 解锁功能
- **WHEN** 用户按照锁定时的顺序点击动物按钮
- **AND** 点击解锁按钮
- **THEN** 验证序列匹配后解锁
- **AND** 恢复窗口正常状态

#### Scenario: 独立运行
- **WHEN** 用户复制exe文件到其他电脑
- **THEN** 程序可以正常运行
- **AND** 无需安装Python或其他依赖
