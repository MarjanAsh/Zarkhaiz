# Wan 2.2 on Kaggle (free GPU): character image -> moving clip

The user's decisions (2026-11-29):
- The v2 character video was not good enough ("character bht shit hai"). The user wants a 3D cartoon character
  that really moves.
- Stay on free tools only: OpenRouter is free tier, with no Qwen or image/video models there.
- Wan 3.0 is closed (API only, paid).
- So: Wan 2.2 (open weights, Apache 2.0) on Kaggle's free GPU.

File: `wan22_i2v_kaggle.ipynb` (diffusers `WanImageToVideoPipeline`, model `Wan-AI/Wan2.2-TI2V-5B-Diffusers`).

## How it fits a 16 GB T4
- The repo stores the transformer in fp32: 34 GB to download, cached in `/tmp/hf`.
- The text encoder (UMT5) runs once on the CPU in fp32 for all prompts, then it is deleted.
- The transformer is loaded in fp16 (or bf16 via `DTYPE`) with `enable_model_cpu_offload()`. The VAE runs in fp32 with
  tiling.
- The official `generate.py` needs 24 GB even with offload, so the notebook does not use it.

## Presets and output
- `fast`: 480x832, 81 frames, 30 steps.
- `hd`: 704x1280, 121 frames, 40 steps.
- Output: 24 fps mp4 files in `/kaggle/working/out` plus `wan_clips.zip`. For the reels, cut out the plain grey
  background (rembg) and bring the clips to 60 fps with FILM.

## Tested and not tested
- Tested here, on CPU: the image preparation, with `raw_v2/master_cut.png` in both presets; the tokenizer; and that
  diffusers 0.43 accepts `text_encoder=None` and skips it in the offload.
- Not tested: a GPU run. There is no GPU here. The times in the notebook are estimates, so expect one fix after
  the first Kaggle run.

## Next
1. Make a 3D cartoon still of the character (free: Qwen Chat or the ChatGPT bridge).
2. Run the notebook with it.
3. Cut out the clips and build the ad from them.

## Running it from Claude (Kaggle API, 2026-11-29)
- The user's Kaggle account is `zarkhaizashar`, and its API token works here: GPU T4 x2, 30 h a week.
- Put the token in `~/.kaggle/access_token` (outside the repo, never commit it). The token saved as a network
  secret for api.kaggle.com is not enough on its own: the CLI first checks the token by sending it in the request
  body, and the proxy cannot fill that in.
- To change the character image, update the private dataset `zarkhaizashar/outputdm-character`
  (`api/dataset-metadata.json`; `kaggle datasets version -p <folder> -m note`).
- Run: `bash api/run.sh`. It pushes the notebook as `zarkhaizashar/wan22-character-test`, runs it on `NvidiaTeslaT4`,
  waits, and downloads the outputs to `out/`.
- First run (version 1): the v2 master in photoreal style, 2 clips (talk, wave), `fast` preset.
- Version 1 (2026-11-29) failed: Kaggle ran it with NO GPU and NO internet, although the metadata asked for both
  (`enable_gpu`, `enable_internet`, `machine_shape: NvidiaTeslaT4`). Kaggle does this for accounts that are not
  phone-verified. The notebook now stops at once with that reason, and `ftfy` is optional. Waiting for the user to
  verify the phone at kaggle.com/settings.
- Version 2 (after the user verified the phone) also ran with no GPU and no internet. The GPU quota still showed
  `hasEverRun: false`. The likely cause: Kaggle asks for a one-time confirmation in the web UI the first time GPU and
  internet are turned on. Version 3 (Quick Save, not run) checks GPU and internet first, before pip, so it fails in
  seconds. Next step: the user turns on GPU T4 x2 and Internet once in the web editor and runs it from there; later
  runs can go through the API again.
- Version 4 (the user ran it from the web editor with GPU T4 x2 and Internet on, 2026-11-29 09:14 UTC). After that
  the GPU quota showed `hasEverRun: true`, so the one-time GPU confirmation is done. But version 4 never left the
  queue: it stayed QUEUED for 82 minutes and was cancelled at 10:35 UTC (log empty, GPU time used 0 s). The cancel
  gave no reason, so it was either Kaggle or the user. The quota API reports 6 h of GPU a week
  (`totalTimeAllowed: 21600s`, refresh 2026-12-05), not the 30 h the CLI table shows. P100 is retired on Kaggle;
  T4 x2 (`NvidiaTeslaT4`) is the only GPU.
- Version 5 (same notebook, pushed again through the API at 10:37 UTC with `--accelerator NvidiaTeslaT4`): still
  QUEUED at 13:40 UTC, 3 hours later, GPU time used 0 s. Open question: why Kaggle gives this account no T4 (the user
  was asked to look for a message on the notebook page). Free fallbacks to check if it stays stuck: Colab free T4,
  Lightning AI free hours.
