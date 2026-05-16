import os
import random
import sys
import tkinter as tk
from PIL import Image, ImageTk, ImageSequence

if getattr(sys, 'frozen', False):
    BASE_DIR = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PIC_DIR = os.path.join(BASE_DIR, "pic")

GIF_MAP = {
    "get moving": ["get moving v1.gif", "get moving v2.gif"],
    "miss you": ["miss you v1.gif", "miss you v2.gif"],
    "drink": ["drink.gif"],
    "eat food": ["eat food.gif"],
    "adorable": ["adorable.gif"],
    "cute": ["cute.gif"],
    "i am coming": ["i am coming.gif"],
}

PET_SIZE = 200  # 宠物尺寸


def pick_gif(key):
    candidates = GIF_MAP.get(key, [f"{key}.gif"])
    return os.path.join(PIC_DIR, random.choice(candidates))


def get_screen_size():
    try:
        root = tk.Tk()
        w = root.winfo_screenwidth()
        h = root.winfo_screenheight()
        root.destroy()
        return w, h
    except Exception:
        return 1920, 1080


class GifAnimator:
    def __init__(self, label, filepath):
        self.label = label
        self.frames = []
        self.index = 0
        self.running = False
        self._after_id = None
        self._frame_delay = 80
        self._load(filepath)

    def _load(self, filepath):
        if not os.path.exists(filepath):
            return
        img = Image.open(filepath)
        try:
            durations = img.info.get("duration", 80)
            if isinstance(durations, list):
                durations = durations[0]
            self._frame_delay = max(40, durations)
        except Exception:
            self._frame_delay = 80

        for frame in ImageSequence.Iterator(img):
            resized = frame.copy().convert("RGBA").resize((PET_SIZE, PET_SIZE), Image.LANCZOS)
            self.frames.append(ImageTk.PhotoImage(resized))
        if self.frames:
            self.label.config(image=self.frames[0])

    def _next_frame(self):
        if not self.running or not self.frames:
            return
        self.index = (self.index + 1) % len(self.frames)
        self.label.config(image=self.frames[self.index])
        self._after_id = self.label.after(self._frame_delay, self._next_frame)

    def start(self):
        self.running = True
        self._next_frame()

    def stop(self):
        self.running = False
        if self._after_id:
            self.label.after_cancel(self._after_id)
            self._after_id = None

    def is_running(self):
        return self.running


class CountdownPanel:
    def __init__(self, parent, get_next_reminder, pet_ref):
        self.get_next_reminder = get_next_reminder
        self.pet_ref = pet_ref  # 引用pet窗口，用于计算相对位置
        self._drag_data = {"x": 0, "y": 0}
        self._user_dragging = False
        self._user_placed = False

        self.win = tk.Toplevel(parent)
        self.win.withdraw()
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)

        # 毛玻璃风格背景
        self.win.configure(bg="#2D2D2D")

        # 外框：柔和米色带阴影感
        outer = tk.Frame(self.win, bg="#C8B89A", bd=0)
        outer.pack(fill="both", expand=True, padx=3, pady=3)

        inner = tk.Frame(outer, bg="#F7F0E6")
        inner.pack(fill="both", expand=True, padx=10, pady=8)

        # 标题行
        header = tk.Frame(inner, bg="#F7F0E6")
        header.pack(fill="x")

        dot = tk.Label(header, text="●", font=("Arial", 8),
                       bg="#F7F0E6", fg="#E57373", anchor="w")
        dot.pack(side="left")

        title = tk.Label(header, text="下一提醒", font=("Microsoft YaHei", 8),
                        bg="#F7F0E6", fg="#9E9E9E", anchor="w")
        title.pack(side="left", padx=(4, 0))

        self.time_label = tk.Label(
            inner, text="--:--", font=("Microsoft YaHei", 18, "bold"),
            bg="#F7F0E6", fg="#5D4037", anchor="w"
        )
        self.time_label.pack(anchor="w", pady=(4, 0))

        self.intent_label = tk.Label(
            inner, text="", font=("Microsoft YaHei", 10),
            bg="#F7F0E6", fg="#A08060", anchor="w"
        )
        self.intent_label.pack(anchor="w", pady=(2, 0))

        # 拖拽绑定
        self.win.bind("<Button-1>", self._on_drag_start)
        self.win.bind("<B1-Motion>", self._on_drag_motion)
        self.win.bind("<ButtonRelease-1>", self._on_drag_end)

        self._drag_frame = 0
        self._schedule_update()

    def _schedule_update(self):
        self._update()
        self._timer_id = self.win.after(1000, self._schedule_update)

    def _update(self):
        next_info = self.get_next_reminder()
        if next_info:
            self.time_label.config(text=next_info["countdown"])
            self.intent_label.config(text=next_info["intent"])
            if not self.win.winfo_viewable():
                self.win.deiconify()
        else:
            self.time_label.config(text="休息中")
            self.intent_label.config(text="非工作时间")
            if not self.win.winfo_viewable():
                self.win.deiconify()

    def _on_drag_start(self, event):
        self._user_dragging = True
        self._user_placed = True
        self._drag_data["x"] = event.x
        self._drag_data["y"] = event.y

    def _on_drag_motion(self, event):
        x = self.win.winfo_x() + (event.x - self._drag_data["x"])
        y = self.win.winfo_y() + (event.y - self._drag_data["y"])
        self.win.geometry(f"+{x}+{y}")
        # 拖动倒计时时，噜噜也跟着动，保持相对位置
        self._drag_frame += 1
        if self._drag_frame >= 5:
            self._drag_frame = 0
            try:
                pet_x = self.win.winfo_x() - self.pet_ref.root.winfo_x()
                pet_y = self.win.winfo_y() - self.pet_ref.root.winfo_y()
                new_pet_x = x - pet_x
                new_pet_y = y - PET_SIZE - 10
                self.pet_ref.root.geometry(f"+{new_pet_x}+{new_pet_y}")
            except Exception:
                pass

    def _on_drag_end(self, event):
        self._user_dragging = False
        self._user_placed = True

    def _move_to_pet(self):
        try:
            pet_x = self.pet_ref.root.winfo_x()
            pet_y = self.pet_ref.root.winfo_y()
            pet_h = PET_SIZE
        except Exception:
            return
        sw, _ = get_screen_size()
        x = pet_x + PET_SIZE + 10
        y = pet_y + pet_h - 90
        x = min(x, sw - 160 - 5)
        y = max(5, y)
        self.win.geometry(f"+{x}+{y}")
        if not self.win.winfo_viewable():
            self.win.deiconify()

    def update_position(self):
        self._move_to_pet()

    def move_to_top_right(self):
        sw, sh = get_screen_size()
        w = self.win.winfo_width()
        h = self.win.winfo_height()
        self.win.geometry(f"+{sw - w - 10}+{10}")
        self.win.deiconify()

    def update_position(self):
        self._move_to_pet()

    def show_near_pet(self):
        self._move_to_pet()

    def show_top_right(self):
        self._user_placed = True
        self.move_to_top_right()

    def show(self):
        if not self.win.winfo_viewable():
            self.win.deiconify()

    def hide(self):
        self.win.withdraw()


