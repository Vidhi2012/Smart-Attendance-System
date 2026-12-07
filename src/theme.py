"""
Shared visual theme for the AI Smart Attendance System.

A clean, modern "SaaS dashboard" look: white / slate surfaces, a confident blue
primary colour, an amber accent and one sans-serif family throughout.

LIGHT AND DARK THEMES
---------------------
Every colour below is a (light, dark) tuple. CustomTkinter picks the right half
automatically, so a single call to ``set_mode()`` re-colours every window.
Each screen shows a theme toggle (``ThemeToggle`` / ``add_floating_toggle``);
the choice is saved to ``theme_pref.json`` so the next window opens in the same
theme, and the app starts in the theme you used last.

Every screen imports its colours and fonts from here, so the look of the
whole application can be changed in this single file.
"""

import json
import math
import os
import sys
import tkinter as tk

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFilter, ImageTk


# =========================================================
# THEME MODE (persisted between windows / launches)
# =========================================================

_PREF_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "theme_pref.json")
_listeners = []


def _load_mode():
    try:
        with open(_PREF_FILE, "r", encoding="utf-8") as handle:
            mode = str(json.load(handle).get("mode", "light")).lower()
        return mode if mode in ("light", "dark") else "light"
    except Exception:
        return "light"


def _save_mode(mode):
    try:
        with open(_PREF_FILE, "w", encoding="utf-8") as handle:
            json.dump({"mode": mode}, handle)
    except Exception:
        pass


ctk.set_default_color_theme("blue")
ctk.set_appearance_mode(_load_mode())


def is_dark():
    return ctk.get_appearance_mode() == "Dark"


def pick(color):
    """Resolve a (light, dark) tuple to the colour for the current mode.
    Needed only for plain tkinter / ttk / OpenCV, which cannot take tuples."""
    if isinstance(color, (tuple, list)):
        return color[1] if is_dark() else color[0]
    return color


def on_theme_change(callback):
    """Register a function to run after the theme mode changes."""
    _listeners.append(callback)


def set_mode(mode):
    mode = "dark" if str(mode).lower() == "dark" else "light"
    ctk.set_appearance_mode(mode)
    _save_mode(mode)
    for callback in list(_listeners):
        try:
            callback()
        except Exception:
            pass


def toggle_mode():
    set_mode("light" if is_dark() else "dark")


# =========================================================
# TYPOGRAPHY
# =========================================================

if sys.platform.startswith("win"):
    FONT_BODY = "Segoe UI"
elif sys.platform == "darwin":
    FONT_BODY = "Helvetica Neue"
else:
    FONT_BODY = "DejaVu Sans"

FONT_HEAD = FONT_BODY          # one clean sans-serif family everywhere


# =========================================================
# CORE PALETTE   (light, dark)
# =========================================================

BG_COLOR = ("#F4F7FC", "#0B1120")       # page background
WHITE = ("#FFFFFF", "#121A2E")          # card / surface
NAV_BG = ("#FFFFFF", "#0F172A")         # top navigation bar
INK = ("#0F172A", "#F1F5F9")            # headings / strongest text
TINT = ("#EAF1FF", "#1A2744")           # soft blue panel, hover rows
BORDER_COLOR = ("#E2E8F0", "#27324A")   # hairline borders

PRIMARY = ("#2563EB", "#3B82F6")        # primary buttons
PRIMARY_HOVER = ("#1D4ED8", "#2563EB")
PRIMARY_DARK = ("#1E3A8A", "#1D4ED8")
PRIMARY_LIGHT = ("#60A5FA", "#93C5FD")

GOLD = ("#F59E0B", "#FBBF24")          # accent (amber)
GOLD_DEEP = ("#B45309", "#FBBF24")     # accent readable as text on surfaces
GOLD_LIGHT = ("#FCD34D", "#FCD34D")    # accent readable on the blue hero

ON_PRIMARY = "#FFFFFF"                  # text on coloured buttons / hero
HERO_BG = ("#1D4ED8", "#14275A")        # hero panel
HERO_SOFT = ("#2F63E6", "#1E3A78")      # chips / hovers on the hero
HERO_TEXT = ("#DBEAFE", "#BFD3F5")      # body copy on the hero

TEXT_COLOR = ("#1E293B", "#E2E8F0")
MUTED_TEXT = ("#64748B", "#94A3B8")
PLACEHOLDER = ("#94A3B8", "#64748B")

