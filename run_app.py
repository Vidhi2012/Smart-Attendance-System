"""
Start the Smart Attendance System.

    python run_app.py

Works from any folder.  Starts the app through the normal module import
(so every screen shares one window) and records any error in error_log.txt.
"""

import os
import sys
import traceback

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
LOG = os.path.join(ROOT, "error_log.txt")

os.chdir(SRC)
sys.path.insert(0, SRC)


class _Tee:
    """Copy everything written to stderr into error_log.txt as well."""

    def __init__(self, original, path):
        self.original = original
        self.file = open(path, "w", encoding="utf-8")

    def write(self, text):
        try:
            self.original.write(text)
        except Exception:
            pass
        self.file.write(text)
        self.file.flush()

    def flush(self):
        try:
            self.original.flush()
        except Exception:
            pass
        self.file.flush()


sys.stderr = _Tee(sys.stderr, LOG)

try:
    import shell            # imported by name, never run as __main__
    shell.run("home")
except Exception:
    traceback.print_exc()
    print(f"\nThe error above was saved in: {LOG}")
    input("Press Enter to close...")
