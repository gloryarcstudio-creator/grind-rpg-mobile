"""Значки интерфейса: signs.py [ПАПКА] [имена] — по умолчанию все и сразу в Icons проекта. Детали рисует mint.py.
Белые значки (close, check, sound, стрелки урона blow_*) красит игра, поэтому они почти белые"""
import sys,os,time,numpy as np
from mint import *
HERE=os.path.dirname(os.path.abspath(__file__));ICONS=HERE+'/../UnityProject/Assets/Resources/Icons'
I={}
def icon(f): I[f.__name__.lstrip('_')]=f;return f
# ================= общие детали =================
def sword(s,blade='steel',hilt='gold',grip='leather',gem='red'):
    """меч остриём вверх, во всю высоту поля"""
    s.part(s.rect(58,88,12,28,3),grip,'dome',tex=lambda s,sh,d:.10*np.sign(np.sin(np.add.outer(np.arange(sh[0])*1.,np.arange(sh[1])*.5)/s.K/s.u*1.5)))
    s.part(s.disc(64,118,9),hilt,'dome',spec=.8);s.part(s.path('M64-2C70 4 77 12 78 22L76 84H52L50 22C51 12 58 4 64-2z'),blade,'ridge',r=6,spec=.7,grad=.22)
    s.paint(s.path('M56 22 58 78 61 78 61 14z'),0xFFFFFF,.55,.5);s.paint(s.path('M67 78 72 78 74 26 70 14z'),0x33406A,.22,.6)
    s.part(s.path('M34 78C40 84 52 82 64 82s24 2 30-4c5 5 4 13-3 16-8 3-18 2-27 2s-19 1-27-2c-7-3-8-11-3-16z'),hilt,'dome',spec=.8);s.part(s.disc(64,88,6),gem,'dome',spec=.9,pw=10)
def arrow_(s,tip='steel',fl='red',shaft='wood'):
    """стрела остриём вверх"""
    s.part(s.rect(60.5,28,7,90,2),shaft,'dome')
    for q in(-1,1): s.part(s.path(f'M{64+q*3} 92L{64+q*17} 102V126L{64+q*3} 116z'),fl,'bev',r=2.5)
    s.part(s.path('M64-2 82 34 70 31V36H58V31L46 34z'),tip,'ridge',r=5,spec=.8)
def bow_(s,mat='wood',string=True):
    """лук дугой вправо, тетива слева"""
    if string: s.part(s.line('M40 6V122',2.6),'cream','flat',gap=1.6,sh=0)
    s.part(s.path('M36 2C44 0 52 4 56 10 82 22 96 42 96 64S82 106 56 118c-4 6-12 10-20 8 6-3 8-8 10-14C70 100 80 82 80 64S70 28 46 16C44 10 42 5 36 2z'),mat,'dome',tex=grain(80,.08))
    s.part(s.rect(78,50,20,28,5),'leather','dome');s.part(s.rect(77,46,22,6,3),'gold','dome');s.part(s.rect(77,76,22,6,3),'gold','dome')
def heart_(s,mat='rose'):
    s.part(s.path('M64 118C22 88 6 66 8 42 10 20 26 10 40 11c12 0 20 8 24 17 4-9 12-17 24-17 14-1 30 9 32 31 2 24-14 46-56 76z'),mat,'dome',r=30,k=.8,spec=.35,pw=30,rim=.6,rimc=0xFF9AE0)
    s.paint(s.path('M18 44C18 28 28 20 40 20c4 0 6 4 2 6C32 28 27 36 26 46c0 5-8 5-8-2z'),0xFFFFFF,.75,.7);s.paint(s.disc(28,58,4.2),0xFFFFFF,.6,.6)
def plus_(s,mat='green'): s.part(s.path('M50 12H78V50H116V78H78V116H50V78H12V50H50z'),mat,'bev',r=9,spec=.6)
CUT=[((34,14),(64,14),(48,44)),((64,14),(94,14),(80,44)),((64,14),(80,44),(48,44)),((34,14),(48,44),(10,44)),((94,14),(118,44),(80,44)),((10,44),(48,44),(64,118)),((48,44),(80,44),(64,118)),((80,44),(118,44),(64,118))]
def crystal_(s,mat='teal'):
    """огранённый камень, как на счётчике"""
    s.gem(list(zip(CUT,(.80,.62,.95,.60,.40,.50,.66,.24))),mat,line=.6);s.paint(s.path('M38 18H60L50 26 40 26z'),0xFFFFFF,.7,.6);s.paint(s.path('M50 48 60 48 62 92z'),0xFFFFFF,.25,1.);s.glint(40,30,17,.95)
def shard(s,mat='teal'):
    """острый кристалл из породы, вершиной вверх"""
    s.gem([(((64,2),(86,34),(66,42)),.62),(((64,2),(66,42),(42,30)),.92),(((42,30),(66,42),(64,112),(44,100)),.70),(((66,42),(86,34),(84,100),(64,112)),.34)],mat,line=.6);s.paint(s.path('M48 40 54 42 54 90 49 88z'),0xFFFFFF,.45,.8)
def staff_(s,orb='violet',wood='bark',band='gold'):
    """посох шаром вверх"""
    s.part(s.path('M59 50 69 50 68 122C68 128 60 128 60 122z'),wood,'dome',tex=grain(90,.09));s.part(s.rect(56,54,16,7,3),band,'dome');s.part(s.rect(57,82,14,6,3),band,'dome')
    s.part(s.path('M64 60C40 58 30 42 34 20c2-8 8-14 14-18-4 8-4 14-2 20 3-4 6-6 10-6-6 14-2 26 8 30 10-4 14-16 8-30 4 0 7 2 10 6 2-6 2-12-2-20 6 4 12 10 14 18 4 22-6 38-30 40z'),band,'dome',r=5.5)
    s.part(s.disc(64,27,19),orb,'dome',k=.8,spec=.3,pw=30,rim=.8,rimc=0xF0B0FF);s.paint(s.disc(66,33,9),0xFFFFFF,.28,3.);s.paint(s.disc(56,19,5,3.6,-40),0xFFFFFF,.95,.5)
FLAME='M68 6c2 18 13 25 23 36 10 11 16 23 16 38 0 27-19 43-43 43S21 106 21 80c0-16 8-27 18-37 1 8 4 13 10 17C47 41 54 21 68 6z'
def flame_(s,C=FIRE,**k): s.fire(s.path(FLAME),C,**k)
def soul_(s):
    s.fire(s.path(FLAME),SOUL,r=22,low=.5);s.paint(s.path('M34 74c0-8 4-14 8-18 0 6 0 10 4 14-6 4-8 12-6 20-4-4-6-10-6-16z'),0xFFFFFF,.55,1.2)
    for q in(-1,1): s.paint(s.disc(64+q*14,84,6.2,10),0x0B2A4A,1.);s.paint(s.disc(64+q*14-2,79.5,2.2,2.8),0xFFFFFF,.95)
def potion_(s,mat='green',mark=True):
    s.part(s.rect(52,2,24,16,4),'wood','dome',tex=rough(.10,1.2));s.part(s.path('M50 16H78V38C98 46 110 62 110 82c0 24-20 42-46 42S18 106 18 82c0-20 12-36 32-44z'),'sky','dome',r=9,spec=.5,t0=-.08)
    s.part(s.path('M29 66C40 60 52 70 64 66s24-6 35 0c4 5 5 10 5 16 0 20-17 36-40 36S24 102 24 82c0-6 1-11 5-16z'),mat,'dome',r=34,k=.8,gap=0,sh=0,on=True,rim=.7,rimc=0xD0FFB0);s.paint(s.path('M30 66C41 60 52 70 64 66s24-6 34 0c-10-2-22 6-34 6s-24-8-34-6z'),0xFFFFFF,.45,.4)
    for x,y,r in((44,98,4),(82,100,5),(76,78,3),(50,80,3.4)): s.paint(s.disc(x,y,r),0xFFFFFF,.35,.5)
    if mark: s.part(s.path('M57 72H71V86H85V100H71V114H57V100H43V86H57z'),'white','bev',r=3,gap=1.4)
    s.part(s.path('M46 14H82C86 14 86 24 82 24H46C42 24 42 14 46 14z'),'gold','dome');s.paint(s.path('M30 74C32 62 40 54 50 48c3 2 1 5-2 7-8 6-11 12-11 21 0 5-8 4-7-2z'),0xFFFFFF,.75,.7)
SHIELD='M64 4C78 13 96 18 113 19c3 53-13 85-49 105C28 104 12 72 15 19 32 18 50 13 64 4z'
def shield_(s,mat,rim='steel'):
    s.part(s.path(SHIELD),rim,'bev',r=6,spec=.7)
    with s.at(64,62.5,.78): s.part(s.path(SHIELD),mat,'bev',r=16,k=.55,spec=.25,grad=.3,on=True);s.paint(s.path('M64 4C50 13 32 18 15 19 12 72 28 104 64 124z'),0xFFFFFF,.16)
    for x,y in((24,28),(104,28),(64,112)): s.part(s.disc(x,y,3.6),'gold','dome',gap=1.1,sh=0)
def star_(s,mat='gold',P=None):
    """пятиконечная звезда гранями"""
    F=[]
    for i in range(5):
        a=np.radians(-90+72*i);f=lambda t,r:(64+r*np.cos(t),67+r*np.sin(t));o=f(a,60);l=f(a-np.pi/5,28);r=f(a+np.pi/5,28);nx=lambda p,q:(lambda e:(e[1],-e[0]))((q[0]-p[0],q[1]-p[1]))
        for T in((l,o),(o,r)): n=np.array(nx(*T));n=n/np.hypot(*n);F.append(((T[0],T[1],(64,67)),float(np.clip(.60+.36*(n@np.array([-.52,-.74])),.26,.96))))
    s.gem(F,mat,line=.5);return s
def chest_(s,wood='wood',band='gold',mark=None):
    s.part(s.path('M12 60H116V110C116 115 113 118 108 118H20C15 118 12 115 12 110z'),wood,'bev',r=4,tex=grain(0,.10,.6,14));s.paint(s.path('M14 78H114V80H14zM14 97H114V99H14z'),0x1A0C08,.5,.3)
    s.part(s.path('M10 60C10 26 30 10 64 10s54 16 54 50z'),wood,'bev',r=16,k=.8,tex=grain(0,.10,.6,14));s.paint(s.path('M16 42H112V44H16zM28 26H100V28H28z'),0x1A0C08,.45,.3)
    for x in(22,90): s.part(s.path(f'M{x} {22 if x<64 else 18}C{x+4} 16 {x+12} 14 {x+16} {18 if x<64 else 22}V118H{x}z'),band,'bev',r=4)
    s.part(s.rect(8,53,112,13,4),band,'dome');s.part(s.path('M46 46H82V74C82 84 72 90 64 92 56 90 46 84 46 74z'),band,'bev',r=5,spec=.8)
    if mark=='crown': crown_(s,64,66,.23)
    else: s.paint(s.path('M64 58a7 7 0 0 1 4 12.500L70 82H58L60 70.500A7 7 0 0 1 64 58z'),0x1A0C08)
    for x in(30,98):
        for y in(76,106): s.part(s.disc(x,y,2.8),band,'dome',gap=1,sh=0)
def crown_(s,x=64,y=64,k=1.):
    with s.at(x,y,k):
        s.part(s.path('M10 40 34 62 46 34 64 10 82 34 94 62 118 40 108 100H20z'),'gold','bev',r=7,spec=.75,tex=rough(.03));s.part(s.path('M18 94C44 102 84 102 110 94V112C84 122 44 122 18 112z'),'gold','dome',spec=.8)
        for X,Y,r in((10,36,8),(64,10,9.5),(118,36,8)): s.part(s.disc(X,Y,r),'gold','dome',spec=.9)
        s.part(s.path('M64 52 78 71 64 90 50 71z'),'red','ridge',r=5,spec=.9);s.part(s.disc(34,82,5.5),'sky','dome',spec=.9);s.part(s.disc(94,82,5.5),'sky','dome',spec=.9)
