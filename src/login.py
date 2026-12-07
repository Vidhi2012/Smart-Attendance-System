import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
if __name__ == "__main__":      # run this file directly -> start the single-window app here
    import shell as _shell
    _shell.run("login")
    raise SystemExit
import shell
import math
import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFilter, ImageTk
from theme import *  # noqa: F401,F403
from theme import _rgb
from tkinter import messagebox
import re
import json
import os
import hashlib
import subprocess
import sys


# =========================================================
# SMART ATTENDANCE - LOGIN & SIGN UP
# =========================================================



# =========================================================
# COLORS
# =========================================================



# =========================================================
# FILE PATHS
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

USER_FILE = os.path.join(
    BASE_DIR,
    "users.json"
)

MAIN_FILE = os.path.join(
    BASE_DIR,
    "main.py"
)


# =========================================================
# CREATE USER FILE
# =========================================================

if not os.path.exists(USER_FILE):
    with open(USER_FILE, "w", encoding="utf-8") as file:
        json.dump([], file, indent=4)


# =========================================================
# USER FUNCTIONS
# =========================================================

def load_users():
    try:
        with open(USER_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list):
            return data

        return []

    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def save_users(users):
    with open(USER_FILE, "w", encoding="utf-8") as file:
        json.dump(
            users,
            file,
            indent=4,
            ensure_ascii=False
        )


def hash_password(password):
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


# =========================================================
# VALIDATION
# =========================================================

def valid_email(email):

    pattern = r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$"

    return re.match(
        pattern,
        email
    ) is not None


def valid_password(password):

    pattern = (
        r"^(?=.*[A-Za-z])"
        r"(?=.*\d)"
        r"(?=.*[^A-Za-z\d])"
        r".{8,}$"
    )

    return re.match(
        pattern,
        password
    ) is not None


def valid_name(name):

    return re.match(
        r"^[A-Za-z ]{2,60}$",
        name
    ) is not None


def valid_user_id(user_id):

    return re.match(
        r"^[A-Za-z0-9_-]{3,20}$",
        user_id
    ) is not None


# =========================================================
# MAIN APPLICATION
# =========================================================