class BubbleWindow:
    def __init__(self, parent, get_pet_pos, on_confirmed, on_close=None):
        self.parent = parent
        self.get_pet_pos = get_pet_pos
        self.on_confirmed = on_confirmed
        self.on_close = on_close
        self.state = None
        self._neglected_timer = None
        self._auto_close_timer = None
        self._anim = None

        self.win = tk.Toplevel(parent)
        self.win.withdraw()
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)

        # 卡片式背景：米白+淡橙边框
        self.win.configure(bg="#FFF8F0")

        outer = tk.Frame(self.win, bg="#FFE4C4", bd=0)
        outer.pack(fill="both", expand=True, padx=3, pady=3)

        inner = tk.Frame(outer, bg="#FFFCF7", bd=0)
        inner.pack(fill="both", expand=True, padx=12, pady=10)

        # 意图标签
        self.intent_label = tk.Label(
            inner, text="", font=("Microsoft YaHei", 9, "bold"),
            bg="#FFF3E0", fg="#D2691E", anchor="center",
            padx=10, pady=3
        )

        # GIF + 文字 行
        row = tk.Frame(inner, bg="#FFFCF7")
        row.pack(fill="x", pady=(6, 0))

        self.gif_label = tk.Label(row, bg="#FFFCF7", width=8, height=5)
        self.gif_label.pack(side="left", padx=(0, 10))

        self.msg_label = tk.Label(
            row, text="", wraplength=160, justify="left",
            font=("Microsoft YaHei", 12), bg="#FFFCF7", fg="#4A3728", anchor="w"
        )
        self.msg_label.pack(side="left", fill="both", expand=True)

        # 确认按钮：胶囊形状
        self.btn = tk.Button(
            inner, text="好的！", font=("Microsoft YaHei", 11),
            bg="#FFAB91", fg="white", relief="flat", cursor="hand2",
            command=self._on_confirm
        )
        self.btn.pack(pady=(10, 0))

        self.win.bind("<Button-1>", lambda e: self._on_confirm())

    def show_reminder(self, gif_key, message, intent=None):
        if self._anim:
            self._anim.stop()
        for t in [self._neglected_timer, self._auto_close_timer]:
            if t:
                self.win.after_cancel(t)

        self.state = "reminder"
        filepath = pick_gif(gif_key)
        self._anim = GifAnimator(self.gif_label, filepath)
        self._anim.start()

        if intent:
            self.intent_label.config(text=intent)
            self.intent_label.pack(fill="x")
        else:
            self.intent_label.pack_forget()

        self.msg_label.config(text=message)
        self.btn.pack(pady=(10, 0))
        self._neglected_timer = self.win.after(120000, self._to_neglected)
        self._move_to_pet()
        self.win.deiconify()

    def _to_neglected(self):
        self.state = "neglected"
        if self._anim:
            self._anim.stop()
        filepath = pick_gif("adorable")
        self._anim = GifAnimator(self.gif_label, filepath)
        self._anim.start()
        self.msg_label.config(text="没人理，可怜～")
        self.intent_label.pack_forget()
        self.btn.pack_forget()
        self._auto_close_timer = self.win.after(60000, self._auto_close)

    def _on_confirm(self):
        self.state = "confirmed"
        if self._anim:
            self._anim.stop()
        for t in [self._neglected_timer, self._auto_close_timer]:
            if t:
                self.win.after_cancel(t)
        filepath = pick_gif("cute")
        self._anim = GifAnimator(self.gif_label, filepath)
        self._anim.start()
        self.msg_label.config(text="真棒！")
        self.intent_label.pack_forget()
        self.btn.pack_forget()
        # 5秒后自动关闭
        self._auto_close_timer = self.win.after(5000, self._auto_close)
        self.on_confirmed()

    def _auto_close(self):
        if self._anim:
            self._anim.stop()
        self.win.withdraw()
        if self.on_close:
            self.on_close()

    def _move_to_pet(self):
        pos = self.get_pet_pos()
        if pos:
            x = pos[0] + PET_SIZE + 10
            y = pos[1]
            sw, sh = get_screen_size()
            x = min(x, sw - self.win.winfo_width() - 5)
            y = min(y, sh - self.win.winfo_height() - 5)
            self.win.geometry(f"+{x}+{y}")

    def update_position(self):
        if self.win.winfo_viewable():
            self._move_to_pet()