def skull_(s,mat='bone',eye=0x1A1020):
    s.part(s.path('M64 8C30 8 12 30 12 56c0 16 8 27 20 33l2 23c0 6 4 9 9 9h42c5 0 9-3 9-9l2-23c12-6 20-17 20-33C116 30 98 8 64 8z'),mat,'dome',r=26,k=.8,tex=rough(.03))
    for q in(-1,1): s.paint(s.path(f'M{64+q*8} 62C{64+q*12} 50 {64+q*36} 44 {64+q*40} 58c{q*2} 14-{0 if q>0 else 0}{abs(8)} 22{"" if 1 else ""} {-q*14} 22-{0 if q>0 else 0}{0}'.split('c')[0]+f'C{64+q*42} 72 {64+q*34} 82 {64+q*24} 80 {64+q*12} 79 {64+q*6} 72 {64+q*8} 62z'),eye)
    s.paint(s.path('M64 78 56 94C58 97 62 95 64 92 66 95 70 97 72 94z'),0x1A1020);s.paint(s.line('M50 106V120M64 104V121M78 106V120',3.4,False),0x1A1020,.9)
def ring_arrow(s,a0,a1,mat,r=46,w=13,cx=64,cy=64):
    """дуга со стрелкой по часовой от угла a0 до a1 (градусы, 0 — вправо)"""
    t=np.radians(np.linspace(a0,a1,40));P=np.stack([cx+r*np.cos(t),cy+r*np.sin(t)],1);m=s.line(P,w);f=np.radians(a1);e=np.array([np.cos(f),np.sin(f)]);v=np.array([-e[1],e[0]]);c=np.array([cx,cy])+e*r;return m|s.poly(c+e*17-v*2,c-e*17-v*2,c+v*24)
# ================= сила, здоровье, оружие =================
@icon
def melee(s):
    with s.at(64,64,1.22,45): sword(s)
@icon
def ranged(s):
    with s.at(66,62,.94,-45): bow_(s)
    with s.at(61,67,1.08,45): arrow_(s)
@icon
def magic(s):
    with s.at(61,68,1.1,40): staff_(s)
@icon
def heart(s): heart_(s)
@icon
def regen(s):
    with s.at(54,58,.86): heart_(s)
    with s.at(93,90,.50): plus_(s)
@icon
def crystal(s): crystal_(s)
@icon
def soul(s): soul_(s)
@icon
def fire(s): flame_(s)
@icon
def nofire(s): flame_(s);m=s.line('M20 22 108 108',13);s.part(m,'red','dome',gap=4)
@icon
def armor(s):
    shield_(s,'blue')
    with s.at(64,60,.66,45): sword(s)
@icon
def cover(s):
    shield_(s,'green')
    with s.at(64,60,.66,45): arrow_(s)
@icon
def ward(s):
    shield_(s,'violet')
    with s.at(64,62,.62,40): staff_(s,'rose')
@icon
def veil(s):
    shield_(s,'teal')
    with s.at(64,60,.60): soul_(s)
@icon
def speed(s):
    s.part(s.line('M6 46H28M2 68H22M8 90H26',7),'white','dome',sh=0);s.part(s.path('M42 24H84V60C88 70 118 74 120 92V108H42z'),'leather','dome',r=16,k=.7);s.part(s.path('M40 104H122V114C122 118 120 120 116 120H46C42 120 40 118 40 114z'),'dark','bev',r=4)
    s.part(s.path('M38 12H88C92 12 92 32 88 32H38C34 32 34 12 38 12z'),'cream','dome',tex=rough(.09,1.4));s.part(s.line('M66 56 82 50M70 68 86 62',4.5),'gold','dome',gap=1.2);s.part(s.path('M56 70C40 58 34 44 36 34 50 38 62 50 68 64z'),'sky','ridge',r=3);s.part(s.path('M54 86C36 80 26 70 24 58 40 58 56 66 66 78z'),'sky','ridge',r=3)
@icon
def crit(s):
    F=[]
    for i in range(8):
        a=np.radians(-90+45*i);f=lambda t,r:(64+r*np.cos(t),64+r*np.sin(t));o=f(a,60 if i%2==0 else 46);l=f(a-np.pi/8,26);r=f(a+np.pi/8,26)
        for q,(p,w) in enumerate(((l,o),(o,r))): n=np.array([w[1]-p[1],-(w[0]-p[0])]);n=n/np.hypot(*n);F.append(((p,w,(64,64)),float(np.clip(.62+.36*(n@np.array([-.52,-.74])),.3,.97))))
    s.gem(F,'orange',line=.4);s.paint(s.disc(64,64,13),0xFFF6C8,.9,3.2)
@icon
def eye(s):
    m=s.path('M2 66C28 18 100 18 126 66 100 112 28 112 2 66z');s.part(m,'white','dome',r=20,k=.6);s.part(s.disc(64,64,27),'blue','dome',r=9,on=True,gap=0,sh=0)
    for i in range(18): a=np.radians(20*i);s.paint(s.line([(64+13*np.cos(a),64+13*np.sin(a)),(64+24*np.cos(a),64+24*np.sin(a))],1.8),0xBFE8FF,.45,.4)
    s.paint(s.disc(64,64,28.5)&~s.disc(64,64,25.5),0x0E1840,.8,.4);s.paint(s.disc(64,64,12.5),0x0B0A18);s.paint(s.path('M2 66C28 18 100 18 126 66 98 32 30 32 2 66z'),0x2A2A50,.45,1.);s.paint(s.disc(54,53,7),0xFFFFFF,.98,.3);s.paint(s.disc(75,76,3.6),0xFFFFFF,.6,.5)
@icon
def chance(s):
    F=[]
    for i in range(10):
        a=np.radians(-90+36*i);f=lambda t,r:(64+r*np.cos(t),64+r*np.sin(t));o=f(a,61);l=f(a-np.pi/10,43);r=f(a+np.pi/10,43)
        for p,w in((l,o),(o,r)): n=np.array([w[1]-p[1],-(w[0]-p[0])]);n=n/np.hypot(*n);F.append(((p,w,(64,64)),float(np.clip(.44+.22*(n@np.array([-.52,-.74])),.2,.9))))
    s.gem(F,'red',line=.2);s.part(s.line('M82 40 46 88',9),'white','dome',gap=3)
    for x,y in((46,48),(82,80)): s.part(s.disc(x,y,14)&~s.disc(x,y,6),'white','dome',gap=3)
@icon
def strong(s): s.part(s.path('M64 14C67 14 69 16 71 19L118 98C121 104 118 108 112 108H16C10 108 7 104 10 98L57 19C59 16 61 14 64 14z'),'green','bev',r=15,spec=.4)
@icon
def mighty(s):
    for y in(56,2): s.part(s.path(f'M64 {y+4}C67 {y+4} 69 {y+6} 71 {y+8}L112 {y+52}C117 {y+58} 114 {y+64} 108 {y+64}H20C14 {y+64} 11 {y+58} 16 {y+52}L57 {y+8}C59 {y+6} 61 {y+4} 64 {y+4}z'),'green','bev',r=12,spec=.4,gap=3)
@icon
def feeble(s): s.part(s.path('M64 114C61 114 59 112 57 109L10 30C7 24 10 20 16 20H112C118 20 121 24 118 30L71 109C69 112 67 114 64 114z'),'red','bev',r=15,spec=.4)
@icon
def up(s): s.part(s.path('M64 8C67 8 69 10 71 12L114 58C119 64 116 70 109 70H86V112C86 116 84 118 80 118H48C44 118 42 116 42 112V70H19C12 70 9 64 14 58L57 12C59 10 61 8 64 8z'),'green','bev',r=13,spec=.4)
@icon
def down(s): s.part(s.path('M64 120C61 120 59 118 57 116L14 70C9 64 12 58 19 58H42V16C42 12 44 10 48 10H80C84 10 86 12 86 16V58H109C116 58 119 64 114 70L71 116C69 118 67 120 64 120z'),'red','bev',r=13,spec=.4)
@icon
def arrow(s): s.gem([(((64,4),(64,84),(12,116)),.80),(((64,4),(116,116),(64,84)),.42)],'gold',line=.6)
@icon
def blow_melee(s):
    with s.at(64,64,1.22,45): sword(s,'plain','plain','plain','plain')
@icon
def blow_ranged(s):
    with s.at(66,62,.94,-45): bow_(s,'plain')
    with s.at(61,67,1.08,45): arrow_(s,'plain','plain','plain')
@icon
def blow_magic(s):
    with s.at(61,68,1.1,40): staff_(s,'plain','plain','plain')
@icon
def close(s): s.part(s.line('M32 32 96 96M96 32 32 96',21),'plain','bev',r=7,spec=.0)
@icon
def check(s): s.part(s.line('M24 66 52 94 106 32',21),'plain','bev',r=7,spec=.0)
# ================= знаки на экране =================
@icon
def star(s): star_(s)
@icon
def evolve(s):
    s.part(s.path('M64 66 118 100V122L64 92 10 122V100z'),'orange','bev',r=7)
    with s.at(64,54,.92): star_(s)
@icon
def quest(s):
    s.part(s.path('M50 8H78C82 8 85 11 84 15L77 74C76 80 72 82 64 82S52 80 51 74L44 15C43 11 46 8 50 8z'),'gold','bev',r=13);s.part(s.disc(64,106,15),'gold','dome')
@icon
def ask(s): s.part(s.line('M32 44C32 2 98 2 98 42 98 66 66 64 66 84',22),'gold','bev',r=11);s.part(s.disc(66,110,12.5),'gold','dome')
@icon
def clock(s):
    s.part(s.rect(52,2,24,14,4),'gold','dome');s.part(s.line('M102 26 112 16',9),'gold','dome');s.part(s.disc(64,68,54),'gold','bev',r=9,spec=.8);s.part(s.disc(64,68,41),'cream','dome',r=8,k=.5,gap=1.8)
    for i in range(12): a=np.radians(30*i);r=33 if i%3 else 31;s.paint(s.disc(64+r*np.cos(a),68+r*np.sin(a),1.9 if i%3 else 3.6),0x6A3C22,.9)
    s.part(s.line('M64 68V42M64 68 82 80',7.5),'iron','dome',gap=0,sh=.4);s.part(s.disc(64,68,6.5),'red','dome',gap=1.2)
@icon
def lens(s):
    s.part(s.line('M82 82 112 112',21),'wood','dome',tex=grain(45,.09));s.part(s.line('M80 80 88 88',17,False),'gold','dome');s.part(s.disc(52,52,48),'gold','bev',r=10,spec=.8);s.part(s.disc(52,52,34),'sky','dome',r=26,k=.4,spec=.2,gap=2)
    s.paint(s.path('M26 54C24 38 34 26 50 24c5 0 5 7 0 8C40 34 34 42 34 54c0 5-8 5-8 0z'),0xFFFFFF,.85,.7);s.paint(s.disc(70,70,5,3.4,-45),0xFFFFFF,.55,.6)
@icon
def gear(s):
    m=s.disc(64,64,43)
    for i in range(8):
        a=np.radians(45*i+22.5);e=np.array([np.cos(a),np.sin(a)]);v=np.array([-e[1],e[0]]);c=np.array([64,64]);m|=s.poly(c+e*36-v*15,c+e*36+v*15,c+e*60+v*9.5,c+e*60-v*9.5)
    m&=~s.disc(64,64,17);s.part(m,'steel','bev',r=6,spec=.7,tex=rough(.03))
    s.part(s.disc(64,64,32)&~s.disc(64,64,17),'iron','bev',r=5,gap=1.3)
