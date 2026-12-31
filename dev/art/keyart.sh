#!/bin/bash
# Боссы для обложек загрузки: ./keyart.sh ПАПКА [номера земель] снимает их крупно под мягким светом (меньше минуты), дальше BOSS=ПАПКА MID=1 python keyart.py ИМЯ [ПАПКА_LOADING]
# имя:клип:миг:поворот:середина кадра в метрах:высота кадра:вбок:файл. Морда должна быть на 0,35…0,39 высоты: выше её закроет название игры, ниже герои
cd "$(dirname "$0")"; OUT=${1:-/tmp/keyart}; mkdir -p $OUT; shift; ONLY="${*:-0 1 2 3 4 5}"; export SIZE=1440x1920 MOOD=1
B=(bear:Idle:.3:3.1:1.2975:2.95:-.09:b0 golem:GuardGolem:.3:3.35:2.02:2.35:.03:b1 frost:Idle2:.3:3.35:2.478:2.05:.07:b2 king:Roar:.7:3.14:1.10:3.9:0:b3 dragon:Guard:.3:3.0:3.63:3.3:-.1:b4 necro:Idle2:.3:3.35:2.356:1.75:.02:b5)
shoot() { local L=(); for i in $2; do [[ " $ONLY " == *" $i "* ]] && L+=("${B[$i]}"); done; [ ${#L[@]} = 0 ] || PORT=$1 node view.js $OUT bust "${L[@]}" > /dev/null 2>&1; }
shoot 8791 "0 1" & shoot 8792 "2 3" & shoot 8793 "4 5" & wait; ls $OUT
