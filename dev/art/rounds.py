"""Круглые портреты боссов для карты: квадратный портрет вылезал из кружка углами. py/bin/python rounds.py"""
import os
from PIL import Image, ImageDraw, ImageChops

ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../UnityProject/Assets/Resources/Icons')
SIDE, FINE = 128, 4

mask = Image.new('L', (SIDE * FINE, SIDE * FINE), 0)
ImageDraw.Draw(mask).ellipse((FINE, FINE, SIDE * FINE - FINE, SIDE * FINE - FINE), fill=255)
mask = mask.resize((SIDE, SIDE), Image.LANCZOS)
for name in ('bear', 'golem', 'frost', 'king', 'dragon', 'necro'):
    face = Image.open(f'{ICONS}/boss_{name}.png').convert('RGBA')
    box = face.getbbox()
    side = max(box[2] - box[0], box[3] - box[1])
    x, y = (box[0] + box[2] - side) // 2, box[1]
    face = face.crop((x, y, x + side, y + side)).resize((SIDE, SIDE), Image.LANCZOS)
    face.putalpha(ImageChops.multiply(face.getchannel('A'), mask))
    face.save(f'{ICONS}/lord_{name}.png')
    print(name, box, os.path.getsize(f'{ICONS}/lord_{name}.png'))