SUCCESS = ("#15803D", "#4ADE80")
LIGHT_GREEN = ("#DCFCE7", "#14301F")
DANGER = ("#DC2626", "#F87171")
LIGHT_RED = ("#FEE2E2", "#3B1A1F")
WARNING = ("#B45309", "#FBBF24")
LIGHT_AMBER = ("#FEF3C7", "#33280F")

LIGHT_GREY = ("#F1F5F9", "#1B2438")
GREY_HOVER = ("#E2E8F0", "#263149")
DARK_GREY = ("#334155", "#CBD5E1")
DARK_HOVER = ("#1E3A8A", "#1D4ED8")

# Aliases used by individual screens
GREEN = SUCCESS
RED = DANGER
BLUE = ("#2563EB", "#60A5FA")
ORANGE = ("#EA580C", "#FB923C")

BACKGROUND = BG_COLOR
TEXT = TEXT_COLOR
TEXT_LIGHT = MUTED_TEXT
BORDER = BORDER_COLOR
ERROR = DANGER


# =========================================================
# OPENCV (BGR) COLOURS FOR CAMERA OVERLAYS  (fixed - drawn on video)
# =========================================================

def _bgr(hex_color):
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    return (b, g, r)


CV_GOLD = _bgr("#F59E0B")
CV_GOLD_LIGHT = _bgr("#FCD34D")
CV_INK = _bgr("#0F172A")
CV_IVORY = _bgr("#F4F7FC")
CV_OK = _bgr("#22C55E")
CV_BAD = _bgr("#EF4444")
CV_WARN = _bgr("#F59E0B")
CV_WHITE = (255, 255, 255)


# =========================================================
# MODERN UI HELPERS (gradients, toggle, motion)
# =========================================================

def _rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def _lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def gradient_image(width, height, stops, vertical=False):
    """Linear gradient through `stops` (hex colours or (light, dark) tuples)."""
    width, height = max(1, int(width)), max(1, int(height))
    stops = [_rgb(pick(s)) for s in stops]
    length = height if vertical else width
    strip = Image.new("RGB", (1, length) if vertical else (length, 1))
    segments = len(stops) - 1
    for i in range(length):
        pos = (i / max(1, length - 1)) * segments
        k = min(int(pos), segments - 1)
        strip.putpixel((0, i) if vertical else (i, 0),
                       _lerp(stops[k], stops[k + 1], pos - k))
    return strip.resize((width, height))


class GradientLine(tk.Canvas):
    """A thin, full-width gradient rule. Re-colours itself on theme change."""

    def __init__(self, parent, height=3, stops=None, bg=BG_COLOR):
        super().__init__(parent, height=height, bg=pick(bg),
                         highlightthickness=0, bd=0)
        self._bg = bg
        self._stops = stops or [PRIMARY, PRIMARY_LIGHT, PRIMARY]
        self._photo = None
        self._after = None
        self._size = (1, height)
        self.bind("<Configure>", self._schedule)
        self._listener = self._recolour
        on_theme_change(self._listener)
        self.bind("<Destroy>", self._forget, add="+")

    def _forget(self, _event=None):
        try:
            _listeners.remove(self._listener)
        except ValueError:
            pass

    def _recolour(self):
        try:
            self.configure(bg=pick(self._bg))
            self._draw(*self._size)
        except Exception:
            pass

    def _schedule(self, event):
        self._size = (event.width, event.height)
        if self._after:
            self.after_cancel(self._after)
        self._after = self.after(30, lambda: self._draw(event.width, event.height))

    def _draw(self, w, h):
        self._after = None
        self._photo = ImageTk.PhotoImage(gradient_image(w, h, self._stops))
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=self._photo)


def gold_rule(parent, height=3, bg=BG_COLOR):
    return GradientLine(parent, height=height, bg=bg)


def card_accent(card, inset=22, height=3):
    """Place a short accent gradient stripe along the top edge of a card."""
    line = GradientLine(card, height=height,
                        stops=[PRIMARY, PRIMARY_LIGHT, WHITE], bg=WHITE)
    line.place(x=inset, y=0, relwidth=1.0, width=-2 * inset)
    return line


