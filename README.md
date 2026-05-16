# 水豚噜噜 (Capybara Lulu)

一个可爱的桌面宠物提醒程序，基于 Python + PyQt5。

## 运行方式

```bash
pip install -r requirements.txt
python capybara_pet.py
```

## 功能

- 桌面水豚宠物（可拖动）
- 工作时间提醒（喝水量、活动量等）
- 气泡通知+倒计时面板
- 系统托盘一键隐藏/显示

## 项目结构

```
├── capybara_pet.py      # 主入口
├── pet_window.py        # 宠物窗口、倒计时、气泡
├── reminder_service.py   # 提醒服务
├── system_tray.py       # 系统托盘
├── reminder_config.json # 提醒时间配置
├── requirements.txt     # 依赖
└── pic/                 # GIF 动画资源
```

## 环境要求

- Python 3.8+
- PyQt5 >= 5.15.0
- Pillow >= 10.0.0
- pystray >= 0.19.0

## 配置提醒时间

编辑 `reminder_config.json` 修改提醒时间和工作时段。