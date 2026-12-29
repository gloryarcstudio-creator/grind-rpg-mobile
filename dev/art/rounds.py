"""Круглые портреты боссов для карты: тёмный кружок с красным ободком, как у героев face_*. py/bin/python rounds.py [ПАПКА]"""
import os,sys,numpy as np
from PIL import Image
ICONS=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../UnityProject/Assets/Resources/Icons')
rgb=lambda c:np.array([(c>>16)&255,(c>>8)&255,c&255])/255.
N,S=128,4;Y,X=(np.mgrid[0:N*S,0:N*S]+.5)/S-N/2;R=np.hypot(X,Y)
for name,bg in dict(bear=0x3A2A1C,golem=0x3A3226,frost=0x12365C,king=0x4A3414,dragon=0x4A1410,necro=0x163A34).items():
    f=Image.open(f'{ICONS}/boss_{name}.png').convert('RGBA');b=f.getbbox();s=max(b[2]-b[0],b[3]-b[1]);x,y=(b[0]+b[2]-s)//2,b[1];m=round(s*.03);f=f.crop((x-m,y-m,x+s+m,y+s+m)).resize((N*S,)*2,Image.LANCZOS)
    p=np.asarray(f,float)/255;a=p[...,3:];c=rgb(bg)*np.clip(1.9-R/38-.012*Y,.25,2)[...,None];c=np.clip(c,0,1)*(1-a)+p[...,:3]*a;c*=np.clip(1.05-.5*np.clip((R-46)/16,0,1),0,1)[...,None]
    r=np.clip((R-55)*2,0,1)[...,None];c=c*(1-r)+rgb(0xF0584A)*np.clip(.85-.5*(Y/60),.35,1.4)[...,None]*r;l=np.clip(1.6-np.abs(R-55),0,1)+np.clip((R-61)*1.5,0,1);c*=(1-np.clip(l,0,1)*.88)[...,None]
    A=np.clip(63.3-R,0,1)[...,None];o=np.dstack([np.clip(c,0,1)*A,A]).reshape(N,S,N,S,4).mean((1,3));o[...,:3]/=np.maximum(o[...,3:],1e-4);Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8')).save(f'{ICONS}/lord_{name}.png',optimize=True)