@icon
def lock(s):
    s.part(s.line('M38 62V42C38 8 90 8 90 42V62',14,False),'steel','dome',spec=.8);s.part(s.path('M28 54H100C108 54 112 58 112 66V108C112 116 108 120 100 120H28C20 120 16 116 16 108V66C16 58 20 54 28 54z'),'gold','bev',r=9,spec=.7,tex=rough(.03))
    s.paint(s.path('M64 72a10 10 0 0 1 6 18L73 106H55L58 90A10 10 0 0 1 64 72z'),0x2A1008)
@icon
def play(s):
    s.part(s.rect(8,20,112,82,16),'blue','bev',r=9,spec=.4);s.part(s.rect(19,31,90,60,9),'dark','bev',r=4,gap=1.2);s.part(s.path('M50 42C50 39 53 37 56 39L84 57C87 59 87 63 84 65L56 83C53 85 50 83 50 80z'),'white','bev',r=7,gap=2);s.part(s.path('M42 112H86',) if 0 else s.rect(38,106,52,10,5),'steel','dome')
@icon
def sound(s): s.part(s.path('M12 46H34L62 20C65 17 68 18 68 22V106C68 110 65 111 62 108L34 82H12C9 82 8 80 8 78V50C8 48 9 46 12 46z'),'plain','bev',r=8,spec=.0);s.part(s.line('M84 46C94 56 94 72 84 82M99 32C117 50 117 78 99 96',10),'plain','dome',spec=.0)
@icon
def mute(s): s.part(s.path('M12 46H34L62 20C65 17 68 18 68 22V106C68 110 65 111 62 108L34 82H12C9 82 8 80 8 78V50C8 48 9 46 12 46z'),'plain','bev',r=8,spec=.0);s.part(s.line('M84 50 114 80M114 50 84 80',11),'red','dome')
@icon
def music(s):
    s.part(s.path('M40 26 112 8V30L40 48z'),'gold','bev',r=5);s.part(s.rect(40,28,10,74),'gold','dome');s.part(s.rect(102,14,10,72),'gold','dome');s.part(s.disc(32,102,20,15,-20),'gold','dome');s.part(s.disc(94,86,20,15,-20),'gold','dome')
@icon
def buzz(s):
    s.part(s.line('M20 40C10 54 10 74 20 88M108 40C118 54 118 74 108 88',9),'gold','dome');s.part(s.rect(34,6,60,116,14),'steel','bev',r=6,spec=.7);s.part(s.rect(42,20,44,78,5),'blue','bev',r=3,k=.7,gap=1.3);s.paint(s.path('M42 25C42 21 44 20 47 20H78L42 78z'),0xFFFFFF,.32);s.part(s.disc(64,109,6),'iron','dome',gap=1.2)
@icon
def globe(s):
    s.part(s.disc(64,64,57),'blue','dome',r=57,k=.75,spec=.4,pw=20,rim=.7)
    for d in('M26 34C36 20 50 14 62 14c4 6-4 12-10 16 4 6-4 12-10 16 4 8-2 14-10 16C22 58 18 50 26 34z','M80 40c12-8 26-6 34 4 6 14 3 32-6 44-8 8-18 4-18-6-10-4-16-14-14-24 0-8 0-12 4-18z','M44 78c10-4 22 4 24 14 0 10-6 18-12 24-12-4-20-14-20-24 0-8 2-12 8-14z','M76 18c10 2 18 6 24 12-6 4-12 2-18-2-4-2-6-6-6-10z'): s.part(s.path(d)&s.disc(64,64,56),'green','bev',r=5,gap=1.1,sh=.35)
    s.paint(s.path('M18 52C20 34 34 18 52 14c4 0 4 5 0 7C38 26 28 38 25 54c-1 4-7 3-7-2z'),0xFFFFFF,.55,1.)
@icon
def moon(s):
    s.part(s.path('M76 8C40 10 14 36 16 68c2 32 28 54 58 52 18-1 34-11 42-28C80 104 50 82 50 50 50 32 60 16 76 8z'),'gold','dome',r=20,k=.8,tex=rough(.05,5.))
    for x,y,r in((34,62,5.5),(46,92,7),(30,84,3.6),(70,108,4)): s.paint(s.disc(x,y,r),0x9A5A14,.35,.8)
    for x,y,r in((94,40,17),(108,70,9)): s.part(s.path(f'M{x} {y-r}C{x+r*.12} {y-r*.3} {x+r*.3} {y-r*.12} {x+r} {y} {x+r*.3} {y+r*.12} {x+r*.12} {y+r*.3} {x} {y+r} {x-r*.12} {y+r*.3} {x-r*.3} {y+r*.12} {x-r} {y} {x-r*.3} {y-r*.12} {x-r*.12} {y-r*.3} {x} {y-r}z'),'cream','dome',spec=.2,rim=0)
@icon
def hand(s):
    s.part(s.path('M46 70V20C46 4 70 4 70 20V52C78 44 90 48 91 57 100 52 109 58 109 67 116 66 121 72 121 80 121 104 110 124 88 124H70C56 124 48 118 40 106L16 76C8 62 26 50 36 60z'),'cream','dome',r=13,k=.85,rim=.5);s.paint(s.line('M70 52V72M91 58V74M109 68V80',2.6),0x7A5248,.7,.4);s.paint(s.path('M51 24C51 12 59 11 62 13 57 15 57 22 57 30c0 4-6 3-6-6z'),0xFFFFFF,.9,.5)
@icon
def paw(s):
    for x,y,rx,ry,a in((20,58,13,18,-22),(46,30,14,20,-8),(82,30,14,20,8),(108,58,13,18,22)): s.part(s.disc(x,y,rx,ry,a),'cream','dome')
    s.part(s.path('M64 54C42 54 26 78 26 98c0 14 12 21 23 18 9-2 21-2 30 0 11 3 23-4 23-18 0-20-16-44-38-44z'),'cream','dome',r=22,k=.85)
@icon
def treat(s): s.part(s.path('M88 78C104 68 124 84 116 98 118 116 96 124 86 108L42 64C24 74 4 58 12 44 10 26 32 18 42 34z'),'bone','dome',r=14,k=.9,spec=.4)
@icon
def skull(s): skull_(s)
@icon
def vip(s): crown_(s)
@icon
def chest(s): chest_(s)
@icon
def daily(s): chest_(s,'violet','gold','crown')
@icon
def squad(s):
    for x,y,k,m in((35,53,.62,'blue'),(93,53,.62,'green'),(64,67,.86,'orange')):
        with s.at(x,y,k): s.part(s.path('M64 58C22 58 4 84 4 116C4 122 8 124 12 124H116C120 124 124 122 124 116C124 84 106 58 64 58z'),m,'dome',r=22,k=.8);s.part(s.disc(64,33,29),m,'dome',k=.85);s.paint(s.disc(53,22,8,5.5,-40),0xFFFFFF,.55,1.)
@icon
def shop(s):
    s.part(s.rect(16,56,96,62,3),'cream','bev',r=3,tex=grain(90,.05));s.part(s.rect(68,70,30,48,2),'wood','bev',r=3,tex=grain(90,.09));s.part(s.disc(91,96,2.6),'gold','dome',gap=.8);s.part(s.rect(26,70,32,26,2),'wood','bev',r=3);s.part(s.rect(31,75,22,16),'gold','flat',gap=1,t0=.2);s.paint(s.line('M42 75V91',2),0x4A2814)
    X=np.linspace(6,122,7)
    for i in range(6):
        a,b=X[i],X[i+1];ta,tb=20+(a-6)*88/116,20+(b-6)*88/116;m=s.poly((ta,14),(tb,14),(b,50),(a,50))|s.disc((a+b)/2,50,(b-a)/2,13);s.part(m,'red' if i%2==0 else 'white','bev',r=5,gap=1.2)
    s.part(s.rect(14,6,100,13,5),'gold','dome');s.part(s.rect(10,112,108,10,3),'stone','bev',r=3)
@icon
def today(s):
    s.part(s.path('M14 26H114V110C114 116 110 120 104 120H24C18 120 14 116 14 110z'),'cream','bev',r=5,tex=rough(.02));s.paint(s.path('M92 120 114 98V110C114 116 110 120 104 120z'),0xB08A5C,.6);s.part(s.path('M14 50V28C14 20 18 16 26 16H102C110 16 114 20 114 28V50z'),'red','bev',r=6)
    for x in(40,88): s.paint(s.disc(x,32,7),0x2A0810);s.part(s.rect(x-5,4,10,28,5),'steel','dome')
    for i in range(8): a=np.radians(45*i);s.part(s.line([(64+21*np.cos(a),84+21*np.sin(a)),(64+27*np.cos(a),84+27*np.sin(a))],6),'orange','dome',gap=0,sh=0)
    s.part(s.disc(64,84,15),'orange','dome',gap=0,sh=0)
@icon
def board(s):
    for x in(24,104): s.part(s.rect(x-7,24,14,98,3),'bark','dome',tex=grain(90,.1))
    s.part(s.rect(12,36,104,60,3),'wood','bev',r=4,tex=grain(0,.12,.7,12));s.paint(s.path('M14 55H114V57H14zM14 75H114V77H14z'),0x1A0C08,.5)
    for x,y,w,h,r in((22,44,24,34,-4),(51,42,26,36,2),(82,45,24,33,5)):
        with s.at(x+w/2,y+h/2,1,r): s.part(s.rect(64-w/2,64-h/2,w,h),'paper','bev',r=2,gap=1.2);s.part(s.disc(64,64-h/2+4,2.8),'red','dome',gap=.8);[s.paint(s.rect(64-w/2+4,64-h/2+k,w-8 if k<26 else w-13,2.6),0x6A4028,.75) for k in(12,19,26)]
    s.part(s.path('M4 34 24 8H104L124 34C124 40 120 42 114 42H14C8 42 4 40 4 34z'),'red','bev',r=6,tex=lambda s,sh,d:.13*np.sign(np.sin(np.arange(sh[1])/s.K*.78))[None,:]);s.part(s.rect(20,4,88,9,4),'gold','dome')
def paper_(s):
    s.part(s.path('M20 12C34 18 48 8 64 12s28 6 44 0L104 60 109 116C94 110 80 120 64 116s-28-6-45 1L24 60z'),'paper','bev',r=6,tex=rough(.05,4.));s.paint(s.path('M22 14C34 19 48 9 64 13L62 20C48 16 36 24 23 20z'),0xFFFFFF,.35,.8)
@icon
def wanted(s):
    paper_(s)
    with s.at(64,60,.52): skull_(s,'red',0x2A0408)
    s.paint(s.rect(36,98,56,5,2),0x6A2A18,.85);s.part(s.disc(64,12,7),'gold','dome')
@icon
def den(s):
    s.part(s.line('M64 8V122',9),'wood','dome',tex=grain(90,.1));s.part(s.path('M22 26H106V98L92 112 78 98 64 114 50 98 36 112 22 98z'),'red','bev',r=6,k=.7,tex=rough(.05,3.))
    with s.at(64,64,.50): skull_(s)
    s.part(s.line('M16 24H112',10),'wood','dome',tex=grain(0,.1));s.part(s.disc(14,24,7),'gold','dome');s.part(s.disc(114,24,7),'gold','dome');s.part(s.disc(64,10,7),'gold','dome')
@icon
def lead(s):
    s.part(s.line('M64 8V122',9),'wood','dome',tex=grain(90,.1));s.part(s.path('M24 26H104V108L64 86 24 108z'),'orange','bev',r=6,k=.7,tex=rough(.05,3.))
    with s.at(64,58,.44): star_(s,'cream')
    s.part(s.line('M18 24H110',10),'gold','dome');s.part(s.disc(64,10,7),'gold','dome')
