#!/bin/bash
# Портреты героев, питомцев, жителей и зверей из готовых моделей: ./portraits.sh ПАПКА_ИКОНОК [heroes pets bosses folk beasts] — без списка все
cd "$(dirname "$0")"; [ -d models ] || py/bin/python press.py open; I=$1; shift; mkdir -p "$I"
# герои для портрета собираются вместе со своими уборами: в игре убор снимается и лежит отдельно
heroes() { local T=$(mktemp -d) U=$(mktemp -d); mkdir -p $U/env; cp models/human.anim.bytes $U
for f in "make_heroes.py iskra grom lisa veresk klyk sever" "desert.py yara vikhr" "fire.py zola bulat" "dead.py mara" "raven.py"; do WHOLE=1 OUT=$U py/bin/python $f > /dev/null & done; wait
MODELS=$U node view.js $T portrait hero_iskra:Idle:.2:3.45:1.6:.05 hero_grom:Idle2:.2:3.45:1.35:.05 hero_lisa:Idle:.2:3.4:1.5:.13 hero_veresk:Idle:.2:3.4:1.3:.17 hero_klyk:Idle:.2:3.45:1.6:.06 hero_sever:Idle:.2:3.45:1.4:.08 hero_yara:Idle:.2:3.45:1.5:.07 hero_vikhr:Idle:.2:3.45:1.55:.06 hero_zola:Idle:.2:3.45:1.55:.07 hero_bulat:Idle2:.2:3.45:1.06:.055 hero_mara:Idle:.2:3.45:1.5:.07 hero_voron:Hold:.2:3.6:1.28:.10
python3 portraits.py $T "$I"; }
pets() { local T=$(mktemp -d); PX=1024 TWIST='{"Maw":6}' node view.js $T portrait titan:StandTitan:.4:3.60:.70:.13 & PX=1024 node view.js $T portrait pet_cub:Idle:.2:3.5:1.45:.08 pet_stone:Idle:.2:3.45:1.10:.07 pet_pup:Idle:.2:3.5:1.55:.10 pet_fawn:Idle:.2:3.5:1.45:.18 &
PX=1024 node view.js $T portrait pet_owl:Idle:.1:3.4:1.30:.04 pet_fire:Idle:.2:3.6:1.6:.08 pet_drake:Idle:.2:3.55:1.35:.11 pet_mosol:Idle:.2:3.55:1.45:.08 & wait; py/bin/python foes.py $T "$I"; }
# боссы: портрет для полоски здоровья наверху
bosses() { local B=$(mktemp -d); mkdir -p $B/a $B/b; PX=1024 node view.js $B/a portrait bear:Idle:.2:3.70:.60:.10 golem:Idle:.2:3.45:.70:.03 frost:Idle2:.2:3.45:1.02:.14 & PX=1024 node view.js $B/a portrait king:Idle:.2:3.27:.42:.04 dragon:Roar:.35:3.75:.44:.14 necro:Idle2:.2:3.45:.98:.12 & wait
for f in $B/a/*.png; do mv $f $B/b/boss_$(basename $f); done; py/bin/python foes.py $B/b "$I"; }
# жители: портрет по пояс для разговора, две позы: talk говорит, glad радуется, у каждого свои (миг клипа из manners.py). Мягкий свет, тонкие линии по краям рук (bust в view.html).
# WHO="toivo rada" — переснять разговор только этим жителям (для beasts: только этих зверей и врагов)
# Лицо в разговоре живое: те же снимки с закрытыми веками и открытым ртом, talkface.py вырезает из них только глаза и рот
# и печатает строки для таблицы faces в Talk.cs. Потом лицо для таблички задания
TALK_="miron:StandMiron:0 rada:TalkRada:.56 marta:TalkMarta:.3 toivo:TalkToivo:.2 zarina:TellZarina:.4 kuzma:TellKuzma:.65 savva:WaveSavva:1"
GLAD_="miron:CheerMiron:.8 rada:WaveRada:.64 marta:WaveMarta:.25 toivo:CheerToivo:.5 zarina:CheerZarina:.8 kuzma:CheerKuzma:.45 savva:TalkSavva:.3"
snap() { mkdir -p $F/raw/$1 $F/f/$1; local L="" q P=$TALK_; [ $3 = glad ] && P=$GLAD_; for q in $P; do [ -n "$WHO" ] && [[ " $WHO " != *" ${q%%:*} "* ]] && continue; L="$L folk_$q:3.42:1.54:1.17:.05:$3_${q%%:*}"; done; SKULL=1.2 TWIST="{$4$2}" SIZE=1536x1536 node view.js $F/raw/$1 bust $L; }
folk() { export MOOD=1; F=$(mktemp -d); mkdir -p $F/b; local k T='"Chest":[2,-5,0],"Neck":[2,3,-4]' G='"Chest":[-3,-4,0],"Neck":[-2,2,5]'; for k in talk glad; do local P=$T; [ $k = glad ] && P=$G; snap a '' $k "$P" & snap blink ',"Lids":47' $k "$P" & snap half ',"Mouth":6' $k "$P" & snap wide ',"Mouth":13' $k "$P" & wait; done
for k in a blink half wide; do python3 portraits.py $F/raw/$k $F/f/$k 800 & done; wait; cp $F/f/a/*.png "$I/"; python3 talkface.py $F/f "$I"
T="{$T}"; TWIST="$T" SIZE=1024x1024 node view.js $F/b bust folk_miron:Idle:.2:3.45:1.690:.68 folk_rada:Idle:.2:3.45:1.665:.60 folk_marta:Idle:.2:3.45:1.70:.62 folk_savva:Idle:.2:3.45:1.70:.68 & TWIST="$T" SIZE=1024x1024 node view.js $F/b bust folk_toivo:Idle:.2:3.45:1.685:.64 folk_zarina:Idle:.2:3.45:1.68:.62 folk_kuzma:Idle:.2:3.45:1.68:.62 & wait
# квадратик с лицом: та же манера, что у портретов героев (тёмный фон, дымка, свет по краю, мазок, рамка)
py/bin/python neighbours.py $F/b "$I"; }
# звери для листков с доски заказов и разбора поражения: морда и грудь, взгляд на зрителя. имя:приближение:выше
B_="spirit:1.52:.10:3.40 djinn:1.46:.10:3.40 tomb:1.52:.10:3.40 cactusman:.90:.20:3.55 butcher:1.36:.14:3.42 cinder:1.46:.11:3.40 imp:1.40:.13:3.40 imp_archer:1.42:.13:3.40 zealot:1.62:.14:3.40 pyro:1.66:.13:3.40 smith:1.36:.02:3.36 stoker:1.22:.03:3.36 yeti:1.08:.10:3.40 skeleton:1.62:.03:3.40 bonearcher:1.24:.17:3.40 bonemage:1.40:.10:3.40 graveguard:1.24:.13:3.40 ghost:1.55:.02:3.36 rabbit:1.5:.14:3.58 sheep:1.10:.00:3.38 grouse:1.4:-.12 boar:1.02:-.02 deer:.86:.165:3.44 wolf:1.5:.07:3.36 hedgehog:1.45:.03 goat:.96:.10:3.44 beetle:.76:.12 turtle:.50:.245 snowwolf:1.5:.07:3.36 ram:1.12:.05 snowowl:1.55:.10 camel:1.02:.15 varan:1.55:.04:3.62 scorpion:.66:.14:3.36 sandturtle:.58:.09:3.36 sandowl:1.50:.11 ashgoat:1.10:.05 hound:1.46:.08:3.36 salamander:1.36:.06:3.55 lavabeetle:.70:.16 lavaturtle:.56:.20 ashowl:1.50:.11 paledeer:.84:.17:3.44 gravebeetle:.76:.12 boneturtle:.55:.13:3.32 graveowl:1.45:.13 rider:.70:.13:3.60 bandit:1.45:.06 robber:1.40:.10 hunter:1.36:.16 chief:1.20:.10 brute:1.32:.12 bowman:1.30:.10 raider:1.12:.13 goblin:1.45:.12 rider:.80:.38:3.6 courser:1.0:-.02:3.75"
beasts() { local W=$(mktemp -d) L=() k; mkdir -p $W/{0,1,2,3,c}; for x in $B_; do IFS=: read m z u y <<< "$x"; [ -n "$WHO" ] && [[ " $WHO " != *" $m "* ]] && continue; L+=("$m:Idle:.2:${y:-3.42}:$z:$u"); done
for k in 0 1 2 3; do [ -n "${L[$((k*15))]}" ] || continue; PX=1024 TWIST='{"Maw":3}' node view.js $W/$k portrait ${L[@]:$((k*15)):15} & done; wait; mv $W/[0-3]/*.png $W/c/; py/bin/python foes.py $W/c "$I"; } # карточка в манере портретов героев: foes.py
# что рубят и ломают: ель, медь, лёд, кактус, обсидиан, гриб. Нужны «Характеристикам», когда больше всех даёт гриб
growths() { local W=$(mktemp -d); PX=1024 node view.js $W portrait fir:Idle:.2:3.42:.40:.16 copper:Idle:.2:3.42:.56:.0 rime:Idle:.2:3.42:.46:.06 bloom:Idle:.2:3.42:.40:.12 glass:Idle:.2:3.42:.46:.06 shroom:Idle:.2:3.42:.46:.08; py/bin/python foes.py $W "$I"; }
# Версия 374: у кого есть картина в painted/ (b_X босс, t_X питомец, v_X житель), тому значки делает gallery.py поверх снимков
paint() { py/bin/python gallery.py "$I"; }
for part in ${@:-heroes pets bosses folk beasts growths}; do $part; done; case " ${*:-pets bosses folk} " in *" pets "*|*" bosses "*|*" folk "*) paint;; esac
