# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

水豚噜噜 (Capybara Lulu) - 一个基于 Python + PyQt5 的桌面宠物提醒程序。

## 常用命令

```bash
# 安装依赖
pip install -r requirements.txt

# 运行程序
python capybara_pet.py

# 打包为 EXE（单文件）
pyinstaller --onefile --noconsole --name "水豚噜噜" --icon "dist/cute.ico" --add-data "pic;pic" --add-data "reminder_config.json;." capybara_pet.py

# Git 推送
git push -u origin feature/application
```

## 架构说明

- **capybara_pet.py** - 主入口，管理应用生命周期和托盘
- **pet_window.py** - 宠物主窗口（含 GIF 动画）、倒计时面板、气泡窗口
- **reminder_service.py** - 提醒服务，定时检查并触发提醒
- **system_tray.py** - 系统托盘图标和菜单
- **reminder_config.json** - 提醒时间和工作时段配置

## 路径处理（重要）

项目使用 `sys.frozen` 和 `sys._MEIPASS` 判断是否打包状态：
- 打包状态 (onefile): 数据文件在临时解压目录 `_MEIPASS`
- 开发状态: 数据文件在脚本同一目录

所有数据文件路径使用 `os.path.join(BASE_DIR, "子目录")` 动态构建。

## 工作时间逻辑

- 工作时间：`08:30-12:00` 和 `13:00-17:30`
- 非工作时间（下班后/周末）：倒计时面板显示"休息中/非工作时间"，不显示倒计时数字
- 提醒触发仅在工作时间执行

## 窗口层级

1. 宠物窗口 (PetWindow) - 最底层，可拖动
2. 倒计时面板 (CountdownPanel) - 随宠物移动，隐藏/显示联动
3. 气泡窗口 (BubbleWindow) - 提醒时弹出，5秒后自动关闭并隐藏宠物

拖动任一窗口（宠物或倒计时），另一窗口保持相对位置联动移动。

## 配置提醒时间

编辑 `reminder_config.json`：
- `reminders` 数组：每条包含 `time`(HH:MM)、`message`、`gif`(对应 pic/ 目录的 gif)、`intent`
- `work_hours` 对象： morning/afternoon 的 start/end 时间