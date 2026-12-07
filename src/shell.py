"""
Single-window application shell.

The whole application now lives in ONE window.  Each screen (home, login,
registration, dashboard, contact) is a "page" - a frame inside that window.
Moving between screens builds the new page while the old one is still on
screen and then swaps them, so there is no closing, no blank gap and no new
program being started.

Pages are the existing screen modules.  Each one calls ``shell.new_page()``
(or subclasses ``shell.Page``) instead of creating its own window, and moves on
with ``shell.go("name")``.  Run ``python shell.py`` (or any screen file) to start.
"""

import importlib
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Running "python shell.py" loads this file as __main__.  The screens do
# "import shell", which would load a SECOND copy with no window (SHELL=None)
# and every page would fail to build -> blank window.  Make both names point
# to the same module.
if __name__ == "__main__":
    sys.modules["shell"] = sys.modules["__main__"]

import customtkinter as ctk
from tkinter import messagebox

from theme import BG_COLOR, maximize

SHELL = None


class Abort(Exception):
    """Raised by a page while it is being built to cancel the navigation."""


class Page(ctk.CTkFrame):
    """A screen.  Behaves like a window for the legacy screen code
    (title / geometry / protocol / mainloop ... are forwarded to the shell)."""

    def __init__(self, master=None, **kwargs):
        kwargs.setdefault("corner_radius", 0)
        kwargs.setdefault("border_width", 0)
        kwargs.setdefault("fg_color", BG_COLOR)
        super().__init__(master or SHELL.root, **kwargs)
        self._after_ids = []
        self._teardown_ok = False
        self.close_handler = None
        SHELL.pending = self

    # ---- window-like API (forwarded / ignored) ----------------------
    def title(self, text=None):
        if text is not None:
            SHELL.root.title(text)

    def minsize(self, width=None, height=None):
        pass

    def maxsize(self, width=None, height=None):
        pass

    def geometry(self, spec=None):
        return ""

    def resizable(self, width=None, height=None):
        pass

    def state(self, value=None):
        return "normal"

    def attributes(self, *args):
        return None

    def withdraw(self):
        pass

    def deiconify(self):
        pass

    def iconbitmap(self, *args, **kwargs):
        pass

    def mainloop(self, n=0):
        pass

    def protocol(self, name=None, func=None):
        if name == "WM_DELETE_WINDOW":
            self.close_handler = func

    # ---- timers are cancelled automatically when the page is left ----
    def after(self, ms, func=None, *args):
        if func is None:
            return super().after(ms)
        timer = super().after(ms, func, *args)
        self._after_ids.append(timer)
        return timer

    def destroy(self):
        # Legacy code calls app.destroy() to close the program.
        if self._teardown_ok:
            super().destroy()
        else:
            SHELL.exit_app()

    def _teardown(self):
        for timer in self._after_ids:
            try:
                self.after_cancel(timer)
            except Exception:
                pass
        self._teardown_ok = True
        try:
            super().destroy()
        except Exception:
            pass


class Shell:

    def __init__(self, start="home"):
        global SHELL
        SHELL = self
        self.current = None
        self.pending = None
        self.busy = False
        self.start = start

        self.root = ctk.CTk(fg_color=BG_COLOR)
        self.root.title("AI Smart Attendance System")
        self.root.geometry("1280x820")
        self.root.minsize(980, 640)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        maximize(self.root)
        self.root.after(10, lambda: self.navigate(self.start))
        self.root.after(1200, self._preload)

    # ---- navigation -------------------------------------------------
    def navigate(self, name):
        if self.busy:
            return
        self.busy = True
        old = self.current
        self.pending = None
        try:
            sys.modules.pop(name, None)
            importlib.import_module(name)          # builds the page
        except Abort:
            self._discard_pending()
            self.busy = False
            return
        except Exception as error:
            traceback.print_exc()
            self._discard_pending()
            self.busy = False
            messagebox.showerror("Unable to open page", f"{name}\n\n{error}")
            return

        page = self.pending
        self.pending = None
        if page is None:
            self.busy = False
            return
        page.place(x=0, y=0, relwidth=1, relheight=1)
        page.lift()
        self.current = page
        if old is not None:
            old._teardown()
        self.busy = False

    def _discard_pending(self):
        page, self.pending = self.pending, None
        if page is not None:
            page._teardown()

    # ---- closing ----------------------------------------------------
    def _on_close(self):
        handler = getattr(self.current, "close_handler", None)
        if handler:
            handler()                      # may call app.destroy() -> exit_app()
        else:
            self.exit_app()

    def exit_app(self):
        for page in (self.current, self.pending):
            if page is not None:
                page._teardown_ok = True
        try:
            self.root.destroy()
        except Exception:
            pass

    # ---- warm up heavy libraries after the first screen is visible ----
    def _preload(self):
        try:
            import cv2          # noqa: F401
            import numpy        # noqa: F401
            from PIL import Image  # noqa: F401
        except Exception:
            pass

    def run(self):
        self.root.mainloop()


# =========================================================
# API USED BY THE SCREENS
# =========================================================

def new_page(**kwargs):
    return Page(**kwargs)


def go(name):
    """Switch to another screen ('home', 'login', 'main', ...)."""
    SHELL.root.after(1, lambda: SHELL.navigate(name))


def run(start="home"):
    Shell(start).run()


if __name__ == "__main__":
    run("home")
