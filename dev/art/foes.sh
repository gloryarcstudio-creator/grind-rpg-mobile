#!/bin/bash
# Пересобрать врагов и боссов человечьего сложения: ./foes.sh — тела, железо, подолы, лёгкие копии и тени. Картинки потом: ./portraits.sh
cd "$(dirname "$0")"; [ -d models ] || py/bin/python press.py open; export OUT=models
L="skeleton bonearcher bonemage graveguard butcher necro bandit robber hunter chief brute bowman raider goblin rider zealot pyro smith tomb djinn stoker frost titan"
py/bin/python dead.py skeleton bonearcher bonemage graveguard butcher necro & py/bin/python bandits.py bandit robber hunter chief brute bowman raider goblin rider & py/bin/python cult.py zealot pyro smith & wait
py/bin/python desert.py tomb djinn & py/bin/python fire.py stoker & py/bin/python monsters.py frost & py/bin/python titan.py titan & wait
H=$(for n in $L; do case $n in rider|djinn|titan) ;; *) echo $n;; esac; done)      # у этих троих подола нет
py/bin/python lean.py $L; py/bin/python hem.py $H; py/bin/python lean.py again $L   # подолы идут за бедром
py/bin/python press.py $L
