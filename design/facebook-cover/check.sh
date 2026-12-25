#!/bin/zsh
# prints every text box that leaves the 640x312 safe zone (x 90-730, y 24-336)
cd ${0:a:h}; T=$(mktemp -d)
for n in 1 2 3 4 5 6; do "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir=$T/$n --allow-file-access-from-files --window-size=820,360 --virtual-time-budget=15000 --dump-dom "file://$PWD/covers.html?c=$n&check" 2>/dev/null | grep -o 'data-check="[^"]*"' & done; wait; rm -rf $T
