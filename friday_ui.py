import math
import threading
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

from friday_paths import LOGO_ICO_PATH, LOGO_PATH


class FridayUI:
    def __init__(self):
        self.root = None
        self.canvas = None
        self.visible = False
        self.anim_angle = 0
        self.pulse = 0
        self.status_var = None
        self.sub_var = None
        self.orbs = []
        self.logo_image = None
        self.logo_photo = None

        self.BG = "#0a0a0f"
        self.ACCENT = "#00d4ff"
        self.ACCENT2 = "#7b2fff"
        self.WHITE = "#e8f4fd"
        self.DIM = "#3a4a5a"

    def _build(self):
        self.root = tk.Tk()
        self.root.title("FRIDAY")
        self.root.configure(bg=self.BG)
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)

        width, height = 600, 400
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self._load_logo()

        self.canvas = tk.Canvas(
            self.root,
            width=width,
            height=height,
            bg=self.BG,
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)

        close_btn = tk.Label(
            self.root,
            text="X",
            fg=self.DIM,
            bg=self.BG,
            font=("Arial", 12),
            cursor="hand2",
        )
        close_btn.place(x=575, y=10)
        close_btn.bind("<Button-1>", lambda _: self.hide())

        self.status_var = tk.StringVar(value="INITIALIZING")
        self.sub_var = tk.StringVar(value="Loading systems...")

        self._draw_static()
        self._animate()
        self.root.mainloop()

    def _load_logo(self):
        logo_path = Path(LOGO_PATH)
        icon_path = Path(LOGO_ICO_PATH)
        if not logo_path.exists():
            return

        try:
            image = Image.open(logo_path).convert("RGBA")
            image.thumbnail((180, 180), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(image)
            self.logo_image = self.logo_photo

            if icon_path.exists():
                try:
                    self.root.iconbitmap(default=str(icon_path))
                except tk.TclError:
                    pass
            self.root.iconphoto(False, self.logo_photo)
        except Exception:
            self.logo_image = None
            self.logo_photo = None

    def _draw_static(self):
        width, height = 600, 400
        canvas = self.canvas

        canvas.create_rectangle(2, 2, width - 2, height - 2, outline=self.ACCENT, width=1)
        canvas.create_rectangle(5, 5, width - 5, height - 5, outline=self.ACCENT2, width=1)

        size = 20
        for x1, y1, x2, y2 in [
            (2, 2, size, 2),
            (2, 2, 2, size),
            (width - size, 2, width - 2, 2),
            (width - 2, 2, width - 2, size),
            (2, height - size, 2, height - 2),
            (2, height - 2, size, height - 2),
            (width - size, height - 2, width - 2, height - 2),
            (width - 2, height - size, width - 2, height - 2),
        ]:
            canvas.create_line(x1, y1, x2, y2, fill=self.ACCENT, width=2)

        if self.logo_image:
            canvas.create_image(300, 92, image=self.logo_image)
            canvas.create_text(
                300,
                196,
                text="PERSONAL AI - LOKESH",
                font=("Courier", 10),
                fill=self.DIM,
            )
            canvas.create_line(50, 211, 550, 211, fill=self.DIM, width=1)
        else:
            canvas.create_oval(270, 20, 330, 80, outline=self.ACCENT, width=2)
            canvas.create_text(300, 50, text="F", font=("Courier", 28, "bold"), fill=self.ACCENT)
            canvas.create_text(
                300,
                78,
                text="F R I D A Y",
                font=("Courier", 32, "bold"),
                fill=self.WHITE,
            )
            canvas.create_text(
                300,
                110,
                text="PERSONAL AI - LOKESH",
                font=("Courier", 10),
                fill=self.DIM,
            )
            canvas.create_line(50, 125, 550, 125, fill=self.DIM, width=1)

        self.status_label = canvas.create_text(
            300,
            310,
            text="INITIALIZING",
            font=("Courier", 14, "bold"),
            fill=self.ACCENT,
        )
        self.sub_label = canvas.create_text(
            300,
            335,
            text="Loading systems...",
            font=("Courier", 9),
            fill=self.DIM,
        )

        canvas.create_line(50, 355, 550, 355, fill=self.DIM, width=1)
        canvas.create_text(
            300,
            375,
            text="SAY 'HEY FRIDAY' TO BEGIN",
            font=("Courier", 9),
            fill=self.DIM,
        )

    def _animate(self):
        if not self.root:
            return

        canvas = self.canvas
        canvas.delete("anim")

        cx, cy = 300, 210
        self.anim_angle += 2
        self.pulse += 0.05
        angle_offset = self.anim_angle

        for index in range(0, 360, 30):
            angle = math.radians(index + angle_offset)
            radius = 85
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            alpha = abs(math.sin(math.radians(index + angle_offset)))
            color = self._blend(self.ACCENT, self.BG, alpha)
            canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline="", tags="anim")

        for index in range(0, 360, 45):
            angle = math.radians(index - angle_offset * 1.5)
            radius = 60
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            alpha = abs(math.cos(math.radians(index + angle_offset)))
            color = self._blend(self.ACCENT2, self.BG, alpha)
            canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill=color, outline="", tags="anim")

        pulse_r = 25 + 5 * math.sin(self.pulse)
        canvas.create_oval(
            cx - pulse_r,
            cy - pulse_r,
            cx + pulse_r,
            cy + pulse_r,
            fill=self.BG,
            outline=self.ACCENT,
            width=2,
            tags="anim",
        )
        canvas.create_oval(cx - 8, cy - 8, cx + 8, cy + 8, fill=self.ACCENT, outline="", tags="anim")

        for index in range(0, 360, 60):
            angle = math.radians(index + angle_offset)
            x2 = cx + 60 * math.cos(angle)
            y2 = cy + 60 * math.sin(angle)
            canvas.create_line(cx, cy, x2, y2, fill=self.DIM, width=1, tags="anim")

        self.root.after(16, self._animate)

    def _blend(self, hex1, hex2, t):
        try:
            r1, g1, b1 = int(hex1[1:3], 16), int(hex1[3:5], 16), int(hex1[5:7], 16)
            r2, g2, b2 = int(hex2[1:3], 16), int(hex2[3:5], 16), int(hex2[5:7], 16)
            r = int(r1 * t + r2 * (1 - t))
            g = int(g1 * t + g2 * (1 - t))
            b = int(b1 * t + b2 * (1 - t))
            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return hex1

    def update_status(self, status, sub=""):
        if self.canvas:
            self.canvas.itemconfig(self.status_label, text=status.upper())
            self.canvas.itemconfig(self.sub_label, text=sub)

    def show(self, status="READY", sub="Listening..."):
        if self.visible:
            self.update_status(status, sub)
            return
        self.visible = True
        threading.Thread(target=self._build, daemon=True).start()

    def hide(self):
        self.visible = False
        if self.root:
            self.root.quit()
            self.root.destroy()
            self.root = None
            self.canvas = None
