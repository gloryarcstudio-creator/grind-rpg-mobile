#!/bin/bash
# Значки святынь: ./shrineicons.sh ПАПКА_ИКОНОК
cd "$(dirname "$0")"; T=$(mktemp -d); mkdir -p $T/env $T/s/env; ln -s "$PWD/models/human.anim.bytes" $T/human.anim.bytes
printf "%s\n" 0 1 2 3 4 5 | OMP_NUM_THREADS=1 PICS=1 OUT=$T xargs -P 4 -I{} py/bin/python shrines.py {} > $T/log.txt 2>&1
MODELS=$T TWIST=${TWIST:-{\}} PX=768 node view.js $T/s portrait env/shrinepic0:Idle:0:3.40:.31:.58 env/shrinepic1:Idle:0:3.45:.31:.58 env/shrinepic2:Idle:0:3.40:.31:.58 env/shrinepic3:Idle:0:3.40:.31:.58 env/shrinepic4:Idle:0:3.35:.31:.58 env/shrinepic5:Idle:0:3.55:.31:.58
py/bin/python shrines.py icons $T/s "$1"; rm -r $T