@icon
def flag(s):
    s.part(s.path('M40 16C62 2 78 28 114 14 104 32 104 46 114 66 78 80 62 52 40 66z'),'blue','bev',r=5,k=.8,tex=lambda s,sh,d:.16*np.sin(np.linspace(-.6,7.2,sh[1]))[None,:]);s.part(s.line('M36 14V118',10),'wood','dome',tex=grain(90,.1));s.part(s.disc(36,12,9),'gold','dome');s.part(s.path('M12 118C12 108 24 104 36 104s24 4 24 14c0 5-48 5-48 0z'),'stone','dome',r=9)
@icon
def tent(s):
    s.part(s.path('M64 18 124 112C125 116 123 118 120 118H8C5 118 3 116 4 112z'),'green','bev',r=6,k=.8,tex=lambda s,sh,d:.10*np.sign(np.sin(np.linspace(-16,16,sh[1])))[None,:]);s.paint(s.path('M64 38 96 118H32z'),0x1A1020);s.fire(s.path('M64 56 86 118H42z'),r=16,low=.8,gap=0)
    s.part(s.path('M64 34C60 66 50 98 34 118H20z'),'green','bev',r=4,t0=.12);s.part(s.path('M64 34C68 66 78 98 94 118H108z'),'green','bev',r=4,t0=-.12);s.part(s.line('M50 4 66 30M78 4 62 30',7),'wood','dome');s.part(s.line('M56 20H72',6),'gold','dome',gap=1.2)
@icon
def chop(s):
    s.part(s.path('M12 82C12 74 104 74 104 82V108C100 124 16 124 12 108z'),'bark','bev',r=6,tex=grain(90,.13,.7,6));s.part(s.disc(58,82,46,14),'wood','bev',r=4,t0=.10)
    for r in(33,22,11): s.paint(s.disc(58,82,r,r*.3)&~s.disc(58,82,r-2.2,(r-2.2)*.3),0x6A3818,.7)
    s.part(s.line('M52 66 112 14',11),'wood','dome',tex=grain(-41,.1));s.part(s.path('M46 26C66 34 78 48 82 66 74 80 58 86 40 82 30 80 18 72 12 62 32 58 44 46 46 26z'),'steel','bev',r=7,spec=.7);s.paint(s.path('M12 62C32 58 44 46 46 26L51 28C49 50 36 64 17 67z'),0xFFFFFF,.7,.4)
@icon
def cage(s):
    s.part(s.path('M14 36C14 14 40 8 64 8s50 6 50 28z'),'iron','dome',r=14);s.paint(s.rect(18,34,92,74),0x17121E);s.a[s.rect(18,34,92,74)]=1;s.c[s.rect(18,34,92,74)]=rgb(0x17121E)
    s.part(s.path('M36 108C36 82 50 74 64 74s28 8 28 34z'),'orange','dome',r=14,gap=0);s.part(s.disc(64,60,16),'cream','dome',gap=1.2);s.paint(s.path('M46 58C46 40 82 40 82 58 74 50 54 50 46 58z'),0x8A3A1A,.95)
    for x in(58,70): s.paint(s.disc(x,61,2.4,3.2),0x1A1020)
    for x in(22,43,64,85,106): s.part(s.rect(x-4,32,8,80),'iron','dome',spec=.8)
    s.part(s.rect(8,28,112,13,4),'gold','dome');s.part(s.rect(8,104,112,16,4),'gold','bev',r=5);s.part(s.disc(64,6,8)&~s.disc(64,6,3.4),'gold','dome')
@icon
def tower(s):
    s.fire(s.path('M64 5c4 12 20 15 18 29-1 10-9 16-18 16s-18-6-18-16c0-8 6-11 8-18 2 5 6 6 8 4-2-7-1-14 2-20z'),r=10,gap=0,low=.6);s.part(s.path('M36 62H92L100 118H28z'),'stone','bev',r=5,tex=rough(.05));s.part(s.path('M24 42H40V50H54V42H74V50H88V42H104V64C104 68 100 70 96 70H32C28 70 24 68 24 64z'),'stone','bev',r=5,t0=.06)
    for x,y,w in((40,78,14),(74,78,14),(33,94,13),(83,94,13),(38,106,8)): s.paint(s.rect(x,y,w,7,1.5),0x34344A,.35)
    s.part(s.path('M50 118V94C50 74 78 74 78 94V118z'),'gold','flat',t0=.1);s.fire(s.path('M54 118V95C54 80 74 80 74 95V118z'),r=9,low=1.,gap=1);s.part(s.path('M20 114H108C112 114 112 124 108 124H20C16 124 16 114 20 114z'),'stone','dome')
@icon
def raid(s):
    s.fire(s.path('M26 66C8 46 20 28 34 16c0 12 6 14 10 18C44 18 54 8 66 0c0 14 14 18 18 34 6-4 8-10 8-18 16 14 26 32 8 50z'),r=17,low=.6,gap=0);s.part(s.rect(22,70,84,50,3),'cream','bev',r=4,tex=rough(.05));s.part(s.path('M56 120V94C56 84 74 84 74 94V120z'),'dark','flat');s.part(s.path('M22 76H32V120H22zM96 76H106V120H96zM22 112H106V120H22z')|s.rect(22,76,10,44)|s.rect(96,76,10,44),'wood','bev',r=3)
    s.part(s.path('M64 38 120 76C120 84 114 86 108 84L64 58 20 84C14 86 8 84 8 76z'),'red','bev',r=6,tex=rough(.06,2.))
@icon
def shrine(s):
    s.part(s.path('M34 104 38 34 56 6 82 14 92 44 94 104z'),'stone','bev',r=9,tex=rough(.05,3.));s.part(s.path('M16 106C16 98 40 96 64 96s48 2 48 10C112 118 90 122 64 122S16 118 16 106z'),'stone','dome',r=12,t0=-.06)
    s.paint(s.path('M64 26C70 40 82 48 82 64S74 86 64 86 46 80 46 64 58 40 64 26z'),0x30E8FF,.55,4.);m=s.path('M64 28C69 42 80 49 80 64c0 13-7 21-16 21s-16-8-16-21c0-15 11-22 16-36z')&~s.path('M64 44C67 52 73 56 73 65c0 7-4 12-9 12s-9-5-9-12c0-9 6-13 9-21z');s.paint(m,0xB8FBFF,1.);s.paint(s.disc(64,65,4.4),0xFFFFFF,1.)
@icon
def portal(s):
    s.part(s.rect(18,104,92,18,4),'stone','bev',r=5);s.part(s.disc(64,60,56),'stone','bev',r=8,tex=rough(.05));m=s.disc(64,60,40);s.part(m,'blue','bev',r=3,gap=2.4,t0=-.25)
    xx,yy=s.xy();R=np.hypot(xx-64,yy-60);A=np.arctan2(yy-60,xx-64);w=.5+.5*np.sin(3*A-R*.28);s.over((slice(None),)*2,look(np.array([rgb(c) for c in(0x0A1860,0x2450D8,0x38A8FF,0xA8ECFF,0xFFFFFF)]),np.clip(w*.75+.55*np.exp(-R/13.)-.10,0,1)),m*np.clip((39-R)*s.K,0,1))
    for i in range(8): a=np.radians(45*i-90);s.part(s.disc(64+48*np.cos(a),60+48*np.sin(a),4.6),'gold','dome',gap=1.2)
@icon
def tree(s):
    s.part(s.path('M50 122C57 106 58 94 48 80L58 74C62 80 64 84 65 90 66 82 70 76 76 72L86 80C76 92 72 104 80 122z'),'violet','bev',r=5,t0=-.06)
    for x,y,r,t in((34,58,25,-.06),(94,58,25,-.12),(64,66,24,-.10),(46,34,25,.06),(82,34,24,.0),(64,26,20,.08)): s.part(s.disc(x,y,r),'teal','dome',gap=0 if t>-.05 else 1.2,sh=.4,t0=t,k=.8)
    for x,y,r in((34,60,6),(72,58,7),(98,46,5.5),(52,34,6),(84,74,5)): s.paint(s.disc(x,y,r*1.7),0xFFFFFF,.35,2.);s.paint(s.disc(x,y,r),0xFFFFFF if r>5.6 else 0xF0C8FF,1.,.4)
@icon
def edge(s):
    for d in('M14 20C48 30 66 62 70 106 38 90 18 60 14 20z','M52 6C84 22 104 56 106 100 78 84 58 50 52 6z','M88 4C112 16 124 44 122 76 102 60 90 36 88 4z'): s.part(s.path(d),'red','ridge',r=8,spec=.5)
    for d in('M20 28C46 42 58 66 64 94 42 78 26 56 20 28z','M60 16C84 34 96 58 100 86 80 70 66 46 60 16z','M94 14C110 28 116 44 117 62 104 48 96 32 94 14z'): s.paint(s.path(d),0xFFE0C0,.65,1.6)
@icon
def burst(s):
    F=[]
    for i in range(9):
        a=np.radians(-90+40*i);f=lambda t,r:(64+r*np.cos(t),64+r*np.sin(t));o=f(a,61 if i%2==0 else 50);l=f(a-np.pi/9,30);r=f(a+np.pi/9,30)
        for p,w in((l,o),(o,r)): n=np.array([w[1]-p[1],-(w[0]-p[0])]);n=n/np.hypot(*n);F.append(((p,w,(64,64)),float(np.clip(.52+.36*(n@np.array([-.52,-.74])),.2,.95))))
    s.gem(F,'sky',line=.45);s.paint(s.disc(64,64,19),0xFFFFFF,.95,5.)
@icon
def wrath(s):
    flame_(s,r=26)
    with s.at(65,66,.80): sword(s)
# ================= повадки врагов и медали звёзд =================
def orb_(s,x,y,r,mat='violet'): s.part(s.disc(x,y,r),mat,'dome',k=.85,spec=.3);s.paint(s.disc(x-r*.32,y-r*.38,r*.30,r*.21,-40),0xFFFFFF,.9,.4)
def ice_(s,m,**k): s.part(m,'sky','bev',**{**dict(r=5,spec=.6),**k})
def leaf_(s,x,y,k,r,mat='green'):
    """лист: черешок в точке x,y, остриё вверх, повёрнут на r"""
    with s.at(x,y,k,r): m=s.path('M64 64C44 50 42 22 64 0 86 22 84 50 64 64z');s.part(m,mat,'ridge',r=4,spec=.3);s.paint(s.line('M64 60V14',2.4),0xFFFFFF,.35,.5)
@icon
def habit_leap(s):
    s.part(s.path('M70 10C38 14 14 40 16 72c2 30 26 50 56 48C50 108 38 90 38 66 38 42 50 22 70 10z'),'sky','ridge',r=9,spec=.5);s.part(s.path('M50 92C46 62 60 44 82 42V22L122 50 82 78V60C70 62 64 72 66 92z'),'blue','bev',r=6,gap=2.4)
@icon
def habit_burst(s):
    F=[]
    for i in range(11):
        a=np.radians(-90+360/11*i);f=lambda t,r:(64+r*np.cos(t),64+r*np.sin(t));o=f(a,61 if i%2==0 else 49);l=f(a-np.pi/11,34);r=f(a+np.pi/11,34)
        for p,w in((l,o),(o,r)): n=np.array([w[1]-p[1],-(w[0]-p[0])]);n=n/np.hypot(*n);F.append(((p,w,(64,64)),float(np.clip(.46+.30*(n@np.array([-.52,-.74])),.2,.9))))
    s.gem(F,'red',line=.25);s.paint(s.disc(64,64,26),0xFF8A1E,.9,5.);s.paint(s.disc(64,64,14),0xFFF6D0,1.,4.)
