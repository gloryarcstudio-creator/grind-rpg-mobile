#!/bin/bash
# Портреты героев, питомцев, жителей, зверей и значки вещей из готовых моделей: ./portraits.sh ПАПКА_ИКОНОК [heroes pets bosses gear folk beasts] — без списка все
cd "$(dirname "$0")"; [ -d models ] || py/bin/python press.py open; I=$1; shift; mkdir -p "$I"
# герои для портрета собираются вместе со своими уборами: в игре убор снимается и лежит отдельно
heroes() { local T=$(mktemp -d) U=$(mktemp -d); mkdir -p $U/env; cp models/human.anim.bytes $U
for f in "make_heroes.py iskra grom lisa veresk klyk sever" "desert.py yara vikhr" "fire.py zola bulat" "dead.py mara" "raven.py"; do WHOLE=1 OUT=$U py/bin/python $f > /dev/null & done; wait
MODELS=$U node view.js $T portrait hero_iskra:Idle:.2:3.45:1.6:.05 hero_grom:Idle2:.2:3.45:1.35:.05 hero_lisa:Idle:.2:3.4:1.5:.13 hero_veresk:Idle:.2:3.4:1.3:.17 hero_klyk:Idle:.2:3.45:1.6:.06 hero_sever:Idle:.2:3.45:1.4:.08 hero_yara:Idle:.2:3.45:1.5:.07 hero_vikhr:Idle:.2:3.45:1.55:.06 hero_zola:Idle:.2:3.45:1.55:.07 hero_bulat:Idle2:.2:3.45:1.06:.055 hero_mara:Idle:.2:3.45:1.5:.07 hero_voron:Hold:.2:3.6:1.28:.10
python3 portraits.py $T "$I"; }
pets() { local T=$(mktemp -d); TWIST='{"Maw":6}' node view.js $T portrait titan:Idle:.2:3.45:.86:.2
node view.js $T portrait pet_cub:Idle:.2:3.5:1.75:.06 pet_stone:Idle:.2:3.45:1.4:.05 pet_pup:Idle:.2:3.55:1.6:.08 pet_fawn:Idle:.2:3.55:1.75:.12 pet_owl:Idle:.1:3.4:1.5:.02 pet_fire:Idle:.2:3.6:2.1:.02 pet_drake:Idle:.2:3.55:1.6:.04 pet_mosol:Idle:.2:3.55:1.6:.08
python3 portraits.py $T "$I"; }
# боссы: портрет для полоски здоровья наверху
bosses() { B=$(mktemp -d); mkdir -p $B/a $B/b; node view.js $B/a portrait bear:Idle:.2:3.75:.74:.13 golem:Idle:.2:3.45:.95:.05 frost:Idle2:.2:3.45:.9:.06 king:Idle:.2:3.27:.50:.02 dragon:Roar:.5:3.75:.62:.2 necro:Idle2:.2:3.45:1.15:.12
python3 portraits.py $B/a $B/b 192; for f in $B/b/*.png; do cp $f "$I/boss_$(basename $f)"; done; }
# вещи: прямые копии моделей из gear.py look, снимок и тот же контур
gear() { local OUT="${OUT:-models}"; export OUT; local G=$(mktemp -d); mkdir -p $G/shots/env; py/bin/python gear.py look $G > /dev/null
MODELS=$G node view.js $G/shots portrait $(for n in sword cleaver icicle sun fang sickle; do echo env/icon_$n::0:3.35:.98:0; done) $(for n in cap:.98 bearhood:.88 icecrown:.80 sandcrown:.88 wyrmhelm:.92 hornskull:.97; do echo env/icon_${n%:*}::0:3.6:${n#*:}:0; done) $(for n in boards slab shell mirror scales tomb; do echo env/icon_$n::0:3.62:.98:0; done) env/icon_hoard::0:3.14:.96:0 env/icon_veteran::0:3.14:.96:0 env/icon_elite::0:3.14:.96:0 env/icon_champion::0:3.14:.96:0 2>&1 | grep -v 404
python3 portraits.py $G/shots/env "$I" 192
for n in veteran elite champion; do mv "$I/gear_$n.png" "$I/chest_$n.png"; done; }
# жители: портрет по пояс для разговора, две позы: talk говорит, glad радуется, у каждого свои (миг клипа из manners.py). Мягкий свет, тонкие линии по краям рук (bust в view.html).
# Лицо в разговоре живое: те же снимки с закрытыми веками и открытым ртом, talkface.py вырезает из них только глаза и рот
# и печатает строки для таблицы faces в Talk.cs. Потом лицо для таблички задания
TALK_="miron:StandMiron:0 rada:TalkRada:.56 marta:TalkMarta:.3 toivo:TalkToivo:.2 zarina:TellZarina:.4 kuzma:TellKuzma:.65 savva:TalkSavva:.3"
GLAD_="miron:CheerMiron:.6 rada:WaveRada:.64 marta:WaveMarta:.25 toivo:CheerToivo:.71 zarina:CheerZarina:.8 kuzma:CheerKuzma:.7 savva:WaveSavva:.25"
snap() { mkdir -p $F/raw/$1 $F/f/$1; local L="" q P=$TALK_; [ $3 = glad ] && P=$GLAD_; for q in $P; do L="$L folk_$q:3.42:1.40:1.42:.06:$3_${q%%:*}"; done; TWIST="{$4$2}" SIZE=1280x1560 node view.js $F/raw/$1 bust $L; }
folk() { F=$(mktemp -d); mkdir -p $F/b; local k T='"Chest":[2,-5,0],"Neck":[2,3,-4]' G='"Chest":[-3,-4,0],"Neck":[-2,2,5]'; for k in talk glad; do local P=$T; [ $k = glad ] && P=$G; snap a '' $k "$P" & snap blink ',"Lids":47' $k "$P" & snap half ',"Mouth":6' $k "$P" & snap wide ',"Mouth":13' $k "$P" & wait; done
for k in a blink half wide; do python3 portraits.py $F/raw/$k $F/f/$k 640 & done; wait; cp $F/f/a/*.png "$I/"; python3 talkface.py $F/f "$I"
SIZE=640x640 node view.js $F/b bust folk_miron:Idle:.2:3.45:1.73:.74 folk_rada:Idle:.2:3.45:1.68:.62 folk_marta:Idle:.2:3.45:1.73:.68 folk_toivo:Idle:.2:3.45:1.71:.70 folk_zarina:Idle:.2:3.45:1.69:.63 folk_kuzma:Idle:.2:3.45:1.71:.68 folk_savva:Idle:.2:3.45:1.75:.76
python3 portraits.py $F/b "$I" 160; }
# звери для листков с доски заказов и разбора поражения: морда и грудь, взгляд на зрителя. имя:приближение:выше
B_="rabbit:1.22:.13 sheep:.95:-.10 grouse:1.4:-.12 boar:.85:-.06 deer:.72:.05 wolf:1.12:-.05 hedgehog:1.45:.03 goat:.92:-.03 beetle:.76:.12 turtle:.52:.24 snowwolf:1.06:-.05 ram:1.05:-.05 snowowl:1.0:-.05 camel:.85:-.14 varan:.88:.04:3.75 scorpion:.50:.33 sandturtle:.60:.10 sandowl:1.0:-.05 ashgoat:1.0:-.04 hound:1.04:-.02 salamander:.82:.03:3.75 lavabeetle:.70:.16 lavaturtle:.56:.20 ashowl:1.0:-.05 paledeer:.70:.05 gravebeetle:.76:.12 boneturtle:.56:.14 graveowl:1.0:-.05"
# а люди лагерей и прочие двуногие по грудь, наездник и кактус целиком
beasts() { local W=$(mktemp -d); mkdir -p $W/{a,b,c,d,e}; local L=(); for x in $B_; do IFS=: read m z u y <<< "$x"; L+=("$m:Idle:.2:${y:-3.42}:$z:$u"); done
for k in 0 1 2 3; do PX=512 TWIST='{"Maw":3}' node view.js $W/d portrait ${L[@]:$((k*7)):7} & done; wait
PX=1024 node view.js $W/a portrait cactusman:Idle:.2:3.75:.42:0 rider:Idle:.2:3.75:.42:0 courser:Idle:.2:3.75:.42:0 &
PX=1024 node view.js $W/b portrait $(for n in imp imp_archer spirit yeti djinn tomb cinder stoker skeleton bonearcher ghost butcher bandit robber chief bowman brute raider hunter goblin zealot pyro smith graveguard bonemage; do echo $n:Idle:.2:3.45:.55:-.25; done) & wait
python3 faces.py $W/a $W/c 1; python3 faces.py $W/b $W/c .55; for f in $W/d/*.png; do cp $f $W/c/who_$(basename $f); done; python3 portraits.py $W/c "$I" 144; }
for part in ${@:-heroes pets bosses gear folk beasts}; do $part; done