class PetWindow:
    def __init__(self, get_next_reminder):
        self.get_next_reminder = get_next_reminder
        self._drag_data = {"x": 0, "y": 0}

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-transparentcolor", "white")
        self.root.attributes("-topmost", True)

        self.root.bind("<Button-1>", self._on_drag_start)
        self.root.bind("<B1-Motion>", self._on_drag_motion)

        bg = tk.Label(self.root, bg="white")
        bg.pack()

        self.gif_label = tk.Label(bg, bg="white", width=PET_SIZE, height=PET_SIZE)
        self.gif_label.pack()

        self.bubble = BubbleWindow(self.root, self._get_pos, self._on_bubble_confirmed, self.hide)
        self.countdown = CountdownPanel(self.root, get_next_reminder, self)

        # 悬停提示
        self._tooltip = tk.Toplevel(self.root)
        self._tooltip.withdraw()
        self._tooltip.overrideredirect(True)
        self._tooltip.attributes("-topmost", True)
        self._tooltip.configure(bg="#F5F0EB")
        tip = tk.Label(
            self._tooltip, text="我是噜噜，水豚一枚～",
            font=("Microsoft YaHei", 9), bg="#F5F0EB", fg="#8D6E63",
            padx=8, pady=4
        )
        tip.pack()
        self.root.bind("<Enter>", self._on_hover_enter)
        self.root.bind("<Leave>", self._on_hover_leave)

        self._anim = GifAnimator(self.gif_label, pick_gif("cute"))
        self._anim.start()
        self._drag_frame = 0

    def play_start_gif(self):
        if self._anim:
            self._anim.stop()
        self._anim = GifAnimator(self.gif_label, pick_gif("i am coming"))
        self._anim.start()

    def play_default(self):
        if self._anim:
            self._anim.stop()
        self._anim = GifAnimator(self.gif_label, pick_gif("cute"))
        self._anim.start()

    def play_gif(self, gif_key):
        if self._anim:
            self._anim.stop()
        self._anim = GifAnimator(self.gif_label, pick_gif(gif_key))
        self._anim.start()

    def show_bubble(self, gif_key, message, intent=None):
        # 气泡显示时，倒计时保持在原位不动
        self.bubble.show_reminder(gif_key, message, intent)

    def _on_bubble_confirmed(self):
        self.play_default()

    def _get_pos(self):
        return (self.root.winfo_x(), self.root.winfo_y())

    def _on_drag_start(self, event):
        self._drag_data["x"] = event.x
        self._drag_data["y"] = event.y

    def _on_drag_motion(self, event):
        x = self.root.winfo_x() + (event.x - self._drag_data["x"])
        y = self.root.winfo_y() + (event.y - self._drag_data["y"])
        self.root.geometry(f"+{x}+{y}")
        # 节流：每10帧才更新一次倒计时位置
        self._drag_frame = getattr(self, '_drag_frame', 0) + 1
        if self._drag_frame >= 10:
            self._drag_frame = 0
            self.countdown.update_position()

    def _on_hover_enter(self, event):
        x = self.root.winfo_x() + PET_SIZE // 2
        y = self.root.winfo_y() - 30
        self._tooltip.geometry(f"+{x}+{y}")
        self._tooltip.deiconify()

    def _on_hover_leave(self, event):
        self._tooltip.withdraw()

    def show(self):
        self.root.deiconify()
        self.countdown.update_position()

    def hide(self):
        self.root.withdraw()
        self.countdown.show_top_right()

    def run_mainloop(self):
        self.root.mainloop()