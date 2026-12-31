#!/bin/bash
# сокровищница над окном VIP: bash throne.sh ПАПКА_ИКОНОК (около минуты): лепит балдахин, трон и горы золота, снимает их, золотых зверей и жар-птицу,
# раскладывает в throne_top, throne_back, throne_pile0, throne_pile1, throne_beast1, throne_beast2, throne_bird
cd "$(dirname "$0")"; ICONS=$1; T=${TMP_:-/tmp/throne_}; P=${PORT:-8791}; mkdir -p $T/env $T/s
OUT=$T py/bin/python throne.py | cut -c1-300
MODELS=$T MOOD=1 SIZE=2880x1440 PORT=$P node view.js $T/s bust env/thronetop:Idle:0:3.14159:.72:2.54:0:top env/throneback:Idle:0:3.14159:.72:2.54:0:back env/throneseat:Idle:0:3.14159:.72:2.54:0:seat 2>&1 | grep -v "GL\|404" | cut -c1-200 &
(MODELS=$T MOOD=1 SIZE=1280x960 PORT=$((P+1)) node view.js $T/s bust env/hoardpile0:Idle:0:3.14159:.30:2.1:0:pile0 env/hoardpile1:Idle:0:3.14159:.40:2.1:0:pile1
MOOD=1 SIZE=1000x1000 PORT=$((P+1)) node view.js $T/s bust boar:Idle:.4:3.62:.50:1.9:0:beast1 yeti:Idle:.4:3.70:1.22:2.7:0:beast2 pet_fire:Idle:.4:3.6:.42:1.05:0:bird) 2>&1 | grep -v "GL\|404" | cut -c1-200 &
wait; py/bin/python thronepaint.py $T/s $ICONS