@icon
def habit_shell(s):
    P=[(64,4),(116,34),(116,94),(64,124),(12,94),(12,34)];c=(64,64);q=[(64+(x-64)*.52,64+(y-64)*.52) for x,y in P];s.gem([((P[i],P[(i+1)%6],q[(i+1)%6],q[i]),b) for i,b in enumerate((.52,.34,.22,.36,.62,.88))]+[(q,.70)],'teal',line=.7);s.glint(38,36,14,.9)
@icon
def star_swift(s): s.part(s.line('M8 44H30M2 68H28M10 92H24',7),'sky','dome',sh=0);s.part(s.path('M88 2 38 68H64L50 126 114 52H84L98 2z'),'gold','bev',r=9,spec=.7)
@icon
def star_mastery(s):
    s.part(ring_arrow(s,150,300,'blue',48,13),'blue','bev',r=6);s.part(ring_arrow(s,-30,120,'blue',48,13),'blue','bev',r=6)
    with s.at(64,63,.52): star_(s)
@icon
def star_legend(s):
    for q in(0,1):
        with s.at(flip=q):
            s.part(s.line('M58 120C22 112 8 76 20 28',6),'bark','dome')
            for x,y,r in((44,114,-60),(26,98,-48),(16,76,-30),(14,54,-14),(20,34,6)): leaf_(s,x,y,.44,r)
    with s.at(64,58,.74): star_(s)
@icon
def star_eye(s):
    s.part(s.disc(58,70,55),'red','bev',r=8);s.part(s.disc(58,70,39),'cream','bev',r=4,gap=1);s.part(s.disc(58,70,25),'red','bev',r=4,gap=1);s.part(s.disc(58,70,11),'cream','dome',gap=1)
    with s.at(90,38,.78,225): arrow_(s,'steel','gold')
@icon
def star_grove(s):
    s.part(s.path('M58 124C56 98 58 78 64 58L72 60C68 80 66 100 70 124z'),'green','dome',t0=-.12);leaf_(s,66,66,1.05,-52);leaf_(s,66,84,.95,54)
@icon
def star_rock(s):
    s.part(s.path(SHIELD),'stone','bev',r=9,tex=rough(.07,3.))
    for d in('M60 6 54 34 72 52 56 72 66 94 58 122','M54 34 18 46M72 52 108 40M56 72 24 84M66 94 96 90'): s.paint(s.line(d,3.6,False),0x1A1828,.85,.3);s.paint(s.line(d.replace('M','M'),1.6,False)&s.path(SHIELD),0x000000,.5)
    s.paint(s.path('M22 26C36 24 46 20 54 14L50 32 20 42z'),0xFFFFFF,.28,1.2)
@icon
def star_hunter(s):
    for q in(0,1):
        with s.at(flip=q): s.part(s.path('M40 60C10 58 0 30 14 4 18 24 30 34 52 36z'),'bone','dome',tex=lambda s,sh,d:.09*np.sin(np.arange(sh[0])/s.K*.9)[:,None])
    with s.at(64,72,.80): skull_(s,'bone',0x2A0408);s.paint(s.disc(40,64,9),0xFF4A20,1.,2.5);s.paint(s.disc(88,64,9),0xFF4A20,1.,2.5);s.paint(s.disc(40,64,4),0xFFE8A0,1.,1.);s.paint(s.disc(88,64,4),0xFFE8A0,1.,1.)
@icon
def star_cold(s):
    m=np.zeros((s.W,s.W),bool)
    for i in range(6):
        with s.at(64,64,1,60*i): m|=s.line('M64 64V8M64 30 48 16M64 30 80 16',9)
    ice_(s,m,r=4.5);s.part(s.path('M64 46 80 55V73L64 82 48 73V55z'),'white','bev',r=6,gap=1.2,rimc=0x60C8FF,rim=.8)
@icon
def star_wind(s):
    s.part(s.line('M8 44H72C98 44 98 12 78 10 66 10 60 20 64 28',10.5),'white','dome',rimc=0x60B8FF,rim=.7);s.part(s.line('M8 90H60C84 90 84 120 64 120 54 120 48 112 52 104',10.5),'white','dome',rimc=0x60B8FF,rim=.7);s.part(s.line('M20 67H100C124 67 124 38 106 36 96 36 90 44 93 52',10.5),'teal','dome')
@icon
def star_breaker(s):
    Z='M60 0 50 30 70 50 50 72 62 92 54 130'
    for q,x,r in((0,-7,-7),(1,7,7)):
        with s.at(64+x,64,.94,r): s.part(s.path(SHIELD)&s.poly(*([(60,-9),(50,30),(70,50),(50,72),(62,92),(54,140)]+([(-60,140),(-60,-9)] if q==0 else [(190,140),(190,-9)]))),'blue','bev',r=8,spec=.6)
    for P in(((58,4),(72,14),(62,20)),((12,108),(24,104),(22,118)),((108,108),(118,114),(104,120))): s.part(s.poly(*P),'steel','ridge',r=3)
@icon
def star_reaper(s):
    with s.at(56,66,1.06,18): s.part(s.path('M62 18 70 18 72 122C72 128 62 128 62 122z'),'bark','dome',tex=grain(90,.1));s.part(s.line('M66 74 82 72',6.5),'bark','dome');s.part(s.path('M76 12C48-6 10 6-2 48 18 28 44 26 74 34z'),'steel','bev',r=9,spec=.8);s.part(s.path('M58 8H76V38H58C56 30 56 16 58 8z'),'gold','bev',r=4)
    with s.at(98,94,.46): soul_(s)
@icon
def star_fortune(s):
    s.part(s.line('M66 66C70 90 80 106 94 118',9),'green','dome',t0=-.12)
    for i in range(4):
        with s.at(64,56,.98,45+90*i): s.part(s.path('M64 62C38 50 32 30 38 16 44 4 58 4 64 16 70 4 84 4 90 16 96 30 90 50 64 62z'),'green','bev',r=11,t0=(.06,-.04,-.08,.02)[i]);s.paint(s.line('M64 54V28',2.6),0xFFFFFF,.35,.5)
    s.part(s.disc(64,56,6),'gold','dome',gap=1.2)
@icon
def star_around(s):
    s.part(ring_arrow(s,150,290,0,49,12),'orange','bev',r=6);s.part(ring_arrow(s,-30,110,0,49,12),'orange','bev',r=6)
    with s.at(64,64,.82,45): sword(s)
@icon
def star_scatter(s):
    for a in(-44,-22,0,22,44):
        r=np.radians(a);L_=96 if a%44==0 else 84;x,y=64+L_*np.sin(r),116-L_*np.cos(r);s.part(s.line([(64+30*np.sin(r),116-30*np.cos(r)),(x,y)],6),'orange','dome',sh=0,gap=1);orb_(s,x,y,10,'gold')
    s.part(s.path('M46 84H82L88 74V92L80 100V126H48V100L40 92V74z'),'steel','bev',r=6);s.fire(s.path('M64 50C70 62 84 64 84 78 84 88 76 92 64 92S44 88 44 78C44 64 58 62 64 50z'),r=11,low=.7);s.part(s.rect(46,102,36,7,3),'gold','dome',gap=1.2)
@icon
def star_ambush(s):
    s.part(s.path('M2 70C22 32 106 32 126 70 106 108 22 108 2 70z'),'dark','dome',r=18,rim=.8);s.part(s.disc(64,68,30),'gold','dome',r=12,gap=2)
    for i in range(20): a=np.radians(18*i);s.paint(s.line([(64+15*np.cos(a),68+15*np.sin(a)),(64+26*np.cos(a),68+26*np.sin(a))],1.8),0x9A3A08,.5,.4)
    s.paint(s.disc(64,68,7,22),0x0B0A18);s.paint(s.disc(54,57,6),0xFFFFFF,.95,.3)
    for q in(0,1):
        with s.at(flip=q): s.part(s.path('M4 34C20 8 48 12 62 38 46 46 20 48 4 34z'),'violet','ridge',r=7,t0=-.04)
@icon
def star_fan(s):
    for a in(-34,34,0):
        with s.at(64+58*np.sin(np.radians(a))*.94,120-58*np.cos(np.radians(a)),.88,a): arrow_(s,'gold' if a==0 else 'steel')
@icon
def star_pierce(s):
    with s.at(64,64,1.30,45): s.part(s.rect(60,30,8,96,2),'wood','dome')
    for x,y in((44,84),(68,60)): s.part(s.disc(x,y,30,14,45)&~s.disc(x,y,22,6.5,45),'red','bev',r=4)
    with s.at(64,64,1.30,45): s.part(s.rect(60,30,8,34),'wood','dome',gap=1);s.part(s.path('M64-10 80 24 72 40H56L48 24z'),'sky','ridge',r=7,spec=.8)
    s.part(s.line('M52 76 60 68',10.4,False),'wood','dome',gap=0,sh=0)
@icon
def star_discs(s):
    for x,y,k,r in((42,42,.60,0),(88,56,.60,30),(52,90,.60,55)):
        with s.at(x,y,k,r):
            for i in range(4):
                with s.at(64,64,1,90*i): s.part(s.path('M44 30C50 12 66 2 88 0 82 10 82 20 88 32z'),'steel','bev',r=6,spec=.7)
            s.part(s.disc(64,64,42)&~s.disc(64,64,21),'gold','bev',r=8,spec=.8)
@icon
def star_chain(s):
    s.part(s.path('M22 14 74 38 58 58 100 72 84 88 118 112 66 92 82 78 38 64 54 46z'),'sky','bev',r=5,spec=.4);orb_(s,20,22,17);orb_(s,62,62,17);orb_(s,104,104,18)
GEMC=(0xFF3B30,0xFF8A1E,0xFFD020,0x3FCF4E,0x35C6FF,0x4468FF,0xB050FF)
for _i,_c in enumerate(GEMC): I[f'gem_{_i}']=(lambda c:lambda s:crystal_(s,c))(_c)
# ================= наборы лавки: те же вещи, но много =================
def pack(f): I['pack_'+f.__name__.lstrip('_')]=f;f.size=224;f.ink=3.6;return f
def pile(s,P,f=crystal_,**k):
    """много одинаковых вещей: P — (x,y,размер,поворот), дальние первыми"""
    for q in P:
        with s.at(q[0],q[1],q[2],q[3]): f(s,*q[4:],**k)
def gems_(s,x,y,w,n,k=.26,seed=3,mat='teal'):
    """горка камней: рядами снизу вверх, задние выше"""
    r=np.random.default_rng(seed);R=[]
    for j in range(n):
        m=n-j;row=[(x+(i-(m-1)/2)*w/n+r.uniform(-1.5,1.5),y-j*k*62+r.uniform(-1.5,1.5),k*r.uniform(.92,1.1),r.uniform(-24,24)) for i in range(m)];R.append(row)
    for row in R[::-1]: pile(s,row,lambda s:crystal_(s,mat))
@pack
def crystals1(s): pile(s,((40,48,.56,-14),(90,46,.56,16),(64,84,.66,2)))
@pack
def crystals2(s): gems_(s,64,98,118,4,.36)
@pack
def crystals3(s):
    gems_(s,64,50,84,3,.34,5);s.part(s.path('M30 52C44 60 84 60 98 52 100 60 96 66 96 70 116 86 118 122 96 124H32C10 122 12 86 32 70 32 66 28 60 30 52z'),'leather','dome',r=26,k=.8,tex=rough(.05,2.5));s.part(s.path('M28 58C48 70 80 70 100 58L98 70C80 80 48 80 30 70z'),'gold','dome')
    with s.at(64,98,.30): crystal_(s)
    pile(s,((14,112,.24,-18),(114,112,.24,16)))
