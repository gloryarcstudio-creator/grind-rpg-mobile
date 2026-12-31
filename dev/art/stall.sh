#!/bin/bash
# прилавок лавки: bash stall.sh ПАПКА_ИКОНОК (около минуты): лепит полог, снимает его и караванщицу, раскладывает в stall_top, stall_back, keeper_0, keeper_1
cd "$(dirname "$0")"; ICONS=$1; T=${TMP_:-/tmp/stall_}; mkdir -p $T/env $T/s
OUT=$T py/bin/python stall.py | cut -c1-200
MODELS=$T MOOD=1 SIZE=2880x1440 PORT=${PORT:-8791} node view.js $T/s bust env/stalltop:Idle:0:3.14159:.72:2.54:0:top env/stallback:Idle:0:3.14159:.72:2.54:0:back 2>&1 | grep -v "GL\|404" | cut -c1-200 &
MOOD=1 SKULL=1.25 SIZE=1280x1120 PORT=$((${PORT:-8791}+1)) node view.js $T/s bust folk_zarina:WaveZarina:.4:3.3:1.50:1.34:0:k0 folk_zarina:CheerZarina:.8:3.3:1.70:1.34:0:k1 2>&1 | grep -v "GL\|404" | cut -c1-200 &
wait; py/bin/python stallpaint.py $T/s $ICONS
