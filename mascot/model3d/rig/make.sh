#!/bin/zsh
# Rebuild the rigged v3 character from params.json: fit frame -> face texture -> hair -> build + stills.
# Usage: zsh mascot/model3d/rig/make.sh <out_dir> [size] [extra build args]   (run from the repo root)
# Needs: Blender 5.3 with MPFB + asset packs, the char3d venv, <fit_dir>/head.npz from fit_export.py (made once:
#   blender -b -P mascot/model3d/rig/fit_export.py -- mascot/model3d/rig/params.json <fit_dir>)
set -e
export DEVELOPER_DIR=/Library/Developer/CommandLineTools     # /usr/bin/python3 and git need this while the Xcode licence is not accepted
R=mascot/model3d/rig; PY=~/.video-pipeline/venvs/char3d/bin/python; FIT=${FIT_DIR:-~/.video-pipeline/models/char3d_cache/fit}
OUT=$1; SIZE=${2:-768}; shift; [ $# -gt 0 ] && shift
[ -f $FIT/head.npz ] || blender -b -P $R/fit_export.py -- $R/params.json $FIT 2>&1 | grep -E "^TARGETS|^DONE|Traceback"
blender -b -P $R/fit_export.py -- $R/params.json $FIT --with-targets 2>&1 | grep -E "Traceback|Error" || true
$PY $R/prep_face_texture.py $FIT mascot/model3d/design/head_noglasses.png $R/params.json $R/tex/face_proj.png 2>&1 | grep -E "warp_px|Traceback|Error" | cut -c1-80
$PY $R/prep_hair.py mascot/model3d/mesh/h3d21_wig_v001/textured_mesh.glb $FIT mascot/model3d/design/head_front.png $R/hair --smooth 0 2>&1 | grep -E "^hair vertices|Traceback|Error"
blender -b -P $R/build_character.py -- $R/params.json $OUT --size $SIZE "$@" 2>&1 | grep -E "^STEP FAIL|^HAIR|^MEASURE|^DONE|Traceback"
