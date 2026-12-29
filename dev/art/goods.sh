#!/bin/bash
# Хозяева золотых зон для окна VIP: ./goods.sh ПАПКА_ИКОНОК. Кабан и снежный человек из игры, покрашенные в золото. Остальные наборы рисует signs.py
cd "$(dirname "$0")"; [ -d models ] || py/bin/python press.py open; T=$(mktemp -d); mkdir -p $T/z $T/g
node view.js $T/z portrait boar:Idle:.2:3.75:.66:.02 yeti:Idle:.2:3.45:1.05:.08
python3 gild.py $T/z/boar.png $T/g/pack_vip_zone1.png; python3 gild.py $T/z/yeti.png $T/g/pack_vip_zone2.png
py/bin/python gloss.py $T/g "$1" 224 3; rm -r $T
