import os
import sys
import pystray
from PIL import Image
from pystray import MenuItem as Item

if getattr(sys, 'frozen', False):
    BASE_DIR = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PIC_DIR = os.path.join(BASE_DIR, "pic")


class SystemTray:
    def __init__(self, on_show, on_hide, on_exit=None, get_visible=None):
        self.on_show = on_show
        self.on_hide = on_hide
        self.on_exit = on_exit
        self.get_visible = get_visible  # 回调：返回噜噜是否可见
        self._hidden = False
        self._icon = None
        self._create_icon()

    def _create_icon(self):
        icon_path = os.path.join(PIC_DIR, "cute.gif")
        img = Image.open(icon_path)
        img = img.copy().convert("RGBA")
        img = img.resize((32, 32), Image.LANCZOS)

        self._update_menu_text()
        self._icon = pystray.Icon("capybara", img, "水豚噜噜", self._get_menu())

    def _get_menu(self):
        return (
            Item(self._get_toggle_text(), self._on_toggle),
            Item("退出", lambda _: self._do_exit()),
        )

    def _get_toggle_text(self):
        if self.get_visible:
            visible = self.get_visible()
            return "隐藏噜噜" if visible else "显示噜噜"
        return "隐藏噜噜" if not self._hidden else "显示噜噜"

    def _update_menu_text(self):
        if self._icon:
            self._icon.menu = self._get_menu()

    def update_visibility(self):
        self._update_menu_text()

    def _on_toggle(self, _=None):
        if self.get_visible and self.get_visible():
            self.on_hide()
        else:
            self.on_show()
        self._update_menu_text()

    def _update_menu(self, show_text):
        menu = (
            Item(show_text, self._on_toggle),
            Item("退出", lambda _: self._do_exit()),
        )
        self._icon.menu = menu

    def _do_exit(self):
        if self.on_exit:
            self.on_exit()
        self._icon.stop()

    def run(self):
        if self._icon:
            self._icon.run_detached()

    def stop(self):
        if self._icon:
            self._icon.stop()