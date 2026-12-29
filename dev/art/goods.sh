#!/bin/bash
# Картинки наборов для лавки: ./goods.sh ПАПКА_ИКОНОК [имена]. Собирает модели, снимает и обводит контуром
cd "$(dirname "$0")"; O=$1; shift; T=$(mktemp -d); mkdir -p $T/s/env $T/z $T/env
N=($(printf "%s\n" "$@" | grep -v "^vip_zone$")); if [ $# = 0 ] || [ ${#N[@]} -gt 0 ]; then py/bin/python goods.py $T "${N[@]}"; fi
ls $T/env/pack_*.bytes > /dev/null 2>&1 && MODELS=$T node view.js $T/s portrait $(cd $T/env && for f in pack_*.bytes; do echo env/${f%.bytes}::0:3.1416:.88:-.03; done) 2>&1 | grep -v 404
# хозяева золотых зон VIP: кабан и снежный человек из игры, покрашенные в золото
if [ $# = 0 ] || [[ " $* " == *" vip_zone "* ]]; then
  node view.js $T/z portrait boar:Idle:.2:3.75:.66:.02 yeti:Idle:.2:3.45:1.05:.08
  python3 gild.py $T/z/boar.png $T/s/env/pack_vip_zone1.png; python3 gild.py $T/z/yeti.png $T/s/env/pack_vip_zone2.png
fi
# карты VIP показывают крупно, во весь экран, поэтому они чётче остальных
mkdir -p $T/big; mv $T/s/env/pack_vip_card*.png $T/big/ 2>/dev/null && python3 portraits.py $T/big "$O" 384
python3 portraits.py $T/s/env "$O" 224; rm -r $T
