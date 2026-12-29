"""Снимок модели → рисованный значок: свет слева сверху, холодный отсвет справа, тень книзу, мазок и толстый тёмный контур, как у значков из signs.py.
gloss.py ПАПКА_СНИМКОВ ПАПКА_ИКОНОК РАЗМЕР [контур, единиц из 128]"""
import sys,os,glob,numpy as np
from PIL import Image
from scipy import ndimage as nd
from faces import kuwahara,rgb
INK=rgb(0x15121C);N=512
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def gloss(im,px,ink=3.6,cold=0x86A8FF):
    k=N/max(im.size);im=im.convert('RGBA');P=np.asarray(im,float)/255;P=P.copy();P[...,:3]*=P[...,3:];w,h=round(im.width*k),round(im.height*k)
    P=np.stack([np.asarray(Image.fromarray(P[...,i].astype('float32')).resize((w,h),Image.LANCZOS)) for i in range(4)],-1);p=np.zeros((N,N,4));y0,x0=(N-h)//2,(N-w)//2;p[y0:y0+h,x0:x0+w]=P;p=np.clip(p,0,1);a=p[...,3];c=p[...,:3]/np.maximum(a,1e-3)[...,None]
    M=a>.4;ys,xs=np.where(M);y,x=np.mgrid[0:N,0:N];v=np.clip((y-ys.min())/max(1,ys.max()-ys.min()),0,1);u=np.clip((x-xs.min())/max(1,xs.max()-xs.min()),0,1)
    # пустота вокруг фигуры не должна затемнять край: размываем с весом
    W=lambda q,s:nd.gaussian_filter(q*a,s)/np.maximum(nd.gaussian_filter(a,s),.05)
    L=c.mean(-1);big=W(L,16);fine=W(L,4);L2=np.clip(big+1.45*(fine-big)+1.25*(L-fine),0,1.2);c=c*(L2/np.maximum(L,.02))[...,None]
    m=W(L,60).mean();c=np.clip(c,0,1.3);g=c.mean(-1,keepdims=True);c=g+(c-g)*1.22;c=np.clip(c,0,1.3)**1.12
    key=np.clip(1.20-.30*u-.34*v,.62,1.2)[...,None];c=c*key*(np.array([1.05,1.,.94])*np.clip(key,0,1)+np.array([.80,.92,1.16])*np.clip(1-key,0,1))
    d=nd.distance_transform_edt(M);s=nd.gaussian_filter(M*1.,5);gy,gx=np.gradient(s);e=np.exp(-d/13.)
    c=c+rgb(cold)*(np.clip(-(gx*.72+gy*.5)*16,0,1)*e*.62)[...,None]*(.45+.8*L[...,None])+rgb(0xFFF0C8)*(np.clip((gx*.5+gy*.75)*16,0,1)*np.exp(-d/8.)*.38)[...,None]*(.4+.9*L[...,None])
    q=np.clip(c,0,1)*a[...,None]+INK*(1-a[...,None]);q=kuwahara(q,3);out=nd.distance_transform_edt(~M);R=ink*N/128;b=np.clip(R-out+.5,0,1)
    c=np.where(M[...,None],q,INK);A=np.maximum(a,b)
    # контур не должен обрезаться краем картинки там, где фигура сама уходит за край
    o=np.dstack([c*A[...,None],A]);o=np.stack([np.asarray(Image.fromarray(o[...,i].astype('float32')).resize((px,px),Image.LANCZOS)) for i in range(4)],-1);o[...,:3]/=np.maximum(o[...,3:],1e-4)
    return Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8'),'RGBA')
if __name__=='__main__':
    src,out,px=sys.argv[1],sys.argv[2],int(sys.argv[3]);ink=float(sys.argv[4]) if len(sys.argv)>4 else 3.6;os.makedirs(out,exist_ok=True)
    for f in sorted(glob.glob(src+'/*.png')): gloss(Image.open(f),px,ink).save(os.path.join(out,os.path.basename(f).replace('icon_','gear_')),optimize=True)
