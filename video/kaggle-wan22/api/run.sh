#!/bin/bash
# Run the Wan 2.2 notebook on Kaggle from this container (2026-11-29).
# Needs: pip install kaggle; the user's Kaggle API token in ~/.kaggle/access_token (outside the repo, never commit it).
# Kaggle user: zarkhaizashar. Private dataset zarkhaizashar/outputdm-character holds the character image.
# Usage: bash run.sh [notebook.ipynb]   (default: the notebook one folder up)
set -e
H=$(cd "$(dirname "$0")" && pwd)
NB=${1:-$H/../wan22_i2v_kaggle.ipynb}
K=$(mktemp -d)
cp "$NB" "$K/wan22_test.ipynb" && cp "$H/kernel-metadata.json" "$K/"
cd /tmp && kaggle kernels push -p "$K"
while true; do
  s=$(kaggle kernels status zarkhaizashar/wan22-character-test 2>&1 | tail -1); echo "$(date +%T) $s"
  case "$s" in *RUNNING*|*QUEUED*) sleep 120;; *) break;; esac
done
mkdir -p "$H/../out" && kaggle kernels output zarkhaizashar/wan22-character-test -p "$H/../out"
