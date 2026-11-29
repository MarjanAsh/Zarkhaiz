# modal-wan22

Makes the 9 founder-script clips of the OutputDM character with Wan 2.2 TI2V-5B (image-to-video) on Modal.

- Every clip starts from `mascot/anim/raw/master.png` (branch `ccr-e371ce1b-168zzm`), centre-cropped to 9:16 (704x1280), so the character stays the same.
- Lines and acting: `modal/jobs.json`.
- Runs on push to this branch, or from Actions > wan22-modal > Run workflow.
- Needs repo secrets `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET`.
- Results are committed back to `modal/out/` (`line01.mp4` … `line09.mp4`, `report.json`, `run.log`, `STATUS.txt`).
