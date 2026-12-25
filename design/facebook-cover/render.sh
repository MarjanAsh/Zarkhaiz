#!/bin/zsh
# usage: render.sh VERSION [concept ...]   renders 3280x1440 PNGs (820x360 at 4x), all in parallel
cd ${0:a:h}; V=$1; shift; mkdir -p out; T=$(mktemp -d)
[[ $# -eq 0 ]] && set -- 1 2 3 4 5 6
for n in "$@"; do
 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir=$T/$n --allow-file-access-from-files --hide-scrollbars --force-device-scale-factor=4 --window-size=820,360 --virtual-time-budget=15000 --screenshot=$PWD/out/cover${n}_$V.png "file://$PWD/covers.html?c=$n${SAFE:+&safe}" >/dev/null 2>&1 &
done; wait; rm -rf $T; ls -la out | grep $V
