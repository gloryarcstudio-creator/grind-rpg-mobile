#!/bin/bash
# Пересобрать всех героев: ./heroes.sh — тела, шлемы, волосы, звёздные наряды, лёгкие копии и тени. Портреты потом: ./portraits.sh ПАПКА heroes
cd "$(dirname "$0")"; [ -d models ] || py/bin/python press.py open; export OUT=models
py/bin/python make_heroes.py iskra grom lisa veresk klyk sever & py/bin/python desert.py yara vikhr & py/bin/python fire.py zola bulat & py/bin/python dead.py mara & py/bin/python raven.py & wait
py/bin/python stars.py
py/bin/python lean.py $(cd "$OUT"; ls hero_*.bytes env/star_*.bytes env/hat_*.bytes env/under_*.bytes | grep -v anim | sed 's/.bytes$//')
py/bin/python hem.py $(cd "$OUT"; ls hero_*.bytes | sed 's/.bytes$//') # юбки и полы идут за бедром
py/bin/python lean.py again $(cd "$OUT"; ls hero_*.bytes | sed 's/.bytes$//')
py/bin/python press.py # ужать для игры
