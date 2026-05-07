import math
import threading
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

from friday_paths import APP_NAME, LOGO_ICO_PATH, LOGO_PATH


class FridayAgentUI:
    def __init__(self):
        self.root = None
        self.canvas = None
        self.visible = False
        self.anim_angle = 0
        self.pulse = 0
        self.logo_photo = None
        self.status_label = None
        self.sub_label = None
        self.connector_label = None
        self.pending_status = ("INITIALIZING", "Loading systems...")
        self.pending_connectors = ["Connectors will appear here"]

        self.bg = "#070b14"
        self.panel = "#0e1728"
        self.panel2 = "#111d33"
        self.accent = "#4ea3ff"
        self.accent2 = "#8f7bff"
        self.text = "#ecf4ff"
        self.dim = "#85a0c8"
        self.grid = "#1b2b47"

    def _build(self):
        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.configure(bg=self.bg)
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)

        width, height = 960, 540
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - width) // 2
        y = (sh - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self._load_logo()

        self.canvas = tk.Canvas(self.root, width=width, height=height, bg=self.bg, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        close_btn = tk.Label(self.root, text="X", fg=self.dim, bg=self.bg, font=("Segoe UI", 12, "bold"), cursor="hand2")
        close_btn.place(x=925, y=12)
        close_btn.bind("<Button-1>", lambda _: self.hide())

        self._draw_static()
        self._animate()
        self.root.mainloop()

    def _load_logo(self):
        try:
            image = Image.open(Path(LOGO_PATH)).convert("RGBA")
            image.thumbnail((140, 140), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(image)
            if Path(LOGO_ICO_PATH).exists():
                try:
                    self.root.iconbitmap(default=str(LOGO_ICO_PATH))
                except tk.TclError:
                    pass
            self.root.iconphoto(False, self.logo_photo)
        except Exception:
            self.logo_photo = None

    def _draw_static(self):
        c = self.canvas
        w, h = 960, 540

        c.create_rectangle(0, 0, w, h, fill=self.bg, outline="")
        c.create_oval(-120, -60, 420, 360, fill="#0f1b33", outline="")
        c.create_oval(620, -110, 1140, 320, fill="#101a2f", outline="")
        c.create_rectangle(40, 40, 920, 500, outline=self.grid, width=1)
        c.create_rectangle(46, 46, 914, 494, outline=self.panel2, width=1)

        header_y = 98
        if self.logo_photo:
            c.create_image(108, 96, image=self.logo_photo)
        c.create_text(220, 82, text=APP_NAME.upper(), fill=self.text, font=("Segoe UI", 28, "bold"), anchor="w")
        c.create_text(220, 118, text="Personal AI with connectors", fill=self.dim, font=("Segoe UI", 11), anchor="w")

        c.create_line(80, 150, 880, 150, fill=self.grid, width=1)

        self.status_label = c.create_text(72, 190, text=self.pending_status[0], fill=self.accent, font=("Segoe UI", 15, "bold"), anchor="w")
        self.sub_label = c.create_text(72, 218, text=self.pending_status[1], fill=self.dim, font=("Segoe UI", 10), anchor="w")

        c.create_rectangle(60, 255, 300, 460, fill=self.panel, outline=self.grid, width=1)
        c.create_text(80, 275, text="LIVE STATUS", fill=self.text, font=("Segoe UI", 13, "bold"), anchor="w")
        self.connector_label = c.create_text(
            80,
            305,
            text="\n".join(self.pending_connectors),
            fill=self.dim,
            font=("Consolas", 10),
            anchor="nw",
            width=200,
        )

        c.create_rectangle(330, 255, 630, 460, fill=self.panel, outline=self.grid, width=1)
        c.create_text(480, 286, text="Friday Agent Core", fill=self.text, font=("Segoe UI", 15, "bold"))
        c.create_text(480, 318, text="Voice wake-up\nMemory\nLLM fallback\nConnector routing", fill=self.dim, font=("Segoe UI", 11), justify="center")

        c.create_rectangle(660, 255, 900, 460, fill=self.panel, outline=self.grid, width=1)
        c.create_text(680, 275, text="CONNECTORS", fill=self.text, font=("Segoe UI", 13, "bold"), anchor="w")
        c.create_text(
            680,
            305,
            text="Gmail\nGoogle Takeout\nCalendar\nContacts\nDrive\nTasks\nSearch\nYouTube\nWhatsApp\nFiles",
            fill=self.dim,
            font=("Segoe UI", 10),
            anchor="nw",
        )

        c.create_line(80, 490, 880, 490, fill=self.grid, width=1)
        c.create_text(480, 510, text="Say 'Hey Friday' or connect your Google Takeout", fill=self.dim, font=("Segoe UI", 10))

    def _animate(self):
        if not self.root:
            return

        c = self.canvas
        c.delete("anim")

        cx, cy = 480, 360
        self.anim_angle += 2
        self.pulse += 0.04

        for i in range(0, 360, 30):
            angle = math.radians(i + self.anim_angle)
            x = cx + 110 * math.cos(angle)
            y = cy + 80 * math.sin(angle)
            alpha = abs(math.sin(math.radians(i + self.anim_angle)))
            color = self._blend(self.accent, self.bg, alpha)
            c.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline="", tags="anim")

        pulse_r = 28 + 6 * math.sin(self.pulse)
        c.create_oval(cx - pulse_r, cy - pulse_r, cx + pulse_r, cy + pulse_r, fill=self.bg, outline=self.accent, width=2, tags="anim")
        c.create_oval(cx - 8, cy - 8, cx + 8, cy + 8, fill=self.accent, outline="", tags="anim")
        c.create_line(cx - 70, cy, cx + 70, cy, fill=self.grid, width=1, tags="anim")
        c.create_line(cx, cy - 70, cx, cy + 70, fill=self.grid, width=1, tags="anim")

        self.root.after(16, self._animate)

    def _blend(self, hex1, hex2, t):
        r1, g1, b1 = int(hex1[1:3], 16), int(hex1[3:5], 16), int(hex1[5:7], 16)
        r2, g2, b2 = int(hex2[1:3], 16), int(hex2[3:5], 16), int(hex2[5:7], 16)
        return f"#{int(r1*t + r2*(1-t)):02x}{int(g1*t + g2*(1-t)):02x}{int(b1*t + b2*(1-t)):02x}"

    def update_status(self, status, sub=""):
        self.pending_status = (status.upper(), sub)
        if self.canvas:
            self.canvas.itemconfig(self.status_label, text=status.upper())
            self.canvas.itemconfig(self.sub_label, text=sub)

    def update_connectors(self, lines):
        self.pending_connectors = list(lines)
        if self.canvas and self.connector_label:
            self.canvas.itemconfig(self.connector_label, text="\n".join(lines))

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
