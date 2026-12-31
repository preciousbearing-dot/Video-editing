#!/bin/bash
# sheet.sh scale samples "frames1" "frames2" : quick look, two processes, contact sheet
rm -f a.log b.log; python3 render.py --list $3 --scale $1 --samples $2 --out out > a.log 2>&1 & 
[ -n "$4" ] && python3 render.py --list $4 --scale $1 --samples $2 --out out > b.log 2>&1 &
wait; grep -hE "FRAME|Error|line [0-9]" a.log b.log; rm -rf png; for f in ${3//,/ } ${4//,/ }; do python3 post.py out/$(printf %04d $f).exr --w ${W:-360}; done
ffmpeg -v error -y -pattern_type glob -i 'png/*.png' -vf "scale=${TW:-360}:-1,tile=${T:-4x2}" -frames:v 1 sheet.jpg