class ThemeToggle(ctk.CTkButton):
    """Pill button that switches between the light and dark theme."""

    def __init__(self, parent, **kwargs):
        options = dict(
            width=104, height=34, corner_radius=17,
            fg_color=("#EEF2FF", "#1E293B"),
            hover_color=("#DCE6FF", "#2B3A55"),
            text_color=("#1E3A8A", "#F1F5F9"),
            border_width=1, border_color=BORDER_COLOR,
            font=(FONT_BODY, 12, "bold"),
            command=self._flip,
        )
        options.update(kwargs)
        super().__init__(parent, text=self._label(), **options)
        self._listener = self._refresh
        on_theme_change(self._listener)
        self.bind("<Destroy>", self._forget, add="+")

    @staticmethod
    def _label():
        return "\u2600  Light" if is_dark() else "\u263E  Dark"

    def _flip(self):
        toggle_mode()

    def _refresh(self):
        try:
            self.configure(text=self._label())
        except Exception:
            pass

    def _forget(self, _event=None):
        try:
            _listeners.remove(self._listener)
        except ValueError:
            pass


def add_floating_toggle(window, x=-22, y=14):
    """Pin a theme toggle to the top-right corner of `window`."""
    button = ThemeToggle(window)
    button.place(relx=1.0, x=x, y=y, anchor="ne")
    button.lift()
    return button