def weave(s,sh,d): y,x=np.mgrid[0:sh[0],0:sh[1]]/s.K/s.u;return .13*np.sign(np.sin(x*.55))*np.sign(np.sin(y*.62))
@pack
def crystals4(s):
    gems_(s,64,58,98,4,.31,8);s.part(s.path('M10 58H118L104 118C103 122 100 124 96 124H32C28 124 25 122 24 118z'),'wood','bev',r=9,tex=weave);s.part(s.path('M8 52H120C125 52 125 66 120 66H8C3 66 3 52 8 52z'),'wood','dome',tex=lambda s,sh,d:.14*np.sin((np.arange(sh[1])[None,:]+np.arange(sh[0])[:,None])/s.K*.9));pile(s,((14,114,.22,-14),(116,114,.22,18)))
@pack
def crystals5(s):
    s.part(s.path('M12 46C12 14 36 2 64 2s52 12 52 44z'),'bark','bev',r=7,tex=grain(0,.1));s.part(s.path('M22 46C22 22 40 12 64 12s42 10 42 34z'),'dark','flat',t0=-.1);gems_(s,64,58,92,4,.31,4)
    s.part(s.path('M10 62H118V114C118 119 115 122 110 122H18C13 122 10 119 10 114z'),'wood','bev',r=4,tex=grain(0,.1,.6,14))
    for x in(20,92): s.part(s.rect(x,62,16,60),'gold','bev',r=4)
    s.part(s.rect(6,56,116,13,4),'gold','dome');s.part(s.path('M48 52H80V76C80 84 72 89 64 91 56 89 48 84 48 76z'),'gold','bev',r=5)
    with s.at(64,70,.20): crystal_(s,'red')
@pack
def crystals6(s):
    gems_(s,64,62,116,5,.29,6);s.part(s.path('M8 62H120L108 100C107 103 104 104 101 104H27C24 104 21 103 20 100z'),'iron','bev',r=6,tex=rough(.05));s.part(s.path('M4 56H124C128 56 128 68 124 68H4C0 68 0 56 4 56z'),'gold','dome')
    for x in(38,64,90): s.part(s.disc(x,85,4),'gold','dome',gap=1)
    s.part(s.rect(-4,118,136,8,3),'bark','dome')
    for x in(36,92): s.part(s.disc(x,107,16)&~s.disc(x,107,9),'steel','bev',r=4);s.part(s.line([(x-10,107),(x+10,107)],4)|s.line([(x,97),(x,117)],4),'steel','dome',sh=0);s.part(s.disc(x,107,4.5),'gold','dome',gap=1)
    pile(s,((8,112,.20,-14),(122,110,.20,18)))
@pack
def hp1(s): heart_(s)
@pack
def hp2(s): pile(s,((86,48,.64,14),(46,72,.74,-10)),heart_)
@pack
def hp3(s):
    pile(s,((64,20,.36,0),(44,36,.38,-12),(84,36,.38,12),(28,50,.38,-20),(100,50,.38,20),(64,46,.44,0)),heart_);s.part(s.path('M50 88H78L74 108H54z'),'gold','dome');s.part(s.path('M10 58H118C118 82 96 94 64 94S10 82 10 58z'),'gold','dome',r=22,k=.8,spec=.7);s.part(s.path('M6 54H122C127 54 127 66 122 66H6C1 66 1 54 6 54z'),'gold','dome');s.part(s.path('M30 122C30 108 46 104 64 104s34 4 34 18c0 5-68 5-68 0z'),'gold','dome',r=9)
    with s.at(64,79,.17): crystal_(s,'red')
@pack
def magic1(s): I['magic'](s)
@pack
def magic2(s):
    with s.at(61,66,1.08,42): staff_(s,'violet')
    with s.at(67,66,1.08,-42): staff_(s,'sky')
@pack
def magic3(s):
    with s.at(36,56,.92,-20): staff_(s,'rose')
    with s.at(92,56,.92,20): staff_(s,'sky')
    for x,y,w,m in((18,104,92,'blue'),(24,88,82,'red')): s.part(s.rect(x,y,w,17,3),m,'bev',r=3);s.part(s.rect(x+w-14,y+4,16,9,1),'paper','flat',gap=1);s.part(s.rect(x+10,y,6,17),'gold','bev',r=2,gap=.8);s.part(s.rect(x+w-30,y,6,17),'gold','bev',r=2,gap=.8)
    s.part(s.path('M46 90C46 78 82 78 82 90z'),'gold','dome');orb_(s,64,60,25)
@pack
def melee1(s): I['melee'](s)
@pack
def melee2(s):
    with s.at(62,64,1.12,45): sword(s,gem='blue')
    with s.at(66,64,1.12,-45): sword(s)
def barrel_(s):
    s.part(s.path('M22 60H106C112 82 112 104 104 124H24C16 104 16 82 22 60z'),'wood','bev',r=12,tex=lambda s,sh,d:grain(90,.08)(s,sh,d)-.22*(np.abs(np.sin(np.arange(sh[1])/s.K/s.u*.235))<.06)[None,:])
    for y in(66,108): s.part(s.path(f'M{20 if y<90 else 17} {y}C44 {y+7} 84 {y+7} {108 if y<90 else 111} {y}V{y+9}C84 {y+16} 44 {y+16} {20 if y<90 else 17} {y+9}z'),'iron','dome',spec=.7)
@pack
def melee3(s):
    for x,y,a,g in((22,44,-34,'red'),(106,44,34,'sky'),(42,34,-15,'violet'),(86,34,15,'green'),(64,30,0,'red')):
        with s.at(x,y,.62,a): sword(s,gem=g)
    barrel_(s)
    with s.at(64,92,.34): shield_(s,'red')
@pack
def ranged1(s):
    with s.at(64,64,1.22,45): arrow_(s)
@pack
def ranged2(s): I['ranged'](s)
@pack
def ranged3(s):
    for x,y,a,m in((28,38,-24,'blue'),(100,38,24,'green'),(46,30,-10,'red'),(82,30,10,'gold'),(64,26,0,'violet')):
        with s.at(x,y,.66,a): s.part(s.rect(59.5,28,9,100,2),'wood','dome');[s.part(s.path(f'M64 8L{64+q*24} 22V64L64 50z'),m,'bev',r=3) for q in(-1,1)]
    s.part(s.path('M28 58H100L94 118C93 123 90 125 86 125H42C38 125 35 123 34 118z'),'leather','bev',r=14,tex=rough(.05,2.5));s.part(s.path('M24 52H104C109 52 109 68 104 68H24C19 68 19 52 24 52z'),'gold','dome');s.part(s.path('M32 104H96L95 114H33z'),'gold','dome')
    with s.at(64,86,.20): crystal_(s,'green')
@pack
def regen1(s): potion_(s)
@pack
def regen2(s): pile(s,((90,50,.68,12,'rose',False),(44,72,.78,-8,'green')),potion_)
@pack
def regen3(s):
    pile(s,((34,30,.42,-6,'rose',False),(94,30,.42,6,'sky',False),(64,26,.44,0,'violet',False),(20,56,.42,-8,'green',False),(108,56,.42,8,'gold',False),(48,54,.46,-3,'green',False),(80,54,.46,3,'rose',False)),potion_)
    s.part(s.rect(4,74,120,48,3),'wood','bev',r=4,tex=grain(0,.11,.6,14));s.paint(s.path('M6 97H122V99.500H6z'),0x1A0C08,.6,.3)
    for x in(4,108): s.part(s.rect(x,72,16,52,2),'wood','bev',r=4,t0=-.05)
    s.part(s.disc(64,98,19),'cream','bev',r=5)
    with s.at(64,98,.24): plus_(s)
@pack
def souls1(s): soul_(s)
@pack
def souls2(s): pile(s,((64,40,.60,0),(34,84,.62,-8),(94,84,.62,8)),soul_)
@pack
def souls3(s):
    s.part(s.path('M46 14C46-6 82-6 82 14',) if 0 else s.line('M46 18C46-4 82-4 82 18',6,False),'gold','dome');s.paint(s.rect(28,40,72,68),0x10263E);s.a[s.rect(28,40,72,68)]=1;s.c[s.rect(28,40,72,68)]=rgb(0x122A44);s.paint(s.disc(64,80,30),0x2CC0E0,.6,9.)
    pile(s,((64,58,.34,0),(46,86,.38,-8),(82,86,.38,8),(64,92,.40,0)),soul_)
    for x in(28,64,100): s.part(s.rect(x-3.5,38,7,72),'gold','dome',spec=.8)
    s.part(s.path('M10 42C18 26 40 14 64 14s46 12 54 28z'),'iron','bev',r=9);s.part(s.rect(14,38,100,8,4),'gold','dome');s.part(s.path('M22 106H106L112 122C112 125 108 126 104 126H24C20 126 16 125 16 122z'),'gold','bev',r=6);pile(s,((8,108,.24,-10),(120,108,.24,10)),soul_)
@pack
def souls4(s):
    pile(s,((64,14,.32,0),(50,34,.34,-6),(80,34,.34,6),(36,54,.36,-8),(64,54,.36,0),(92,54,.36,8)),soul_)
    for x in(34,94): s.part(s.line([(x,108),(x+(-8 if x<64 else 8),124)],11),'iron','dome')
    s.part(s.path('M12 70H116C122 96 104 118 64 118S6 96 12 70z'),'iron','dome',r=26,k=.8,spec=.6,tex=rough(.04));s.part(s.path('M6 62H122C128 62 128 76 122 76H6C0 76 0 62 6 62z'),'steel','dome',spec=.7)
    for x in(6,122): s.part(s.disc(x,86,9)&~s.disc(x,86,4.5),'gold','dome')
    with s.at(64,97,.30): soul_(s)
CARD=(('iron','stone','sky'),('bronze','leather','orange'),('steel','blue','sky'),('gold','orange','red'),('violet','violet','rose'))
def card_(i):
    def f(s):
        rim,face,gemc=CARD[i];s.part(s.rect(21,2,86,124,11),rim,'bev',r=6,spec=.8);s.part(s.rect(30,11,68,106,6),face,'bev',r=5,k=.6,gap=1.4,t0=-.14)
        for a in range(12): t=np.radians(30*a);s.paint(s.poly((64,52),(64+80*np.cos(t-.10),52+80*np.sin(t-.10)),(64+80*np.cos(t+.10),52+80*np.sin(t+.10)))&s.rect(31,12,66,104,5),0xFFFFFF,.13,.6)
        crown_(s,64,52,.42);s.part(s.rect(34,84,60,24,5),'dark','bev',r=3,gap=1.4)          # сюда игра пишет «VIP 3»
        for x,y in((29,10),(99,10),(29,118),(99,118)): s.part(s.disc(x,y,6),gemc,'dome',gap=1.2)
    f.size=384;f.ink=3.;return f
for _i in range(5): I[f'pack_vip_card{_i}']=card_(_i)
@pack
def vip_daily(s):
    s.part(s.path('M12 46C12 14 36 2 64 2s52 12 52 44z'),'violet','bev',r=7);s.part(s.path('M22 46C22 22 40 12 64 12s42 10 42 34z'),'dark','flat',t0=-.1);gems_(s,64,62,96,3,.36,4);crown_(s,64,40,.44)
    s.part(s.path('M10 62H118V114C118 119 115 122 110 122H18C13 122 10 119 10 114z'),'violet','bev',r=4,tex=grain(0,.05,.6,14))
    for x in(20,92): s.part(s.rect(x,62,16,60),'gold','bev',r=4)
    s.part(s.rect(6,56,116,13,4),'gold','dome');s.part(s.path('M48 52H80V76C80 84 72 89 64 91 56 89 48 84 48 76z'),'gold','bev',r=5)
    with s.at(64,70,.20): crystal_(s,'red')
@pack
def vip_luck(s):
    s.part(s.disc(64,64,61),'gold','bev',r=9,spec=.8);s.part(s.disc(64,64,47),'bronze','bev',r=5,gap=1.4)
    with s.at(66,68,.72): I['star_fortune'](s)
