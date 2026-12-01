"""Start frames for the Muse-look founder reel, through the ChatGPT bridge (Dec 1, 2026).

Usage: python3 video/outputdm-reel-muse/gen_frames.py wide [--tag b]        # edit of the original mascot into the office
       python3 video/outputdm-reel-muse/gen_frames.py medium [--base wide_b]  # edit of the chosen wide frame (push it first)
HEAD must be pushed before a job (references travel as commit-id raw URLs; see mascot/model3d/gen_views.py).
Frames are 1024x1536; the reel crops them to 9:16 (864x1536), so the man stays inside the middle 80 % of the width.
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mascot/model3d"))
from gen_views import job  # noqa: E402

D = Path(__file__).resolve().parent / "frames"
MASCOT = ROOT / "mascot/anim/raw_v2/refs/source.png"          # the original mascot, full body (identity and proportions)
OFFICE = ROOT / "mascot/office-v2/03_front_smile.png"          # the client's office image (room and light)
FACE = ROOT / "mascot/model3d/design/head_front.png"           # the face, large
MAN = ("Keep the same stylized 3D animated-film mascot exactly as in the input: the same big head against the body, round "
       "full face, big dark swept-back hair, thick eyebrows, short full dark beard, large clear thin-frame glasses, the "
       "same stocky build, black suit jacket, black shirt, black trousers, black shoes, gold pocket square. Neutral "
       "friendly face, mouth closed, eyes open, looking at the camera. ")
ROOM = ("Place him in the dark modern office of the office reference image: dark wood wall panels with vertical warm gold "
        "light strips, shelves with a few objects, polished dark floor, warm gold practical lights, soft key light on "
        "him from the front so his face is clearly lit. The room is slightly out of focus behind him. ")
END = "Vertical portrait 1024x1536, he stands in the centre and stays inside the middle 80 percent of the width, sharp, no text, no logo."
JOBS = {
    "wide": (MASCOT, [OFFICE, FACE], "Change the background and the pose only. " + MAN + ROOM +
             "Full-body wide shot from hair to shoes with a little floor under the shoes and some room above the hair, "
             "camera at chest height, straight on. Relaxed standing pose, weight on both feet, arms hanging naturally "
             "at his sides with relaxed open hands, five fingers each. " + END),
    "medium": (None, [MASCOT, FACE], "Move the camera closer in the SAME room with the SAME light: a medium shot from the "
               "waist up, his head near the top third of the frame with room above the hair, the same man, clothes and "
               "office background as the input (the background a little softer). Arms relaxed at his sides, hands just "
               "out of frame. " + MAN + END),
}
if __name__ == "__main__":
    a = sys.argv[1:]; tag = a[a.index("--tag") + 1] if "--tag" in a else ""
    base = a[a.index("--base") + 1] if "--base" in a else "wide"
    for n in [x for x in a if x in JOBS]:
        out = D / (f"{n}_{tag}.png" if tag else f"{n}.png")
        if out.exists(): print("skip", out); continue
        b, refs, task = JOBS[n]
        job(out, task, [b or D / f"{base}.png"] + refs)