class SmartAttendanceLogin(shell.Page):

    def __init__(self):

        super().__init__()

        self.title(
            "Smart Attendance - Login"
        )

        self.geometry(
            "1040x780"
        )

        self.minsize(
            760,
            640
        )
        maximize(self)

        self.configure(
            fg_color=BACKGROUND
        )

        fade_in(self)

        self.create_ui()

        self.show_login()


    # =====================================================
    # MAIN UI
    # =====================================================

    def create_ui(self):

        # ---- depth-scene canvas (gradient + floating orbs + shadow) ------
        self.canvas = tk.Canvas(
            self,
            highlightthickness=0,
            bd=0,
            bg=pick(BG_COLOR)
        )
        self.canvas.pack(fill="both", expand=True)

        self._mouse = [0.0, 0.0]        # target offset  (-1 .. 1)
        self._ease = [0.0, 0.0]         # eased offset
        self._tick = 0.0
        self._art_after = None
        self._card_w = 440
        self._card_h = 600
        self._W, self._H = 1040, 700

        self._bg_item = self.canvas.create_image(0, 0, anchor="nw")
        self._orb_items = [self.canvas.create_image(0, 0) for _ in range(3)]
        self._shadow_item = self.canvas.create_image(0, 0)
        self._card_img_item = self.canvas.create_image(0, 0)

        # ---- the card ---------------------------------------------------
        self.main_frame = ctk.CTkFrame(
            self.canvas,
            fg_color=WHITE,
            corner_radius=0,
            border_width=0,
            width=self._card_w - 24,
            height=self._card_h - 24
        )
        self.main_frame.pack_propagate(False)
        self._card_item = self.canvas.create_window(
            0, 0, window=self.main_frame, anchor="center"
        )

        # floating 3D badge
        self.badge = tk.Label(self.main_frame, bd=0, highlightthickness=0)
        self.badge.place(relx=0.5, y=22, anchor="n")

        self.right_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent",
            corner_radius=0
        )
        self.right_frame.pack(
            fill="both",
            expand=True,
            padx=34,
            pady=(120, 24)
        )

        # ---- tabs (segmented control) ----------------------------------
        self.tabs_frame = ctk.CTkFrame(
            self.right_frame,
            fg_color=LIGHT_GREY,
            corner_radius=14,
            height=50
        )

        self.tabs_frame.pack(
            fill="x",
            pady=(0, 18)
        )

        tab_font = ctk.CTkFont(family=FONT_BODY, size=13, weight="bold")

        self.login_tab = ctk.CTkButton(
            self.tabs_frame,
            text="Login",
            height=40,
            corner_radius=11,
            fg_color=WHITE,
            hover_color=LIGHT_GREY,
            text_color=PRIMARY,
            font=tab_font,
            command=self.show_login
        )

        self.login_tab.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(5, 2),
            pady=5
        )

        self.signup_tab = ctk.CTkButton(
            self.tabs_frame,
            text="Sign Up",
            height=40,
            corner_radius=11,
            fg_color="transparent",
            hover_color=GREY_HOVER,
            text_color=TEXT_LIGHT,
            font=tab_font,
            command=self.show_signup
        )

        self.signup_tab.pack(
            side="right",
            fill="x",
            expand=True,
            padx=(2, 5),
            pady=5
        )

        # ---- form area -------------------------------------------------
        self.form_frame = ctk.CTkScrollableFrame(
            self.right_frame,
            fg_color="transparent",
            scrollbar_button_color=BORDER_COLOR,
            scrollbar_button_hover_color=MUTED_TEXT
        )

        self.form_frame.pack(
            fill="both",
            expand=True
        )

        # ---- depth interaction -----------------------------------------
        self.canvas.bind("<Configure>", self._on_resize)
        self._motion_id = self.winfo_toplevel().bind(
            "<Motion>", self._on_motion, add="+")
        on_theme_change(self._schedule_art)
        self.bind("<Destroy>", self._cleanup, add="+")
        self._schedule_art()
        self._animate_scene()


    # =====================================================
    # 3D SCENE HELPERS
    # =====================================================

    def _on_resize(self, event):

        self._W, self._H = max(event.width, 2), max(event.height, 2)
        self._card_h = max(540, min(self._H - 90, 700))
        self.main_frame.configure(height=self._card_h - 24)
        self._schedule_art()


    def _cleanup(self, event=None):

        if event is not None and event.widget is not self:
            return
        try:
            _listeners.remove(self._schedule_art)
        except ValueError:
            pass
        try:
            self.winfo_toplevel().unbind("<Motion>", self._motion_id)
        except Exception:
            pass


    def _on_motion(self, event):

        if not self.winfo_exists():
            return

        try:
            x = event.x_root - self.winfo_rootx()
            y = event.y_root - self.winfo_rooty()
            self._mouse[0] = max(-1.0, min(1.0, (x / self._W - 0.5) * 2))
            self._mouse[1] = max(-1.0, min(1.0, (y / self._H - 0.5) * 2))
        except Exception:
            pass


    def _schedule_art(self):

        if self._art_after:
            try:
                self.after_cancel(self._art_after)
            except Exception:
                pass
        self._art_after = self.after(40, self._build_art)


    def _build_art(self):

        self._art_after = None
        self._W = max(self.canvas.winfo_width(), 2)
        self._H = max(self.canvas.winfo_height(), 2)
        self._card_h = max(540, min(self._H - 90, 700))
        self.main_frame.configure(height=self._card_h - 24)
        W, H = self._W, self._H
        dark = is_dark()
        self.canvas.configure(bg=pick(BG_COLOR))

        # background gradient (diagonal feel through 3 stops)
        stops = (["#070B16", "#0F1A3D", "#120F2E"] if dark
                 else ["#DCE7FF", "#F3F0FF", "#D9EBFF"])
        base = gradient_image(W, H, stops, vertical=True)
        self._bg_photo = ImageTk.PhotoImage(base)
        self.canvas.itemconfigure(self._bg_item, image=self._bg_photo)

        # three blurred orbs on different depth layers
        specs = [
            (420, (59, 130, 246), 150 if dark else 120),
            (340, (139, 92, 246), 140 if dark else 105),
            (260, (251, 191, 36), 90 if dark else 110),
        ]
        self._orb_photos = []
        for item, (size, rgb, alpha) in zip(self._orb_items, specs):
            pad = 90
            img = Image.new("RGBA", (size + pad * 2, size + pad * 2), (0, 0, 0, 0))
            ImageDraw.Draw(img).ellipse(
                (pad, pad, pad + size, pad + size), fill=rgb + (alpha,))
            img = img.filter(ImageFilter.GaussianBlur(55))
            photo = ImageTk.PhotoImage(img)
            self._orb_photos.append(photo)
            self.canvas.itemconfigure(item, image=photo)

        # layered card shadow (soft ambient + tighter contact shadow)
        w, h, pad = self._card_w, self._card_h, 110
        shadow = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
        tint = (2, 6, 23) if dark else (30, 41, 110)
        soft = Image.new("RGBA", shadow.size, (0, 0, 0, 0))
        ImageDraw.Draw(soft).rounded_rectangle(
            (pad, pad + 26, pad + w, pad + h + 26), radius=34,
            fill=tint + (150 if dark else 95,))
        soft = soft.filter(ImageFilter.GaussianBlur(34))
        tight = Image.new("RGBA", shadow.size, (0, 0, 0, 0))
        ImageDraw.Draw(tight).rounded_rectangle(
            (pad + 8, pad + 12, pad + w - 8, pad + h + 8), radius=30,
            fill=tint + (120 if dark else 70,))
        tight = tight.filter(ImageFilter.GaussianBlur(12))
        shadow.alpha_composite(soft)
        shadow.alpha_composite(tight)
        self._shadow_photo = ImageTk.PhotoImage(shadow)
        self.canvas.itemconfigure(self._shadow_item, image=self._shadow_photo)

        # the card surface itself: anti-aliased rounded rectangle + hairline border
        k = 3
        cw, ch = w * k, h * k
        card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=30 * k,
                             fill=_rgb(pick(BORDER_COLOR)) + (255,))
        cd.rounded_rectangle((k, k, cw - 1 - k, ch - 1 - k), radius=29 * k,
                             fill=_rgb(pick(WHITE)) + (255,))
        card = card.resize((w, h), Image.LANCZOS)
        self._card_photo = ImageTk.PhotoImage(card)
        self.canvas.itemconfigure(self._card_img_item, image=self._card_photo)

        self._render_badge()
        self._render_toggle()
        self._place_scene()


    def _render_toggle(self):
        """Theme toggle drawn straight on the scene (pill with soft edges)."""

        k, w, h = 3, 112, 36
        fill = (255, 255, 255, 225) if not is_dark() else (30, 41, 59, 235)
        edge = (203, 213, 225, 255) if not is_dark() else (51, 65, 85, 255)
        pill = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius=h * k // 2, fill=edge)
        pd.rounded_rectangle((k, k, w * k - 1 - k, h * k - 1 - k),
                             radius=h * k // 2, fill=fill)
        self._toggle_photo = ImageTk.PhotoImage(pill.resize((w, h), Image.LANCZOS))
        label = "\u2600  Light" if is_dark() else "\u263E  Dark"
        color = "#F1F5F9" if is_dark() else "#1E3A8A"
        if not hasattr(self, "_toggle_img"):
            self._toggle_img = self.canvas.create_image(0, 0, anchor="ne")
            self._toggle_txt = self.canvas.create_text(
                0, 0, font=(FONT_BODY, 11, "bold"))
            for item in (self._toggle_img, self._toggle_txt):
                self.canvas.tag_bind(item, "<Button-1>", lambda e: toggle_mode())
                self.canvas.tag_bind(item, "<Enter>",
                                     lambda e: self.canvas.configure(cursor="hand2"))
                self.canvas.tag_bind(item, "<Leave>",
                                     lambda e: self.canvas.configure(cursor=""))
        self.canvas.itemconfigure(self._toggle_img, image=self._toggle_photo)
        self.canvas.itemconfigure(self._toggle_txt, text=label, fill=color)
        self.canvas.coords(self._toggle_img, self._W - 24, 20)
        self.canvas.coords(self._toggle_txt, self._W - 24 - w / 2, 20 + h / 2)
        self.canvas.tag_raise(self._toggle_img)
        self.canvas.tag_raise(self._toggle_txt)

        # "back to home" link, top-left
        if not hasattr(self, "_home_txt"):
            self._home_txt = self.canvas.create_text(
                28, 38, anchor="w", text="\u2190  Home",
                font=(FONT_BODY, 12, "bold"))
            self.canvas.tag_bind(self._home_txt, "<Button-1>",
                                 lambda e: shell.go("home"))
            self.canvas.tag_bind(self._home_txt, "<Enter>",
                                 lambda e: self.canvas.configure(cursor="hand2"))
            self.canvas.tag_bind(self._home_txt, "<Leave>",
                                 lambda e: self.canvas.configure(cursor=""))
        self.canvas.itemconfigure(
            self._home_txt, fill="#E2E8F0" if is_dark() else "#1E3A8A")
        self.canvas.tag_raise(self._home_txt)


    def _render_badge(self):

        size, scale = 78, 3
        S = size * scale
        card_rgb = _rgb(pick(WHITE))
        img = Image.new("RGBA", (S + 60 * scale // 3, S + 60 * scale // 3),
                        card_rgb + (255,))
        ox = oy = 30 * scale // 3

        # coloured glow under the badge
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse(
            (ox + 10, oy + S - 30, ox + S - 10, oy + S + 10),
            fill=(37, 99, 235, 150))
        glow = glow.filter(ImageFilter.GaussianBlur(14 * scale // 2))
        img.alpha_composite(glow)

        # gradient body
        body = gradient_image(S, S, ["#60A5FA", "#2563EB", "#6D28D9"],
                              vertical=True).convert("RGBA")
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, S - 1, S - 1),
                                               radius=S // 3, fill=255)
        img.paste(body, (ox, oy), mask)

        # glossy highlight (top half) + rim light
        gloss = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(gloss).ellipse((-S // 4, -S // 2, S + S // 4, S // 2),
                                      fill=(255, 255, 255, 70))
        gloss_mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(gloss_mask).rounded_rectangle(
            (0, 0, S - 1, S - 1), radius=S // 3, fill=255)
        gloss.putalpha(Image.composite(gloss.getchannel("A"),
                                       Image.new("L", (S, S), 0), gloss_mask))
        img.alpha_composite(gloss, (ox, oy))
        ImageDraw.Draw(img).rounded_rectangle(
            (ox, oy, ox + S - 1, oy + S - 1), radius=S // 3,
            outline=(255, 255, 255, 110), width=scale)

        # face-scan glyph: corner brackets + head
        d = ImageDraw.Draw(img)
        m, L, wd = S // 4, S // 6, scale * 2
        x0, y0, x1, y1 = ox + m, oy + m, ox + S - m, oy + S - m
        for (x, y, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1),
                               (x0, y1, 1, -1), (x1, y1, -1, -1)):
            d.line((x, y + dy * L, x, y, x + dx * L, y), fill="white", width=wd)
        cx, cy = ox + S // 2, oy + S // 2
        r = S // 11
        d.ellipse((cx - r, cy - r * 2, cx + r, cy), outline="white", width=wd)
        d.arc((cx - r * 2, cy + r // 3, cx + r * 2, cy + r * 3.4),
              200, 340, fill="white", width=wd)

        img = img.resize((img.width // scale * 1, img.height // scale * 1),
                         Image.LANCZOS) if scale > 1 else img
        self._badge_photo = ImageTk.PhotoImage(img.convert("RGB"))
        self.badge.configure(image=self._badge_photo, bg=pick(WHITE))


    def _place_scene(self, ex=None, ey=None):

        ex = self._ease[0] if ex is None else ex
        ey = self._ease[1] if ey is None else ey
        W, H = self._W, self._H
        cx, cy = W / 2, H / 2 + 22

        # layers move by different amounts -> parallax depth
        self.canvas.coords(self._orb_items[0], W * 0.16 + ex * 46, H * 0.28 + ey * 34)
        self.canvas.coords(self._orb_items[1], W * 0.86 - ex * 34, H * 0.72 - ey * 28)
        self.canvas.coords(self._orb_items[2], W * 0.74 + ex * 22, H * 0.14 + ey * 20)
        self.canvas.coords(self._shadow_item, cx - ex * 14, cy - ey * 10 + 6)
        self.canvas.coords(self._card_item, cx + ex * 7, cy + ey * 5)
        self.canvas.coords(self._card_img_item, cx + ex * 7, cy + ey * 5)


    def _animate_scene(self):

        try:
            self._ease[0] += (self._mouse[0] - self._ease[0]) * 0.12
            self._ease[1] += (self._mouse[1] - self._ease[1]) * 0.12
            self._tick += 0.04
            self._place_scene()
            # badge floats gently
            self.badge.place_configure(y=22 + int(math.sin(self._tick) * 4))
            self.after(24, self._animate_scene)
        except Exception:
            pass


    # =====================================================
    # CLEAR FORM
    # =====================================================

    def clear_form(self):

        for widget in self.form_frame.winfo_children():
            widget.destroy()


    # =====================================================
    # SHOW LOGIN
    # =====================================================

    def show_login(self):

        self.clear_form()

        self.login_tab.configure(
            fg_color=WHITE,
            text_color=PRIMARY
        )

        self.signup_tab.configure(
            fg_color="transparent",
            text_color=TEXT_LIGHT
        )


        title = ctk.CTkLabel(
            self.form_frame,
            text="Welcome back 👋",
            text_color=INK,
            font=ctk.CTkFont(
                family=FONT_HEAD,
                size=28,
                weight="bold"
            )
        )

        title.pack(
            anchor="w",
            pady=(0, 5)
        )


        subtitle = ctk.CTkLabel(
            self.form_frame,
            text="Sign in to your attendance dashboard.",
            text_color=TEXT_LIGHT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=13
            )
        )

        subtitle.pack(
            anchor="w",
            pady=(0, 20)
        )


        self.login_email = self.create_entry(
            "Email Address",
            "example@gmail.com"
        )


        self.login_password = self.create_password(
            "Password",
            "Enter your password"
        )


        self.remember_var = ctk.BooleanVar(
            value=False
        )


        remember = ctk.CTkCheckBox(
            self.form_frame,
            text="Remember me",
            variable=self.remember_var,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            border_color=MUTED_TEXT,
            text_color=TEXT_LIGHT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=11
            )
        )

        remember.pack(
            anchor="w",
            pady=(5, 20)
        )


        login_button = ctk.CTkButton(
            self.form_frame,
            text="Login   →",
            height=50,
            corner_radius=12,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=13,
                weight="bold"
            ),
            command=self.login_user
        )

        login_button.pack(
            fill="x"
        )


        bottom = ctk.CTkLabel(
            self.form_frame,
            text="Don't have an account?  Create Account",
            text_color=PRIMARY,
            cursor="hand2",
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=11
            )
        )

        bottom.pack(
            pady=20
        )

        bottom.bind(
            "<Button-1>",
            lambda event: self.show_signup()
        )


    # =====================================================
    # SHOW SIGNUP
    # =====================================================

    def show_signup(self):

        self.clear_form()

        self.signup_tab.configure(
            fg_color=WHITE,
            text_color=PRIMARY
        )

        self.login_tab.configure(
            fg_color="transparent",
            text_color=TEXT_LIGHT
        )


        title = ctk.CTkLabel(
            self.form_frame,
            text="Create your account",
            text_color=INK,
            font=ctk.CTkFont(
                family=FONT_HEAD,
                size=28,
                weight="bold"
            )
        )

        title.pack(
            anchor="w",
            pady=(0, 5)
        )


        subtitle = ctk.CTkLabel(
            self.form_frame,
            text="Join Smart Attendance in less than a minute.",
            text_color=TEXT_LIGHT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=13
            )
        )

        subtitle.pack(
            anchor="w",
            pady=(0, 18)
        )


        self.full_name = self.create_entry(
            "Full Name",
            "Enter full name"
        )


        self.user_id = self.create_entry(
            "Student/Staff ID",
            "Example: STU1024"
        )


        self.signup_email = self.create_entry(
            "Email Address",
            "example@gmail.com"
        )


        self.role = self.create_option(
            "Role",
            [
                "Select Role",
                "Student",
                "Faculty",
                "Admin"
            ]
        )


        self.department = self.create_option(
            "Department",
            [
                "Select Department",
                "Computer Science",
                "Information Technology",
                "Electronics",
                "Mechanical",
                "Civil"
            ]
        )


        self.signup_password = self.create_password(
            "Password",
            "Create password"
        )


        self.confirm_password = self.create_password(
            "Confirm Password",
            "Confirm password"
        )


        self.terms_var = ctk.BooleanVar(
            value=False
        )


        terms = ctk.CTkCheckBox(
            self.form_frame,
            text="I agree to Terms & Privacy Policy",
            variable=self.terms_var,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            border_color=MUTED_TEXT,
            text_color=TEXT_LIGHT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=11
            )
        )

        terms.pack(
            anchor="w",
            pady=(5, 18)
        )


        signup_button = ctk.CTkButton(
            self.form_frame,
            text="Create Account   →",
            height=50,
            corner_radius=12,
            fg_color=PRIMARY,
            hover_color=PRIMARY_HOVER,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=13,
                weight="bold"
            ),
            command=self.signup_user
        )

        signup_button.pack(
            fill="x"
        )


        bottom = ctk.CTkLabel(
            self.form_frame,
            text="Already have an account?  Login",
            text_color=PRIMARY,
            cursor="hand2",
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=11
            )
        )

        bottom.pack(
            pady=18
        )

        bottom.bind(
            "<Button-1>",
            lambda event: self.show_login()
        )


    # =====================================================
    # CREATE ENTRY
    # =====================================================

    def create_entry(
        self,
        label_text,
        placeholder
    ):

        label = ctk.CTkLabel(
            self.form_frame,
            text=label_text,
            text_color=TEXT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=12,
                weight="bold"
            )
        )

        label.pack(
            anchor="w",
            pady=(5, 5)
        )


        entry = ctk.CTkEntry(
            self.form_frame,
            height=46,
            placeholder_text=placeholder,
            placeholder_text_color=PLACEHOLDER,
            border_width=1,
            border_color=BORDER,
            fg_color=LIGHT_GREY,
            text_color=TEXT,
            font=ctk.CTkFont(family=FONT_BODY, size=13),
            corner_radius=12
        )

        entry.pack(
            fill="x",
            pady=(0, 8)
        )

        return entry


    # =====================================================
    # CREATE PASSWORD
    # =====================================================

    def create_password(
        self,
        label_text,
        placeholder
    ):

        label = ctk.CTkLabel(
            self.form_frame,
            text=label_text,
            text_color=TEXT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=12,
                weight="bold"
            )
        )

        label.pack(
            anchor="w",
            pady=(5, 5)
        )


        frame = ctk.CTkFrame(
            self.form_frame,
            fg_color="transparent"
        )

        frame.pack(
            fill="x",
            pady=(0, 8)
        )


        entry = ctk.CTkEntry(
            frame,
            height=46,
            placeholder_text=placeholder,
            placeholder_text_color=PLACEHOLDER,
            border_width=1,
            border_color=BORDER,
            fg_color=LIGHT_GREY,
            text_color=TEXT,
            font=ctk.CTkFont(family=FONT_BODY, size=13),
            corner_radius=12,
            show="*"
        )

        entry.pack(
            side="left",
            fill="x",
            expand=True
        )


        show_button = ctk.CTkButton(
            frame,
            text="👁",
            width=40,
            height=38,
            corner_radius=10,
            fg_color=LIGHT_GREY,
            bg_color=LIGHT_GREY,
            hover_color=GREY_HOVER,
            text_color=PRIMARY,
            command=lambda: self.toggle_password(
                entry,
                show_button
            )
        )

        show_button.place(
            relx=1,
            x=-4,
            y=1,
            anchor="ne"
        )

        return entry


    # =====================================================
    # CREATE OPTION
    # =====================================================

    def create_option(
        self,
        label_text,
        values
    ):

        label = ctk.CTkLabel(
            self.form_frame,
            text=label_text,
            text_color=TEXT,
            font=ctk.CTkFont(
                family=FONT_BODY,
                size=12,
                weight="bold"
            )
        )

        label.pack(
            anchor="w",
            pady=(5, 5)
        )


        option = ctk.CTkOptionMenu(
            self.form_frame,
            values=values,
            height=46,
            fg_color=LIGHT_GREY,
            button_color=PRIMARY,
            button_hover_color=PRIMARY_HOVER,
            text_color=TEXT,
            font=ctk.CTkFont(family=FONT_BODY, size=13),
            dropdown_fg_color=WHITE,
            dropdown_text_color=TEXT,
            dropdown_hover_color=TINT,
            corner_radius=12
        )

        option.set(values[0])

        option.pack(
            fill="x",
            pady=(0, 8)
        )

        return option


    # =====================================================
    # PASSWORD SHOW/HIDE
    # =====================================================

    def toggle_password(
        self,
        entry,
        button
    ):

        if entry.cget("show") == "*":

            entry.configure(
                show=""
            )

            button.configure(
                text="🙈"
            )

        else:

            entry.configure(
                show="*"
            )

            button.configure(
                text="👁"
            )


    # =====================================================
    # LOGIN
    # =====================================================

    def login_user(self):

        email = self.login_email.get().strip()
        password = self.login_password.get()


        if email == "":

            messagebox.showerror(
                "Validation Error",
                "Email is required."
            )

            return


        if not valid_email(email):

            messagebox.showerror(
                "Validation Error",
                "Enter a valid email address."
            )

            return


        if password == "":

            messagebox.showerror(
                "Validation Error",
                "Password is required."
            )

            return


        users = load_users()

        password_hash = hash_password(
            password
        )


        for user in users:

            stored_email = str(
                user.get("email", "")
            ).strip()

            stored_password = str(
                user.get("password", "")
            )


            if (
                stored_email.lower() == email.lower()
                and stored_password == password_hash
            ):

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome, {user.get('full_name', 'User')}!"
                )

                self.open_main_application(user)

                return


        messagebox.showerror(
            "Login Failed",
            "Invalid email or password."
        )


    # =====================================================
    # OPEN MAIN APPLICATION
    # =====================================================

    def open_main_application(self, user=None):

        # hand the signed-in account to the next screen
        for key in (
            "SMARTMARK_USER_ID",
            "SMARTMARK_USER_NAME",
            "SMARTMARK_USER_ROLE",
            "SMARTMARK_USER_DEPT"
        ):
            os.environ.pop(key, None)

        if user:

            os.environ["SMARTMARK_USER_ID"] = str(user.get("user_id", ""))
            os.environ["SMARTMARK_USER_NAME"] = str(user.get("full_name", ""))
            os.environ["SMARTMARK_USER_ROLE"] = str(user.get("role", ""))
            os.environ["SMARTMARK_USER_DEPT"] = str(user.get("department", ""))

        shell.go("main")


    # =====================================================
    # SIGN UP
    # =====================================================

    def signup_user(self):

        name = self.full_name.get().strip()

        user_id = self.user_id.get().strip()

        email = self.signup_email.get().strip()

        role = self.role.get()

        department = self.department.get()

        password = self.signup_password.get()

        confirm_password = self.confirm_password.get()


        # =================================================
        # NAME
        # =================================================

        if name == "":

            messagebox.showerror(
                "Validation Error",
                "Full name is required."
            )

            return


        if not valid_name(name):

            messagebox.showerror(
                "Validation Error",
                "Enter a valid name using letters and spaces only."
            )

            return


        # =================================================
        # USER ID
        # =================================================

        if user_id == "":

            messagebox.showerror(
                "Validation Error",
                "Student/Staff ID is required."
            )

            return


        if not valid_user_id(user_id):

            messagebox.showerror(
                "Validation Error",
                "ID must contain 3-20 letters, numbers, _ or -."
            )

            return


        # =================================================
        # EMAIL
        # =================================================

        if email == "":

            messagebox.showerror(
                "Validation Error",
                "Email is required."
            )

            return


        if not valid_email(email):

            messagebox.showerror(
                "Validation Error",
                "Enter a valid email address."
            )

            return


        # =================================================
        # ROLE
        # =================================================

        if role == "Select Role":

            messagebox.showerror(
                "Validation Error",
                "Please select a role."
            )

            return


        # =================================================
        # DEPARTMENT
        # =================================================

        if department == "Select Department":

            messagebox.showerror(
                "Validation Error",
                "Please select a department."
            )

            return


        # =================================================
        # PASSWORD
        # =================================================

        if password == "":

            messagebox.showerror(
                "Validation Error",
                "Password is required."
            )

            return


        if not valid_password(password):

            messagebox.showerror(
                "Validation Error",
                (
                    "Password must contain:\n\n"
                    "• Minimum 8 characters\n"
                    "• At least one letter\n"
                    "• At least one number\n"
                    "• At least one special character"
                )
            )

            return


        # =================================================
        # CONFIRM PASSWORD
        # =================================================

        if confirm_password == "":

            messagebox.showerror(
                "Validation Error",
                "Please confirm your password."
            )

            return


        if password != confirm_password:

            messagebox.showerror(
                "Validation Error",
                "Passwords do not match."
            )

            return


        # =================================================
        # TERMS
        # =================================================

        if not self.terms_var.get():

            messagebox.showerror(
                "Validation Error",
                "You must accept the Terms & Privacy Policy."
            )

            return


        # =================================================
        # CHECK DUPLICATE USER
        # =================================================

        users = load_users()


        for user in users:

            existing_email = str(
                user.get("email", "")
            ).strip()

            existing_user_id = str(
                user.get("user_id", "")
            ).strip()


            if existing_email.lower() == email.lower():

                messagebox.showerror(
                    "Registration Error",
                    "This email is already registered."
                )

                return


            if existing_user_id.lower() == user_id.lower():

                messagebox.showerror(
                    "Registration Error",
                    "This Student/Staff ID already exists."
                )

                return


        # =================================================
        # CREATE USER
        # =================================================

        new_user = {
            "full_name": name,
            "user_id": user_id,
            "email": email,
            "role": role,
            "department": department,
            "password": hash_password(password)
        }


        users.append(
            new_user
        )


        try:

            save_users(users)

        except OSError as error:

            messagebox.showerror(
                "Save Error",
                f"Could not save account.\n\n{error}"
            )

            return


        # =================================================
        # SUCCESS
        # =================================================

        messagebox.showinfo(
            "Registration Successful",
            (
                "Account created successfully!\n\n"
                "You can now login with your email and password."
            )
        )


        self.show_login()


# =========================================================
# START APPLICATION
# =========================================================

app = SmartAttendanceLogin()