@pack
def vip_slot(s):
    s.part(s.rect(6,6,100,100,14),'gold','bev',r=7,spec=.8);s.part(s.rect(16,16,80,80,8),'dark','bev',r=5,gap=1.4)
    with s.at(56,58,.60): s.part(s.path('M64 58C22 58 4 84 4 116C4 122 8 124 12 124H116C120 124 124 122 124 116C124 84 106 58 64 58z'),'blue','dome',r=22,k=.8);s.part(s.disc(64,30,29),'blue','dome',k=.85);s.paint(s.disc(53,20,8,5.5,-40),0xFFFFFF,.55,1.)
    with s.at(98,98,.46): plus_(s)
def rich_(s):
    """сундук чемпионов: лиловый, с камнями по крышке"""
    for x,y,a in((36,14,-16),(64,6,0),(92,14,16)):
        with s.at(x,y,.24,a): shard(s,'sky')
    chest_(s,'violet','gold');s.part(s.disc(64,68,8),'red','dome',spec=.9)
    for x in(30,98): s.part(s.disc(x,36,5),'sky','dome',spec=.9,gap=1)
def big(n,k=192):
    def w(f): I[n]=f;f.size=k;f.ink=3.6;return f
    return w
@big('gear_hoard')
def _1(s): chest_(s)
@big('chest_veteran')
def _2(s): pile(s,((64,34,.50,0),(34,88,.54,0),(94,88,.54,0)),chest_)
@big('chest_elite')
def _3(s): rich_(s)
@big('chest_champion')
def _4(s): pile(s,((64,36,.50,0),(34,90,.52,0),(94,90,.52,0)),rich_)
# ================= вещи: оружие, шлемы, щиты. Похожи на модели из gear.py =================
def gear_(f): I['gear_'+f.__name__.strip('_')]=f;f.size=192;f.ink=3.6;return f
def hilt_(s,grip,g='gold',y=88,gem='red',n=5):
    s.part(s.rect(58,y,12,30,4),grip,'dome')
    for i in range(n): s.part(s.line([(58,y+6+i*5.4),(70,y+3+i*5.4)],2.2),g,'dome',gap=0,sh=.3)
    s.part(s.disc(64,y+32,8),g,'dome',spec=.8)
@gear_
def _sword(s):
    with s.at(64,64,1.22,45): sword(s)
@gear_
def _cleaver(s):
    with s.at(64,64,1.20,45):
        for y in(24,42,60): s.part(s.poly((52,y+14),(38,y),(52,y-4)),'bone','ridge',r=3)
        s.part(s.path('M50 88V14C52 4 60-2 72-4 82 10 86 40 82 62L78 88z'),'steel','bev',r=9,spec=.7,tex=rough(.03));s.paint(s.path('M80 16C83 34 82 52 79 66L75 86H72C78 60 80 40 76 12z'),0xFFFFFF,.75,.7)
        for y in(26,40,54): s.part(s.path(f'M58 {y+10}C64 {y+8} 70 {y+2} 73 {y-6} 74 {y+4} 68 {y+13} 59 {y+15}z'),'red','ridge',r=3,gap=.8,sh=.3)
        s.part(s.path('M44 82H84C89 82 89 95 84 95H44C39 95 39 82 44 82z'),'leather','dome');hilt_(s,'bone','bark',95)
@gear_
def _icicle(s):
    with s.at(64,64,1.20,45):
        for a,b,c in(((52,74),(34,58),(52,52)),((76,66),(94,48),(76,44)),((54,48),(40,34),(55,30))): s.gem([((a,b,c),.72)],'sky',line=.4)
        s.gem([(((64,-6),(78,18),(64,24)),.55),(((64,-6),(64,24),(50,18)),.92),(((50,18),(64,24),(64,84),(52,80)),.76),(((78,18),(76,80),(64,84),(64,24)),.42)],'sky',line=.7);s.paint(s.path('M56 26 60 28 60 74 57 72z'),0xFFFFFF,.55,.6)
        s.gem([(((64,74),(100,84),(64,96)),.42),(((64,74),(64,96),(28,84)),.80)],'blue',line=.6);hilt_(s,'blue','steel',94);s.glint(58,14,14,.9)
@gear_
def _sun(s):
    with s.at(60,66,1.16,45):
        s.part(s.path('M56 86C52 58 54 26 78-2 86-8 96-8 104-6 100 4 96 10 92 18 84 42 80 62 78 86z'),'gold','bev',r=7,spec=.9);s.part(s.path('M63 82C60 56 64 30 82 8 76 34 70 56 70 82z'),'teal','bev',r=3,gap=1.2);s.paint(s.path('M90 6C82 30 76 56 75 84L78 84C80 62 84 42 92 18z'),0xFFFFFF,.8,.6)
        s.part(s.path('M36 78C44 88 54 84 64 84s22 4 30-6c5 8 2 17-6 18H42C34 96 30 87 36 78z'),'gold','dome',spec=.8);s.part(s.disc(64,90,5.5),'red','dome',spec=.9);hilt_(s,'red','gold',95)
@gear_
def _fang(s):
    with s.at(58,68,1.14,45):
        s.fire(s.path('M54 88C46 74 40 66 44 54 50 58 50 50 48 40 56 44 58 36 56 24 66 26 70 14 70 2L84 14 80 88z'),r=16,low=.4,gap=0);s.part(s.path('M58 88C56 58 62 26 88-8 90 26 84 60 78 88z'),'red','ridge',r=9,spec=.8);s.paint(s.path('M66 82C66 56 72 30 84 8 82 36 78 60 74 82z'),0xFFC040,.8,1.4)
        for q in(0,1):
            with s.at(flip=q): s.part(s.path('M62 78C48 72 38 74 30 82 38 82 40 86 38 92 46 88 50 90 50 98 56 94 62 94 64 96z'),'orange','ridge',r=4)
        s.part(s.disc(64,87,7),'gold','dome',spec=.9);hilt_(s,'red','gold',96)
@gear_
def _sickle(s):
    with s.at(58,70,1.10,38):
        s.part(s.path('M58 40C58 6 88-14 118 4 134 16 138 40 126 60 124 36 112 20 94 20 80 20 72 30 72 44z'),'violet','bev',r=8,spec=.6,t0=-.16);s.paint(s.path('M126 60C124 36 112 20 94 20 80 20 72 30 72 44L69 42C69 26 80 14 95 14 116 14 128 32 128 54z'),0x8CFFD0,.95,.7)
        for x,y,a in((68,6,-30),(88,-8,-5),(112,-4,25),(130,14,55)):
            with s.at(x,y,.24,a): s.part(s.poly((64,0),(84,70),(44,70)),'bone','ridge',r=9)
        s.part(s.path('M57 40H72L70 122C70 128 59 128 59 122z'),'bone','dome',tex=lambda s,sh,d:.10*np.sin(np.arange(sh[0])/s.K*.8)[:,None]);s.part(s.path('M50 34C58 30 70 30 78 34 84 44 78 54 64 54S44 44 50 34z'),'bone','dome',r=10);s.paint(s.disc(58,42,3.6),0x0C3A2C);s.paint(s.disc(70,42,3.6),0x0C3A2C);s.paint(s.disc(58,42,1.8),0x8CFFD0,1.,.4);s.paint(s.disc(70,42,1.8),0x8CFFD0,1.,.4);s.part(s.disc(64,124,8),'violet','dome')
def helm_(s,mat,band,d='M14 78C10 30 32 8 64 8s54 22 50 70z'): s.part(s.path(d),mat,'dome',r=40,k=.85,spec=.5);s.part(s.path('M10 68H118C123 68 123 88 118 88H10C5 88 5 68 10 68z'),band,'dome',spec=.8)
@gear_
def _cap(s):
    s.part(s.path('M50 14C40-2 52-14 72-16 66-10 72-6 80-8 74 0 78 8 74 16z'),'red','dome');helm_(s,'orange','steel');s.part(s.path('M57 6H71V70H57z'),'steel','bev',r=4)
    for q in(0,1):
        with s.at(flip=q): s.part(s.path('M14 60C18 34 30 18 46 10L52 14C38 24 28 40 24 62z'),'steel','bev',r=4);s.part(s.path('M8 86H36L32 116C26 124 16 122 12 114z'),'orange','bev',r=6,t0=-.05)
    s.part(s.path('M38 86 46 98 54 87 64 99 74 87 82 98 90 86z'),'cream','dome')
    for x in(18,41,64,87,110): s.part(s.disc(x,78,4.4),'gold','dome',gap=1)
@gear_
def _bearhood(s):
    fur=lambda s,sh,d:.10*s.noise(sh,.6,3.2)
    s.part(s.path('M10 74C2 92 4 112 12 126 18 118 24 120 28 128 36 118 46 120 52 126H76C84 120 92 118 100 128 104 120 110 118 116 126 124 112 126 92 118 74z'),'leather','dome',r=20,k=.8,tex=fur)
    for q in(0,1):
        with s.at(flip=q): s.part(s.disc(24,26,19),'leather','dome',tex=fur);s.part(s.disc(24,27,10),'cream','dome',gap=0,sh=.3,t0=-.12)
    s.part(s.path('M8 66C8 28 32 12 64 12s56 16 56 54c0 24-18 40-56 40S8 90 8 66z'),'leather','dome',r=40,k=.85,tex=fur);s.paint(s.path('M34 100C36 92 50 88 64 88s28 4 30 12c0 20-60 20-60 0z'),0x240A0C,1.)
    for x in(42,53,75,86): s.part(s.poly((x-5,94),(x+5,94),(x,110 if x in(42,86) else 103)),'bone','ridge',r=3,gap=1)
    s.part(s.path('M34 78C34 60 48 54 64 54s30 6 30 24c0 14-14 20-30 20S34 92 34 78z'),'cream','dome',r=22,k=.8,t0=-.05);s.part(s.path('M50 62C50 54 78 54 78 62 78 72 70 78 64 78S50 72 50 62z'),'dark','dome',spec=.9);s.paint(s.line('M64 78V88',3),0x3A1C18)
    for q in(0,1):
        with s.at(flip=q): s.part(s.disc(36,50,7),'gold','dome',spec=.9);s.paint(s.disc(37,51,3.4),0x120A10);s.part(s.path('M22 40C30 34 42 38 50 46 40 48 30 48 22 40z'),'leather','dome',t0=-.16,gap=1)
@gear_
def _icecrown(s):
    for x,w,h,b in((18,12,60,0),(110,12,60,0),(40,14,84,1),(88,14,84,1),(64,17,108,1)):
        y=100;top=y-h;s.gem([(((x,top),(x+w,top+h*.34),(x+w*.8,y),(x,y)),.44),(((x,top),(x,y),(x-w*.8,y),(x-w,top+h*.34)),.88)],'sky',line=.8);s.paint(s.path(f'M{x-w*.6} {top+h*.38}L{x-w*.2} {top+h*.3}V{y-8}H{x-w*.5}z'),0xFFFFFF,.45,.8)
    s.part(s.path('M4 86C40 100 88 100 124 86L118 114C86 126 42 126 10 114z'),'sky','dome',r=11,spec=.8);s.gem([(((64,86),(80,102),(64,120)),.36),(((64,86),(64,120),(48,102)),.84)],'blue',line=.7);s.part(s.disc(26,103,6),'white','dome');s.part(s.disc(102,103,6),'white','dome');s.glint(56,26,16,.9)
