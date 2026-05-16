import json
import os
import sys
import threading
import time
from datetime import datetime, timedelta


class ReminderService:
    def __init__(self, config_path, on_reminder):
        self.config_path = config_path
        self.on_reminder = on_reminder
        self.reminders = []
        self.triggered_today = set()
        self._running = False

        # 如果配置文件不存在，使用打包后的目录
        if not os.path.exists(config_path):
            if getattr(sys, 'frozen', False):
                base_dir = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(base_dir, "reminder_config.json")

        self._load_config()

    def _load_config(self):
        with open(self.config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        self.reminders = config.get("reminders", [])
        self.work_hours = config.get("work_hours", {})

    def _is_work_time(self):
        now = datetime.now()
        current_time = now.time()
        today = now.date()

        if today.weekday() >= 5:
            return False

        morning_start = datetime.strptime(self.work_hours["morning_start"], "%H:%M").time()
        morning_end = datetime.strptime(self.work_hours["morning_end"], "%H:%M").time()
        afternoon_start = datetime.strptime(self.work_hours["afternoon_start"], "%H:%M").time()
        afternoon_end = datetime.strptime(self.work_hours["afternoon_end"], "%H:%M").time()

        in_morning = morning_start <= current_time < morning_end
        in_afternoon = afternoon_start <= current_time < afternoon_end
        return in_morning or in_afternoon

    def _next_reminder_info(self):
        """返回下一个提醒的倒计时和意图"""
        # 非工作时间返回空
        if not self._is_work_time():
            return None

        now = datetime.now()
        current_time = now.time()

        # 先按时间排序所有提醒
        sorted_reminders = sorted(self.reminders, key=lambda r: r["time"])

        # 找下一个未过的时间点
        for r in sorted_reminders:
            t = datetime.strptime(r["time"], "%H:%M").time()
            then = now.replace(hour=t.hour, minute=t.minute, second=0, microsecond=0)
            if t <= current_time:
                then = then + timedelta(days=1)
            diff = int((then - now).total_seconds())
            if diff > 0:
                mins, secs = divmod(diff, 60)
                return {
                    "countdown": f"{mins:02d}:{secs:02d}",
                    "intent": r.get("intent", r.get("message", "")[:10])
                }

        return None

    def start(self):
        self._running = True
        t = threading.Thread(target=self._run, daemon=True)
        t.start()

    def _run(self):
        while self._running:
            self._check()
            time.sleep(10)

    def _check(self):
        if not self._is_work_time():
            return

        now = datetime.now()
        current_time_str = now.strftime("%H:%M")
        today_key = now.date().isoformat()

        for reminder in self.reminders:
            key = f"{today_key}:{reminder['time']}"
            if key in self.triggered_today:
                continue
            if reminder["time"] == current_time_str:
                self.triggered_today.add(key)
                self.on_reminder(reminder["gif"], reminder["message"], reminder.get("intent"))

    def stop(self):
        self._running = False

    def reset_daily(self):
        self.triggered_today.clear()