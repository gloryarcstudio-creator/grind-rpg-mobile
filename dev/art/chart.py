"""Карта мира: тень и подложка меток, подложка под имена, рама с тенью по краю, указатель отряда и виды земель для карточки.
chart.py [ПАПКА] — по умолчанию Icons проекта. Виды земель (view_N) собираются из land_N той же папки проекта."""
import sys,os
import numpy as np
from PIL import Image
import frames as F
from frames import grid,box,sm,rgb,aa,over,metal,rope,ink,S
HOME='../UnityProject/Assets/Resources/Icons'
def shade(name='pin_shade',N=96):
    """мягкая тень метки на земле: лежит под ней, шире, чем выше"""
    x,y=grid(N,N);d=np.hypot((x-N/2)/(N*.47),(y-N/2)/(N*.47));a=.62*(1-sm(.30,1.,d));F.save(name,np.broadcast_to(rgb(0x0B0C1C),(*x.shape,3)),a)
def plaque(name='plaque',N=96):
    """тёмная подложка под имя: края тают, поэтому на карте нет ни одной чужой линии"""
    x,y=grid(N,N);d=box(x,y,N,N,34.);a=.72*sm(0,30,d);F.save(name,np.broadcast_to(rgb(0x14142A),(*x.shape,3)),a)
def rim(name='pin_rim',N=128):
    """железный ободок метки: белый металл, цвет даёт код"""
    x,y=grid(N,N);d=N/2-2-np.hypot(x-N/2,y-N/2);c=np.broadcast_to(rgb(0x0B0A12),(*x.shape,3)).copy();a=aa(d)*aa(14.-d)
    m=metal(rope(d,3.,12.5,5.),'steel',1.,.7);g=np.clip(.30+.86*m.mean(-1,keepdims=True),0,1)*np.ones(3);c,a=over(c,a,g,aa(d-3.)*aa(12.5-d));F.save(name,c,a)
def bed(name='pin_bed',N=128):
    """дно метки: в середине светлее, под ободком тень"""
    x,y=grid(N,N);d=N/2-6-np.hypot(x-N/2,y-N/2);t=np.hypot((x-N*.46)/(N*.5),(y-N*.40)/(N*.5));k=np.clip(1.08-.52*t,.30,1)*(.55+.45*sm(8,22,d));F.save(name,k[...,None]*np.ones(3),aa(d))
def me(name='pin_me',N=160):
    """указатель отряда: золотой круг с клювом, клюв смотрит вверх. Лицо героя кладёт код"""
    x,y=grid(N,N);cx=N/2;cy=N/2;R=N*.315;r=np.hypot(x-cx,y-cy);dc=R-r
    tip=N*.035;w=R*.80;t=np.clip((y-tip)/(cy-R*.52-tip),0,1.3);db=(w*t**.92-abs(x-cx))*.80;db=np.minimum(db,(cy-R*.52)-y);db=np.minimum(db,(y-tip)*.9)
    d=np.maximum(dc,db);c=np.broadcast_to(rgb(0x0B0A12),(*x.shape,3)).copy();a=aa(d+4.5)
    from scipy import ndimage as nd
    e=nd.distance_transform_edt(d>0)/S;H=np.minimum(e,7.)*.95;H=nd.gaussian_filter(H,S*.8);m=metal(H,'gold',1.,.8);c,a=over(c,a,m,aa(d))
    c,a=over(c,a,np.broadcast_to(rgb(0x3A1E08),(*x.shape,3)),aa(R-6.5-r));c,a=over(c,a,np.broadcast_to(rgb(0x1A1826),(*x.shape,3)),aa(R-8.5-r));F.save(name,c,a)
def frame(name='chart',N=192):
    """рама листа карты: тонкая бронза и тень внутрь, середина пустая"""
    x,y=grid(N,N);d=box(x,y,N,N,9.);inn=sm(8,40,d);a=.62*(1-inn)**1.6*aa(d);c=np.broadcast_to(rgb(0x0A0A1A),(*x.shape,3)).copy()
    c,a=over(c,a,np.broadcast_to(rgb(0x0B0A12),(*x.shape,3)),aa(d)*aa(10.-d));H=rope(d,2.,8.,3.2);c,a=over(c,a,metal(H,'bronze',1.,.6),aa(d-2.)*aa(8.-d));F.save(name,c,a)
CARDS='../UnityProject/Assets/Resources/Loading'
SEE=((.80,.10,.58),(.95,.08,.60),(1.,.08,.60),(1.,.09,.62),(.84,.08,.60),(.82,.08,.60))       # правый край, верх и ширина куска открытки (postcards.py) в долях: дом и горы должны попасть в правую половину
def views(W=410,H=300):
    """вид земли для карточки: слева тает, чтобы слова читались, углы круглые"""
    for i,(r,t,w) in enumerate(SEE):
        im=Image.open(f'{CARDS}/card{i}.jpg').convert('RGB');x1=r*im.width;x0=x1-w*im.width;y0=t*im.height;p=np.asarray(im.resize((W,H),Image.LANCZOS,(x0,y0,x1,y0+(x1-x0)*H/W)),float)/255
        y,x=np.mgrid[0:H,0:W]+.5;d=box(x,y,W,H,18.);a=np.clip(d+.5,0,1)*sm(.34,.78,x/W)*(1-.30*sm(.70,1.,y/H))
        Image.fromarray((np.clip(np.dstack([p,a]),0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{F.OUT}/view_{i}.png')
if __name__=='__main__': shade();plaque();rim();bed();me();frame();views()
