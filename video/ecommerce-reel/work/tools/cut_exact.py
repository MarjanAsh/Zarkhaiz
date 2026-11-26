"""Frame-exact EDL cutter: every segment's audio is cut to exactly the same length as its video frames,
so A/V sync never drifts across cuts (edl_cut.py rounds video up per segment but cuts audio exactly).

1. Snaps src_in/src_out to the 1/FPS grid and writes the snapped EDL (<edl>_snapped.json is NOT written;
   pass an already-snapped EDL, or use --snap-to to write one).
2. Video: trim by frame index (select between n_in and n_out), setpts, lanczos scale, exact frame count.
   Audio: atrim to the same frame times, 8 ms fades, apad + atrim to exactly N/FPS seconds.

Usage: python3 -I work/tools/cut_exact.py <edl.json> <out.mp4> [--snap-to <snapped_edl.json>]
"""
import json
import subprocess
import sys

FFMPEG = "/opt/homebrew/bin/ffmpeg"


def main():
    edl_path, out = sys.argv[1], sys.argv[2]
    edl = json.load(open(edl_path))
    fps = int(edl.get("fps", 30))
    W, H = edl["width"], edl["height"]
    segs = edl["segments"]
    for s in segs:
        s["src_in"] = round(round(s["src_in"] * fps) / fps, 4)
        s["src_out"] = round(round(s["src_out"] * fps) / fps, 4)
    if "--snap-to" in sys.argv:
        snapped = dict(edl, segments=segs)
        json.dump(snapped, open(sys.argv[sys.argv.index("--snap-to") + 1], "w"), indent=1, ensure_ascii=False)
    inputs, filters, labels, timeline = [], [], [], []
    src_index = {}
    t_frames = 0
    for s in segs:
        if s["source"] not in src_index:
            src_index[s["source"]] = len(src_index)
            inputs += ["-i", s["source"]]
    for i, s in enumerate(segs):
        k = src_index[s["source"]]
        n_in, n_out = round(s["src_in"] * fps), round(s["src_out"] * fps)
        n = n_out - n_in
        d = n / fps
        a_in = n_in / fps
        filters.append(
            f"[{k}:v]fps={fps},trim=start_frame={n_in}:end_frame={n_out},setpts=PTS-STARTPTS,"
            f"scale={W}:{H}:flags=lanczos:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
            f"tpad=stop_mode=clone:stop={2},trim=end_frame={n},setpts=N/{fps}/TB,format=yuv420p[v{i}]")
        filters.append(
            f"[{k}:a]atrim={a_in:.6f}:{a_in + d:.6f},asetpts=PTS-STARTPTS,aresample=48000,"
            f"aformat=channel_layouts=stereo,afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.008):.4f}:d=0.008,"
            f"apad=whole_dur={d:.6f},atrim=0:{d:.6f}[a{i}]")
        labels.append(f"[v{i}][a{i}]")
        timeline.append({**s, "frames": n, "out_in": round(t_frames / fps, 4), "out_out": round((t_frames + n) / fps, 4)})
        t_frames += n
    filters.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=1[v][a]")
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(filters),
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-profile:v", "high",
           "-g", str(fps), "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
           "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    tl = {"edl": edl_path, "output": out, "fps": fps, "frames": t_frames, "duration": round(t_frames / fps, 4),
          "segments": timeline}
    json.dump(tl, open(out + ".timeline.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"output": out, "frames": t_frames, "duration": tl["duration"]}))


if __name__ == "__main__":
    main()
