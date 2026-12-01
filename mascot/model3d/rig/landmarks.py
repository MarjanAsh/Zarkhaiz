"""Face landmarks (MediaPipe FaceLandmarker, 478 points) for the likeness fit and checks.

Usage: ~/.video-pipeline/venvs/char3d/bin/python mascot/model3d/rig/landmarks.py <image> [...]   -> <image>.lm.json
       add --draw to also write <image>.lm.jpg (points drawn on the image)
Model file: ~/.video-pipeline/models/char3d_cache/face_landmarker.task (Google's published model, 3.6 MB).
Images with transparency are put on a light grey ground first. Output: pixel x, y and relative z per point.
"""
import json, os, sys
import numpy as np
from PIL import Image
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

MODEL = os.path.expanduser("~/.video-pipeline/models/char3d_cache/face_landmarker.task")
_det = None


def detect(path):
    global _det
    if _det is None:
        _det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=MODEL), num_faces=1, min_face_detection_confidence=0.2,
            min_face_presence_confidence=0.2))
    im = Image.open(path)
    if im.mode == "RGBA":
        bg = Image.new("RGBA", im.size, (235, 235, 235, 255)); im = Image.alpha_composite(bg, im)
    a = np.ascontiguousarray(np.asarray(im.convert("RGB")))
    r = _det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=a))
    if not r.face_landmarks:
        return None, a
    h, w = a.shape[:2]
    return np.array([[p.x * w, p.y * h, p.z * w] for p in r.face_landmarks[0]], float), a


if __name__ == "__main__":
    draw = "--draw" in sys.argv
    for p in [a for a in sys.argv[1:] if not a.startswith("--")]:
        lm, a = detect(p)
        if lm is None:
            print("NO FACE", p); continue
        json.dump({"size": [a.shape[1], a.shape[0]], "points": lm.round(2).tolist()}, open(p + ".lm.json", "w"))
        if draw:
            from PIL import ImageDraw
            im = Image.fromarray(a); d = ImageDraw.Draw(im); r = max(1, a.shape[1] // 400)
            for x, y, _ in lm: d.ellipse((x - r, y - r, x + r, y + r), fill=(0, 255, 0))
            im.save(p + ".lm.jpg", quality=88)
        print("ok", p, len(lm))
