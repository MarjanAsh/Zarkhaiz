"""A-pose turnaround of the v2 character for image-to-3D (Dec 1, 2026).

Usage: python3 mascot/model3d/gen_views.py front              # views/front.png, an edit of raw_v2/new_master.png
       python3 mascot/model3d/gen_views.py left right back    # need views/front.png pushed first (refs are raw URLs)
       add --redo to replace an existing view, --tag X to save views/<name>_X.png instead,
       --base front_b to turn views/front_b.png instead of views/front.png

Route: the ChatGPT (Codex) bridge HTTP jobs, as raw_v2/make_v2.py. On the Mac (no proxy) the request carries the
Claude bridge token, read at run time from the muse-vps MCP entry in ~/.claude.json (never written to the repo).
The MCP "codex" route was tried first (Dec 1): it has no shell, so it cannot download URL references
("NO_REFS No shell tool is available"), and base64 references would have to pass through the agent's context.
"""
import hashlib, io, json, os, sys, time, urllib.request
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "views"
BRIDGE = "https://zarkhaiz.duckdns.org/muse-bridge/accounts/chatgpt"
# Refs by commit id, not branch name: a freshly pushed file can stay 404 behind the raw CDN cache for the branch URL
# (Dec 1: three jobs got NO_REFS / 404 right after a push). HEAD must be pushed before a job runs.
import subprocess
RAW = "https://raw.githubusercontent.com/MarjanAsh/Zarkhaiz/" + subprocess.run(
    ["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
MASTER = ROOT / "mascot/anim/raw_v2/new_master.png"
IDREFS = [ROOT / "mascot/anim/raw_v2/refs/source.png", ROOT / "mascot/character/refs/sheet1.jpg"]

LOOK = ("Keep the same man exactly: the same face, glasses, beard, swept-back dark hair, skin tone and body build; "
        "black suit jacket buttoned, black shirt, black belt, black trousers, black lace-up shoes, gold pocket square "
        "on his left chest, black watch on his left wrist; the same photoreal stylized 3D look. Even, soft, flat "
        "studio lighting with no hard shadows. Camera at chest height, straight on, long lens (no perspective "
        "distortion). Full body, head to shoes, feet fully visible, figure centred, the same scale as the input, "
        "plain pure white background, portrait 1024x1536. Natural anatomy, sharp, no blur, no text.")

POSE = ("a clean symmetric A-pose for 3D modelling: standing perfectly straight, weight on both legs, feet apart at "
        "shoulder width, both arms straight and held out from the body at about 40 degrees (clear white gap between "
        "arms and body), fingers relaxed, straight and slightly apart with five separated fingers on each hand, "
        "shoulders level, head straight, neutral calm face with the mouth closed")

VIEWS = {
    "front": ("Change ONLY the pose into " + POSE + ", facing the camera squarely, palms facing down toward the floor, "
              "looking straight at the camera. " + LOOK),
    "left": ("Show the SAME man in the SAME A-pose as the input image, but seen exactly from his left side (a 90-degree "
             "side profile: his nose points to the viewer's left, his left arm and left shoulder are nearest to the "
             "camera). Same height, scale and feet line as the input. " + LOOK),
    "right": ("Show the SAME man in the SAME A-pose as the input image, but seen exactly from his right side (a 90-degree "
              "side profile: his nose points to the viewer's right, his right arm and right shoulder are nearest to the "
              "camera). Same height, scale and feet line as the input. " + LOOK),
    "back": ("Show the SAME man in the SAME A-pose as the input image, but seen exactly from behind (the camera looks at "
             "his back: back of the head and hair, the back of the suit jacket with its centre seam, the backs of the "
             "arms, hands and shoes; no face visible). Same height, scale and feet line as the input. " + LOOK),
}


def token():
    return json.load(open(os.path.expanduser("~/.claude.json")))["mcpServers"]["muse-vps"]["headers"]["X-Muse-Bridge-Token"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def call(url, data=None, timeout=60):
    h = {"X-Muse-Bridge-Token": token()}
    if data is not None:
        h["content-type"] = "application/json"
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout).read()


def job(out, task, refs, timeout=1500):
    rs = [{"url": f"{RAW}/{Path(p).resolve().relative_to(ROOT).as_posix()}", "name": f"{i}_{Path(p).name}",
           "sha": sha(p)} for i, p in enumerate(refs)]
    dl = " && ".join(f'curl -fsSL -o refs/{r["name"]} "{r["url"]}"' for r in rs)
    prompt = ("Image task. Do not write code other than the commands below.\n"
              f"Step 1. Download the reference images with one shell command:\n  mkdir -p refs && {dl} && sha256sum refs/*\n"
              "Step 2. Put the full sha256sum output in your reply. If any download fails, do NOT generate an image; "
              "reply exactly NO_REFS and the error.\n"
              f"Step 3. Call the image generation tool exactly ONCE in EDIT mode with refs/{rs[0]['name']} as the input "
              f"image and the other files as identity references. {task}\n"
              "Step 4. Save the generated image in the working directory as out.png (not inside refs/) and reply with "
              "the sha256sum output and one short line.")
    jid = json.loads(call(f"{BRIDGE}/jobs", json.dumps({"prompt": prompt}).encode(), 120))["id"]
    print("job", jid, out, flush=True)
    t0 = time.time()
    while True:
        time.sleep(10)
        st = json.loads(call(f"{BRIDGE}/jobs/{jid}"))
        if st.get("status") in ("done", "failed", "error"):
            break
        if time.time() - t0 > timeout:
            raise RuntimeError(f"timeout {jid}")
    txt = (st.get("error") or "") + (st.get("reply") or "")
    if "usage limit" in txt.lower():
        raise RuntimeError("USAGE LIMIT: " + txt[-200:])
    missing = [r["name"] for r in rs if r["sha"] not in txt]
    if "NO_REFS" in txt or missing:
        raise RuntimeError(f"references not used {jid} {missing}: " + txt[-300:])
    files = [f for f in st.get("files", []) if f.lower().endswith((".png", ".jpg", ".webp")) and not f.startswith("refs/")]
    if not files:
        raise RuntimeError(f"no image {jid}: " + txt[-300:])
    im = Image.open(io.BytesIO(call(f"{BRIDGE}/jobs/{jid}/files/{files[-1]}", timeout=180))).convert("RGB")
    im.save(out)
    print("saved", out, im.size, jid, flush=True)
    return jid


if __name__ == "__main__":
    args = sys.argv[1:]
    redo = "--redo" in args
    tag = args[args.index("--tag") + 1] if "--tag" in args else ""
    names = [a for a in args if a in VIEWS]
    OUT.mkdir(exist_ok=True)
    for n in names:
        out = OUT / (f"{n}_{tag}.png" if tag else f"{n}.png")
        if out.exists() and not redo:
            print("skip", out); continue
        base = MASTER if n == "front" else OUT / f"{args[args.index('--base') + 1] if '--base' in args else 'front'}.png"
        job(out, VIEWS[n], [base] + IDREFS)
