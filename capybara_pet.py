import sys
import os
import threading
import time
from datetime import datetime

# 相对路径基于当前脚本所在目录（打包后指向exe所在目录或临时解压目录）
if getattr(sys, 'frozen', False):
    # PyInstaller onefile模式：数据文件解压到临时目录
    BASE_DIR = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from pet_window import PetWindow
from reminder_service import ReminderService
from system_tray import SystemTray

CONFIG_PATH = os.path.join(BASE_DIR, "reminder_config.json")


class CapybaraApp:
    def __init__(self):
        self.reminder_service = ReminderService(CONFIG_PATH, self._on_reminder)
        self.reminder_service.start()

        self.pet = PetWindow(get_next_reminder=lambda: self.reminder_service._next_reminder_info())
        self.pet.play_start_gif()  # 启动时显示噜噜
        self.pet.root.after(800, lambda: self.pet.show_bubble("i am coming", "萍萍大王好～ 我是噜噜！"))

        # 5秒后切换到待机GIF
        def switch_to_default():
            time.sleep(5)
            self.pet.root.after(0, self.pet.play_default)
        threading.Thread(target=switch_to_default, daemon=True).start()

        # 托盘：显示/隐藏切换
        self.tray = SystemTray(
            on_show=self._do_show,
            on_hide=self._do_hide,
            on_exit=self._on_exit,
            get_visible=lambda: self.pet.root.winfo_viewable()
        )
        self.tray.run()

        # 首次显示倒计时面板
        self.pet.root.after(1500, lambda: self.pet.countdown.update_position())

    def _do_show(self):
        self.pet.root.after(0, lambda: (self.pet.show(), self.tray.update_visibility()))

    def _do_hide(self):
        self.pet.root.after(0, lambda: (self.pet.hide(), self.tray.update_visibility()))

    def _on_reminder(self, gif_key, message, intent=None):
        def show_and_bubble():
            self.pet.root.deiconify()
            self.pet.countdown.update_position()
            self.pet.show_bubble(gif_key, message, intent)
        self.pet.root.after(0, show_and_bubble)

    def _on_exit(self):
        self.pet.show_bubble("i am coming", "萍萍大王下次见～ 噜噜先去休息啦！")
        def delayed_exit():
            time.sleep(3)
            self.reminder_service.stop()
            self.tray.stop()
            os._exit(0)
        t = threading.Thread(target=delayed_exit, daemon=True)
        t.start()

    def run(self):
        self.pet.run_mainloop()


def main():
    app = CapybaraApp()
    app.run()


if __name__ == "__main__":
    main()