#!/bin/bash
# Хозяева золотых зон для окна VIP: ./goods.sh ПАПКА_ИКОНОК. Кабан и снежный человек из игры, покрашенные в золото. Круглые портреты в той же манере, что у врагов (foes.py). Остальные наборы рисует signs.py
cd "$(dirname "$0")"; [ -d models ] || py/bin/python press.py open; T=$(mktemp -d); mkdir -p $T/z $T/g
GILD=1 PX=1024 node view.js $T/z portrait boar:Idle:.2:3.95:.86:.04 yeti:Idle:.2:3.42:1.10:.13
mv $T/z/boar.png $T/g/pack_vip_zone1.png; mv $T/z/yeti.png $T/g/pack_vip_zone2.png
py/bin/python foes.py $T/g "$1"; rm -r $T
