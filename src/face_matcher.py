"""
Multi-face recognition for the faculty attendance camera.

Every registered student's photo (student_images/) is turned into a 128-number
face encoding once and cached in face_encodings.json.  During a lecture each
frame is scanned for *all* faces; every face is compared against *all* known
encodings and is matched to its closest student.  Nothing here depends on
which student the faculty had searched for.
"""

import json
import os
import re

import cv2
import numpy as np

import importlib.util
import sys

# face_recognition_models needs pkg_resources, which new Python venvs no longer
# ship (it lives in setuptools).  Provide the one function it uses so nothing
# extra has to be installed.
try:
    import pkg_resources  # noqa: F401
except Exception:
    import types

    def _resource_filename(package, path):
        spec = importlib.util.find_spec(package)
        return os.path.join(os.path.dirname(spec.origin), path)

    _shim = types.ModuleType("pkg_resources")
    _shim.resource_filename = _resource_filename
    sys.modules["pkg_resources"] = _shim

try:
    import face_recognition
    AVAILABLE = True
    IMPORT_ERROR = ""
except BaseException as error:  # library missing; face_recognition may even
    face_recognition = None     # call quit() (SystemExit) - never let that
    AVAILABLE = False           # close the whole app
    IMPORT_ERROR = str(error) or "face_recognition could not be loaded"


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "student_images")
CACHE_FILE = os.path.join(BASE_DIR, "face_encodings.json")

TOLERANCE = 0.50        # max distance for a match (lower = stricter)
MIN_MARGIN = 0.05       # best match must beat the runner-up by this much
CONFIRM_FRAMES = 3      # consecutive recognitions needed before marking
DETECT_SCALE = 0.5      # frames are shrunk by this factor for detection
PROCESS_EVERY = 2       # recognise every Nth frame (boxes persist between)


# ---------------------------------------------------------------- photos

def photo_path(student):
    """Find a student's photo even if the folder moved since registration."""
    stored = str(student.get("photo", "") or "")
    if stored and os.path.exists(stored):
        return stored
    if stored:                                   # keep just the file name
        local = os.path.join(IMAGES_DIR, re.split(r"[\\/]", stored)[-1])
        if os.path.exists(local):
            return local
    prefix = f"{student.get('student_id', '')}_"
    if os.path.isdir(IMAGES_DIR):
        for file in os.listdir(IMAGES_DIR):
            if file.startswith(prefix):
                return os.path.join(IMAGES_DIR, file)
    return None


# ---------------------------------------------------------------- encodings

def _load_cache():
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_cache(cache):
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as file:
            json.dump(cache, file)
    except Exception:
        pass


def _encode_photo(path):
    image = face_recognition.load_image_file(path)
    locations = face_recognition.face_locations(image)
    if not locations:
        return None
    # if the photo somehow holds several faces, use the largest one
    locations.sort(key=lambda b: (b[2] - b[0]) * (b[1] - b[3]), reverse=True)
    encodings = face_recognition.face_encodings(image, [locations[0]])
    return encodings[0] if encodings else None


class FaceBook:
    """Known faces: parallel lists of encodings and student records."""

    def __init__(self, students):
        self.students = []
        self.encodings = np.empty((0, 128))
        self.skipped = []           # students with no usable photo/face

        cache = _load_cache()
        fresh = {}
        rows = []
        for student in students:
            sid = str(student.get("student_id", ""))
            path = photo_path(student)
            if not path:
                self.skipped.append(student)
                continue
            stamp = f"{os.path.getmtime(path):.0f}:{os.path.getsize(path)}"
            entry = cache.get(sid)
            if entry and entry.get("stamp") == stamp:
                encoding = np.array(entry["encoding"])
            else:
                encoding = _encode_photo(path)
                if encoding is None:
                    self.skipped.append(student)
                    continue
            fresh[sid] = {"stamp": stamp, "encoding": list(map(float, encoding))}
            self.students.append(student)
            rows.append(encoding)

        if fresh != cache:
            _save_cache(fresh)
        if rows:
            self.encodings = np.array(rows)

    def __len__(self):
        return len(self.students)

    def match(self, encoding):
        """-> (student or None, distance).  None when unknown or ambiguous."""
        if len(self) == 0:
            return None, 1.0
        distances = face_recognition.face_distance(self.encodings, encoding)
        order = np.argsort(distances)
        best = int(order[0])
        if distances[best] > TOLERANCE:
            return None, float(distances[best])
        if len(order) > 1 and distances[int(order[1])] - distances[best] < MIN_MARGIN:
            return None, float(distances[best])      # too close to call
        return self.students[best], float(distances[best])


# ---------------------------------------------------------------- per frame

class FrameRecognizer:
    """Finds and identifies every face in a frame, with temporal smoothing."""

    def __init__(self, book):
        self.book = book
        self.faces = []             # [(box, student|None)], full-frame coords
        self.streak = {}            # student_id -> consecutive recognitions
        self._tick = 0

    def process(self, frame):
        """Returns (faces, confirmed) where confirmed = students seen
        CONFIRM_FRAMES times in a row during this call."""
        self._tick += 1
        if self._tick % PROCESS_EVERY != 1 and self._tick != 1:
            return self.faces, []

        small = cv2.resize(frame, (0, 0), fx=DETECT_SCALE, fy=DETECT_SCALE)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        locations = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, locations)

        inverse = 1.0 / DETECT_SCALE
        faces, seen, confirmed = [], set(), []
        for (top, right, bottom, left), encoding in zip(locations, encodings):
            student, _ = self.book.match(encoding)
            box = (int(left * inverse), int(top * inverse),
                   int(right * inverse), int(bottom * inverse))
            # two faces claiming the same student: keep only the first
            if student is not None:
                sid = str(student.get("student_id"))
                if sid in seen:
                    student = None
                else:
                    seen.add(sid)
                    self.streak[sid] = self.streak.get(sid, 0) + 1
                    if self.streak[sid] == CONFIRM_FRAMES:
                        confirmed.append(student)
            faces.append((box, student))

        for sid in list(self.streak):          # lost for a frame -> reset
            if sid not in seen:
                self.streak[sid] = 0

        self.faces = faces
        return faces, confirmed