@gear_
def _sandcrown(s):
    for q in(0,1):
        with s.at(flip=q): s.part(s.path('M16 84C-6 62-2 26 14 0 14 26 24 44 42 58z'),'gold','dome',r=9);s.part(s.path('M20 100 34 96 32 134 14 130z'),'teal','bev',r=3,tex=lambda s,sh,d:.22*np.sign(np.sin(np.arange(sh[0])/s.K*.9))[:,None])
    s.part(s.path('M16 92 20 40 34 60 44 22 56 52 64 8 72 52 84 22 94 60 108 40 112 92z'),'gold','bev',r=6,spec=.8);s.part(s.disc(64,52,15),'gold','dome',spec=.9);s.part(s.disc(64,52,10),'orange','dome',gap=1.2,spec=.9);s.part(s.path('M10 80C44 92 84 92 118 80L114 106C82 116 46 116 14 106z'),'gold','dome',r=10,spec=.8)
    for x,y,m in((26,96,'red'),(45,100,'teal'),(64,102,'red'),(83,100,'teal'),(102,96,'red')): s.part(s.disc(x,y,6),m,'dome',spec=.9,gap=1.3)
@gear_
def _hornskull(s):
    rib=lambda s,sh,d:.11*np.sin((np.arange(sh[0])[:,None]*.8+np.arange(sh[1])[None,:]*.35)/s.K*1.1)
    for q in(0,1):
        with s.at(flip=q): s.part(s.path('M50 44C46 14 24-2 4 8-20 22-18 66 4 82 10 86 18 84 20 78 6 70-2 44 8 30 16 20 32 32 36 54z'),'bark','dome',r=11,tex=rib,t0=.05)
    s.part(s.path('M64 14C38 14 28 34 32 56 34 68 42 74 44 88L50 118C52 126 60 128 64 128S76 126 78 118L84 88C86 74 94 68 96 56 100 34 90 14 64 14z'),'bone','dome',r=24,k=.8)
    for q in(0,1):
        with s.at(flip=q): s.paint(s.path('M34 54C42 44 56 52 58 64 50 72 36 70 34 54z'),0x0E1A1C);s.paint(s.disc(46,60,8),0x40FFB0,.9,2.4);s.paint(s.disc(46,60,3.6),0xE8FFF0,1.,.6);s.paint(s.path('M55 98C58 96 61 102 60 114 55 112 54 104 55 98z'),0x1A1416)
    s.paint(s.line('M64 20 60 32 66 42',2.4),0x6A5648,.8)
@gear_
def _wyrmhelm(s):
    sc=lambda s,sh,d:(lambda x,y:.15*np.cos((x/7.5+np.floor(y/7)*.5)*2*np.pi)*(1-(y/7)%1)-.10*((y/7)%1))(*(np.meshgrid(np.arange(sh[1])/s.K/s.u,np.arange(sh[0])/s.K/s.u)))
    for q in(0,1):
        with s.at(flip=q): s.part(s.path('M36 38C16 28 6 8 12-16 22 0 38 10 56 18z'),'bone','dome',r=9,t0=-.06);s.part(s.path('M20 60C2 50-10 56-16 70-8 70-4 76-6 86 2 82 8 86 8 96 16 90 24 90 28 94z'),'orange','ridge',r=5);s.part(s.path('M18 84 36 96 34 126C24 122 16 106 18 84z'),'red','dome',tex=sc)
    s.part(s.path('M14 70C10 34 32 14 64 14s54 20 50 56C112 84 100 92 92 104H36C28 92 16 84 14 70z'),'red','dome',r=36,k=.85,spec=.4,tex=sc)
    for y,k in((10,1.),(26,.8),(40,.62)): s.part(s.poly((64,y-22*k),(64+9*k,y+10),(64-9*k,y+10)),'gold','ridge',r=4)
    s.part(s.path('M40 82C42 66 52 60 64 60s22 6 24 22l4 22H36z'),'red','dome',r=16,k=.8,tex=sc,t0=.06);s.paint(s.disc(55,78,3.4,2.6),0x24060A);s.paint(s.disc(73,78,3.4,2.6),0x24060A)
    for q in(0,1):
        with s.at(flip=q): s.part(s.path('M20 58C28 46 46 50 54 62 44 70 28 70 20 58z'),'gold','dome',spec=.9);s.paint(s.path('M38 52C42 56 42 64 38 68 35 64 35 56 38 52z'),0x180408);s.part(s.path('M12 48C26 36 48 42 58 58 44 54 28 54 12 48z'),'red','dome',t0=-.14,gap=1.2)
    for x,h in((42,20),(53,13),(64,13),(75,13),(86,20)): s.part(s.poly((x-5,100),(x+5,100),(x,100+h)),'bone','ridge',r=3,gap=1)
def boss_(s,mat='steel',r=17): s.part(s.disc(64,64,r),mat,'dome',spec=.9)
@gear_
def _boards(s):
    s.part(s.disc(64,64,60),'wood','flat',tex=lambda s,sh,d:grain(90,.13)(s,sh,d)-.5*(np.abs(np.sin(np.arange(sh[1])/s.K*.192))<.075)[None,:]);s.paint(s.disc(76,78,58)&~s.disc(56,54,56),0x1A0A08,.4,4.);s.part(s.disc(64,64,61)&~s.disc(64,64,49),'steel','bev',r=6,spec=.7)
    for i in range(8): a=np.radians(45*i+22.5);s.part(s.disc(64+55*np.cos(a),64+55*np.sin(a),4),'gold','dome',gap=1)
    s.part(s.disc(64,64,25),'iron','bev',r=5);boss_(s)
@gear_
def _slab(s):
    s.part(s.path('M22 14 52 4 78 6 108 16 112 58C110 90 90 112 64 126 38 112 18 90 16 58z'),'stone','bev',r=9,tex=rough(.07,2.5));s.part(s.path('M34 26 64 18 94 26 97 58C95 80 82 98 64 108 46 98 33 80 31 58z'),'stone','bev',r=5,gap=1.3,t0=-.12,tex=rough(.05,2.5))
    m=(s.poly((64,30),(82,54),(64,70),(46,54))&~s.poly((64,41),(73,54),(64,61.5),(55,54)))|s.line('M64 66V98',7);s.paint(m,0xFF9A18,.8,4.);s.part(m,'gold','bev',r=2.5,gap=0,sh=0,spec=.9)
    for x,y,k,a in((24,18,.34,-20),(106,76,.30,40),(36,108,.26,-50)):
        with s.at(x,y,k,a): s.part(s.path('M64 100C30 100 16 70 24 40 40 50 54 40 64 20 74 40 88 50 104 40 112 70 98 100 64 100z'),'green','bev',r=14)
@gear_
def _shell(s):
    s.part(s.disc(64,64,58),'white','dome',r=9,rimc=0x60C0FF,rim=.7);P=lambda r,a:(64+r*np.cos(np.radians(a)),64+r*np.sin(np.radians(a)));F=[]
    for i in range(9):
        a=40*i-90;b=.56+.38*np.cos(np.radians(a+20+126));F.append(((P(47,a),P(47,a+40),P(26,a+40),P(26,a)),float(np.clip(b,.2,.95))));F.append(((P(26,a),P(26,a+40),(64,64)),float(np.clip(b+.10,.3,.95))))
    s.gem(F,'sky',line=.7)
    for i in range(6):
        a=60*i-60;x,y=P(40,a)
        with s.at(x,y,.24,a+90): s.part(s.poly((64,-10),(92,90),(36,90)),'white','ridge',r=14,rimc=0x60C0FF)
    s.gem([(((64,44),(80,72),(64,78)),.30),(((64,44),(64,78),(48,72)),.92)],'sky',line=.8)
@gear_
def _mirror(s):
    for i in range(12):
        a=30*i;x,y=64+50*np.sin(np.radians(a)),64-50*np.cos(np.radians(a))
        with s.at(x,y,.30 if i%3 else .40,a): s.part(s.poly((64,-6),(92,80),(36,80)),'gold','ridge',r=14)
    s.part(s.disc(64,64,50),'gold','bev',r=9,spec=.9);s.part(s.disc(64,64,37),'sky','bev',r=4,gap=1.8,t0=.05);s.paint(s.path('M34 78 82 28 94 40 46 92z')&s.disc(64,64,35),0xFFFFFF,.6,1.);s.paint(s.path('M56 98 98 54 100 62 64 100z')&s.disc(64,64,35),0xFFFFFF,.4,1.)
    for a in(45,135,225,315): s.part(s.disc(64+43*np.cos(np.radians(a)),64+43*np.sin(np.radians(a)),5.5),'red','dome',spec=.9,gap=1.2)
@gear_
def _scales(s):
    for x,y,a in((16,14,-40),(112,14,40),(6,60,-90),(122,60,90),(64,128,180)):
        with s.at(x,y,.34,a): s.part(s.poly((64,-10),(90,90),(38,90)),'bone','ridge',r=12)
    m=s.path('M14 16C40 22 50 14 64 6 78 14 88 22 114 16 116 70 104 100 64 124 24 100 12 70 14 16z');s.part(m,'red','bev',r=6,t0=-.16)
    for j in range(9,-1,-1):
        for i in range(-1,8):
            x=12+i*17+(8.5 if j%2 else 0);y=8+j*13;q=s.path(f'M{x-9} {y-10}H{x+9}V{y+4}C{x+8} {y+10} {x+4} {y+14} {x} {y+17} {x-4} {y+14} {x-8} {y+10} {x-9} {y+4}z')&m
            if q.sum()>120: s.part(q,'red','bev',r=4,gap=.9,sh=.35,spec=.4)
    s.part(s.disc(64,56,24,17),'gold','dome',spec=.9,gap=2.4);s.paint(s.path('M64 40C71 50 71 62 64 72 57 62 57 50 64 40z'),0x180408);s.paint(s.disc(55,49,4),0xFFFFFF,.95,.4)
@gear_
def _tomb(s):
    s.part(s.path('M18 122V48C18 18 38 4 64 4s46 14 46 44V122C96 128 32 128 18 122z'),'stone','bev',r=9,tex=rough(.07,2.6));s.part(s.path('M30 112V50C30 28 44 17 64 17s34 11 34 33V112z'),'stone','bev',r=4,gap=1.2,t0=-.13,tex=rough(.05,2.6))
    with s.at(64,48,.38): skull_(s,'bone',0x123A30);s.paint(s.disc(40,64,8),0x60FFC0,1.,2.);s.paint(s.disc(88,64,8),0x60FFC0,1.,2.)
    for x in(40,56,72,88): m=s.poly((x,78),(x+5,85),(x,92),(x-5,85))&~s.poly((x,82),(x+2,85),(x,88),(x-2,85));s.paint(m,0x30FFB0,.7,1.6);s.paint(m,0xC8FFE8,1.)
    s.paint(s.rect(40,99,48,3,1),0x20202E,.6);s.paint(s.rect(48,105,32,3,1),0x20202E,.6);s.paint(s.line('M20 74 32 80 28 92M108 30 98 36 102 46',2.6),0x15121C,.85)
    for x,y,k,a in((24,26,.30,-30),(106,100,.30,50),(22,116,.34,-20)):
        with s.at(x,y,k,a): s.part(s.path('M64 100C30 100 16 70 24 40 40 50 54 40 64 20 74 40 88 50 104 40 112 70 98 100 64 100z'),'green','bev',r=14)
# ================= сборка =================
def build(name,out=ICONS,size=None):
    f=I[name];s=Art(size or getattr(f,'size',128));s.name=name;f(s);s.done(getattr(f,'ink',4.6)).save(f'{out}/{name}.png',optimize=True);g=getattr(s,'fit',1);print(name,'ужат до',round(1/g,2)) if g>1.12 else 0
def main(a):
    from multiprocessing import Pool
    out=a[0] if a else ICONS;os.makedirs(out,exist_ok=True);N=a[1:] or list(I)
    with Pool(4) as p: p.starmap(build,[(n,out) for n in N],chunksize=1)
if __name__=='__main__': main(sys.argv[1:])
