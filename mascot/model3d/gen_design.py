"""Head design views of the ORIGINAL character for the rigged rebuild (Dec 1, 2026), through the ChatGPT bridge.

Usage: python3 mascot/model3d/gen_design.py head_front wig         # round 1 (edits of design/head_src.png)
       python3 mascot/model3d/gen_design.py head_noglasses head_34 head_profile   # round 2: edits of design/head_front.png
HEAD must be pushed before each round (references travel as commit-id raw URLs, see gen_views.py).
design/head_src.png = the head of mascot/rig/source.webp (the client's original front view), 412 px upscaled to 1024.
"""
import sys
from pathlib import Path
from gen_views import ROOT, job

D = Path(__file__).resolve().parent / "design"
SRC = D / "head_src.png"
FRONT = D / "head_front.png"
FULL = ROOT / "mascot/anim/raw_v2/refs/source.png"          # the original full-body front (rig/source as PNG)
SHEET = ROOT / "mascot/character/refs/sheet1.jpg"
SIDE = ROOT / "mascot/office-v2/01_side_hands_in_pockets.png"  # the original character seen from the side

MAN = ("Keep the same man exactly as in the input and the references: round wide face with full cheeks, big voluminous "
       "dark hair swept up and back with a side part (wider than the face), thick straight dark eyebrows, dark brown "
       "eyes, medium-broad nose with a round tip, moustache joined to a full short dark beard along a soft round jaw, "
       "fair-wheatish skin, black shirt collar and black suit jacket. The same polished stylized 3D animated-film look "
       "as the references. Neutral relaxed face, mouth closed, eyes open. Soft, even, flat studio light from the front, "
       "no hard shadows, no rim light. Head and shoulders only, from the top of the hair to the upper chest, head "
       "centred, plain pure white background, square 1024x1024, sharp, no text.")
GLASSES = " He wears his large thin clear transparent rectangular glasses with thin metal temples."

JOBS = {
    "head_front": (SRC, [FULL, SHEET], "Re-render this head-and-shoulders portrait at high resolution and quality, the same "
                   "front view (facing the camera squarely, head upright, looking straight at the camera). " + MAN + GLASSES),
    "wig": (SRC, [FULL, SIDE], "Show ONLY this man's hairstyle as a wig on a plain, smooth, featureless light-grey mannequin "
            "head (no face, no ears, no beard, no glasses, no body below the neck): exactly the same big voluminous dark "
            "hair swept up and back with a side part, the same volume, silhouette and strands as in the input and the "
            "references. Three-quarter view (the mannequin head turned 35 degrees to its left), the whole wig visible "
            "from the front hairline to the back of the head and the nape. Soft even studio light, plain pure white "
            "background, square 1024x1024, sharp, no text."),
    "head_noglasses": (FRONT, [SRC], "Remove ONLY the glasses: show his eyes, eyebrows, nose bridge and temples without "
                       "any glasses. Everything else must stay pixel-identical to the input: the same face, hair, beard, "
                       "expression, head position, scale, lighting and background. " + MAN),
    "head_34": (FRONT, [SHEET, FULL], "Show the SAME man with the SAME neutral expression, but with the head and shoulders "
                "turned 45 degrees to his left (a three-quarter view; his nose points toward the viewer's right, his right "
                "ear visible). Same scale and the same eye height as the input. " + MAN + GLASSES),
    "head_profile": (FRONT, [SIDE, FULL], "Show the SAME man with the SAME neutral expression in an exact 90-degree side "
                     "profile (his nose points to the viewer's right; one ear fully visible; the back of the hair visible). "
                     "Same scale and the same eye height as the input. " + MAN + GLASSES),
}

if __name__ == "__main__":
    redo = "--redo" in sys.argv
    for n in [a for a in sys.argv[1:] if a in JOBS]:
        out = D / f"{n}.png"
        if out.exists() and not redo:
            print("skip", out); continue
        base, refs, task = JOBS[n]
        job(out, task, [base] + refs)
