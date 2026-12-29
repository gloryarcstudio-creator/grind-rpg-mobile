#!/bin/bash
# Собирает музыку, звуки и фон. Запуск: ./audio.sh ПАПКА (обычно ../UnityProject/Assets/Resources/Audio). Нужен ffmpeg
cd "$(dirname "$0")"; O="${1:-out/Audio}"; P=py/bin/python; export OMP_NUM_THREADS=1
for s in forest quarry snow desert mountain graveyard boss; do OUT="$O/Music" $P music.py $s & done; OUT="$O" $P sfx.py & wait
