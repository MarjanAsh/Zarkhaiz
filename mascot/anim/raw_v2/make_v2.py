"""Step 1 of the v2 character: a new master and 4 arm keys from the ChatGPT (Codex) bridge, with references.

Usage: python3 mascot/anim/raw_v2/make_v2.py master            # new_master.png from the three references
       python3 mascot/anim/raw_v2/make_v2.py key <name> [...]  # keys as edits of new_master.png (must be pushed first)

Route: HTTP jobs at https://zarkhaiz.duckdns.org/muse-bridge/accounts/chatgpt (token injected by the proxy).
That route takes no uploaded files (tested Nov 28: "images"/"references" fields arrive as nothing), so the references
travel as raw.githubusercontent.com URLs and the reply must show each file's sha256 (as in tools/bridge_edit.py).
The MCP "codex" route takes base64 references but returns base64 assets through the agent's context; not used.
"""
import hashlib, io, json, sys, time, urllib.request
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BRIDGE = "https://zarkhaiz.duckdns.org/muse-bridge/accounts/chatgpt"
RAW = "https://raw.githubusercontent.com/MarjanAsh/Zarkhaiz/ccr-e371ce1b-168zzm"
REFS = [ROOT / "mascot/anim/raw/master.png", HERE / "refs/source.png", ROOT / "mascot/character/refs/sheet1.jpg"]

LOOK = ("the same man as in the references: the same face, glasses, beard, swept-back dark hair and skin tone; black "
        "suit, black shirt, gold pocket square; the same photoreal stylized 3D look and lighting as the references. "
        "Full body, head to shoes, feet fully visible, figure centred, plain pure white background, portrait "
        "1024x1536. Natural anatomy, five clearly separated fingers per visible hand, sharp, no blur, no text.")

MASTER = ("Generate ONE new image of " + LOOK + " Pose: natural relaxed standing pose, weight on one leg with a slight "
          "hip shift, shoulders relaxed and level, both arms softly bent at the elbow hanging naturally with the hands "
          "loosely closed near the thighs (not stiff, not an A-pose, not hands in pockets), friendly closed-mouth "
          "smile, looking straight at the camera, body facing the camera.")

KEYS = {
    "present": "Change ONLY his right arm (the arm on the viewer's left): an open palm presenting to the side at chest "
               "height, elbow bent, palm up and facing slightly toward the camera, five fingers visible.",
    "explain": "Change ONLY both arms: both hands raised in front of the body at chest height, elbows bent, palms up "
               "and open as if explaining, five fingers on each hand.",
    "pointcam": "Change ONLY his right arm (the arm on the viewer's left): the hand raised in front of the chest with "
                "the index finger pointing straight at the camera, the other fingers curled.",
    "thumbs": "Change ONLY his right arm (the arm on the viewer's left): a clear thumbs-up at chest height, fist "
              "closed, thumb pointing up.",
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def job(out, task, refs, base_first, timeout=1500):
    rs = [{"url": f"{RAW}/{Path(p).resolve().relative_to(ROOT).as_posix()}", "name": f"{i}_{Path(p).name}",
           "sha": sha(p)} for i, p in enumerate(refs)]
    dl = " && ".join(f'curl -fsSL -o refs/{r["name"]} "{r["url"]}"' for r in rs)
    mode = (f"Call the image generation tool exactly ONCE in EDIT mode with refs/{rs[0]['name']} as the input image "
            "and the other files as references." if base_first else
            "Call the image generation tool exactly ONCE with ALL downloaded files attached as reference images.")
    prompt = ("Image task. Do not write code other than the commands below.\n"
              f"Step 1. Download the reference images with one shell command:\n  mkdir -p refs && {dl} && sha256sum refs/*\n"
              "Step 2. Put the full sha256sum output in your reply. If any download fails, do NOT generate an image; "
              "reply exactly NO_REFS and the error.\n"
              f"Step 3. {mode} {task}\n"
              "Step 4. Save the generated image in the working directory as out.png (not inside refs/) and reply with "
              "the sha256sum output and one short line.")
    req = urllib.request.Request(f"{BRIDGE}/jobs", data=json.dumps({"prompt": prompt}).encode(),
                                 headers={"content-type": "application/json"})
    jid = json.loads(urllib.request.urlopen(req, timeout=120).read())["id"]
    print("job", jid, out, flush=True)
    t0 = time.time()
    while True:
        time.sleep(10)
        st = json.loads(urllib.request.urlopen(f"{BRIDGE}/jobs/{jid}", timeout=60).read())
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
    data = urllib.request.urlopen(f"{BRIDGE}/jobs/{jid}/files/{files[-1]}", timeout=180).read()
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.save(out)
    print("saved", out, im.size, jid, flush=True)
    return jid


if __name__ == "__main__":
    if sys.argv[1] == "master":
        job(sys.argv[2] if len(sys.argv) > 2 else HERE / "new_master.png", MASTER, REFS, False)
    else:
        name, outs = sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else HERE / f"{sys.argv[2]}_end.png"
        task = (KEYS[name] + " Everything else must stay pixel-identical to the input image: the same man, face, "
                "expression, head position, torso, legs, shoes, the other arm, scale, position in the frame, lighting "
                "and the pure white background. " + LOOK)
        job(outs, task, [HERE / "new_master.png"] + REFS, True)