def fade_in(window, duration=450, steps=18):
    """Smoothly fade a window in on start-up (silently skipped if unsupported)."""
    try:
        window.attributes("-alpha", 0.0)
    except Exception:
        return

    def step(i=0):
        try:
            window.attributes("-alpha", min(1.0, (i + 1) / steps))
        except Exception:
            return
        if i + 1 < steps:
            window.after(max(1, duration // steps), lambda: step(i + 1))

    window.after(40, step)


def pulse(widget, color_a=GOLD, color_b=GOLD_LIGHT, period=900, attr="text_color"):
    """Gently pulse a CTk widget's colour (used for 'LIVE' indicators)."""
    state = {"on": True}

    def tick():
        try:
            widget.configure(**{attr: color_a if state["on"] else color_b})
        except Exception:
            return
        state["on"] = not state["on"]
        widget.after(period // 2, tick)

    tick()


# Fixed colours for the always-dark scanner illustration
_S_ACCENT = "#FBBF24"
_S_ACCENT_SOFT = "#FDE68A"


class ScannerCanvas(tk.Canvas):
    """Animated 'face scan' illustration: glowing backdrop, silhouette,
    corner brackets, a sweeping scan beam and a live match readout.
    It sits on the blue hero panel and looks the same in both themes."""

    def __init__(self, parent, width=350, height=320, bg="#0E1B45"):
        super().__init__(parent, width=width, height=height, bg=pick(bg),
                         highlightthickness=0, bd=0)
        self.w, self.h = width, height
        self._t = 0.0
        self._running = True
        self._build_backdrop()
        self._build_overlay()
        self.bind("<Destroy>", lambda e: setattr(self, "_running", False))
        self._animate()

    # ---- static art -------------------------------------------------
    def _build_backdrop(self):
        w, h = self.w, self.h
        base = gradient_image(w, h, ["#1E3A8A", "#13235A", "#1B1B5E"], vertical=True)
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(glow)
        d.ellipse((w * 0.15, h * 0.05, w * 0.85, h * 0.75), fill=(59, 130, 246, 120))
        d.ellipse((w * 0.55, h * 0.55, w * 1.1, h * 1.1), fill=(139, 92, 246, 80))
        glow = glow.filter(ImageFilter.GaussianBlur(38))
        base = base.convert("RGBA")
        base.alpha_composite(glow)

        sil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        s = ImageDraw.Draw(sil)
        cx = w / 2
        s.ellipse((cx - 52, h * 0.20, cx + 52, h * 0.20 + 128), fill=(255, 255, 255, 34),
                  outline=(191, 219, 254, 160), width=2)
        s.pieslice((cx - 98, h * 0.20 + 124, cx + 98, h * 0.20 + 124 + 190),
                   180, 360, fill=(255, 255, 255, 26), outline=(191, 219, 254, 120), width=2)
        for ex in (cx - 20, cx + 20):
            s.ellipse((ex - 5, h * 0.20 + 52, ex + 5, h * 0.20 + 60), fill=(191, 219, 254, 200))
        base.alpha_composite(sil)
        self._bg = ImageTk.PhotoImage(base.convert("RGB"))
        self.create_image(0, 0, anchor="nw", image=self._bg)

    def _build_overlay(self):
        w, h = self.w, self.h
        m, L = 26, 34
        for (x, y, dx, dy) in ((m, m, 1, 1), (w - m, m, -1, 1),
                               (m, h - m - 34, 1, -1), (w - m, h - m - 34, -1, -1)):
            self.create_line(x, y + dy * L, x, y, x + dx * L, y,
                             fill=_S_ACCENT, width=3, capstyle="round", joinstyle="round")
        self.beam_halo = self.create_line(m, 0, w - m, 0, fill="#27357A", width=22)
        self.beam_glow = self.create_line(m, 0, w - m, 0, fill="#6B5B2E", width=9)
        self.beam = self.create_line(m, 0, w - m, 0, fill=_S_ACCENT_SOFT, width=2)
        self.chip_bg = self.create_rectangle(0, 0, 0, 0, fill="#0F172A",
                                             outline=_S_ACCENT, width=1)
        self.chip_text = self.create_text(w / 2, h - 30, text="", fill=_S_ACCENT_SOFT,
                                          font=(FONT_BODY, 10, "bold"))
        self.dots = [self.create_oval(0, 0, 0, 0, fill=_S_ACCENT_SOFT, width=0)
                     for _ in range(14)]

    # ---- motion -----------------------------------------------------
    def _animate(self):
        if not self._running:
            return
        self._t += 0.016
        w, h = self.w, self.h
        top, bottom = 34, h - 70
        phase = (math.sin(self._t * 1.7) + 1) / 2
        y = top + (bottom - top) * phase
        self.coords(self.beam, 26, y, w - 26, y)
        self.coords(self.beam_glow, 26, y, w - 26, y)
        self.coords(self.beam_halo, 26, y, w - 26, y)

        cycle = int(self._t * 1.7 / math.pi) % 3
        label = ("SCANNING\u2026", "ANALYSING FACE\u2026", "MATCH VERIFIED  \u2713")[cycle]
        self.itemconfigure(self.chip_text, text=label,
                           fill=("#86EFAC" if cycle == 2 else _S_ACCENT_SOFT))
        x1, y1, x2, y2 = self.bbox(self.chip_text)
        self.coords(self.chip_bg, x1 - 14, y1 - 6, x2 + 14, y2 + 6)

        for i, dot in enumerate(self.dots):
            ang = self._t * (0.4 + (i % 5) * 0.12) + i * 1.9
            rx, ry = 70 + (i % 4) * 26, 55 + (i % 3) * 30
            px = w / 2 + math.cos(ang) * rx
            py = h * 0.38 + math.sin(ang * 1.3) * ry
            r = 1.5 + (i % 3)
            self.coords(dot, px - r, py - r, px + r, py + r)
        self.after(33, self._animate)


# =========================================================
# WINDOW SIZING (fit any screen, behave like a normal app)
# =========================================================

def maximize(window, delay=150):
    """Open a main window maximised, like a regular desktop application."""
    def go():
        try:
            window.state("zoomed")                    # Windows / macOS
        except Exception:
            try:
                window.attributes("-zoomed", True)    # Linux
            except Exception:
                pass
    window.after(delay, go)


def fit_geometry(window, width, height, parent=None, margin=90):
    """Size a dialog to `width` x `height`, but never taller/wider than the
    screen (margin leaves room for the taskbar), centred on screen."""
    window.update_idletasks()
    sw, sh = window.winfo_screenwidth(), window.winfo_screenheight()
    width = min(width, sw - 40)
    height = min(height, sh - margin)
    x = max(0, (sw - width) // 2)
    y = max(0, (sh - height) // 2 - 15)
    window.geometry(f"{width}x{height}+{x}+{y}")
    return width, height


def cascade_path(name):
    """Locate an OpenCV Haar cascade file across OpenCV versions/installs."""
    import os
    import cv2
    folders = []
    try:
        folders.append(cv2.data.haarcascades)
    except Exception:
        pass
    pkg = os.path.dirname(cv2.__file__)
    folders += [os.path.join(pkg, "data"), pkg]
    for folder in folders:
        path = os.path.join(folder, name)
        if os.path.exists(path):
            return path
    raise RuntimeError(f"OpenCV data file {name} not found. "
                       "Reinstall with: pip install opencv-python==4.10.0.84")