"""Кто колется в Знойных песках: скорпион, Царь-скорпион и кактусник. Скелеты и движения в desert.py (scorp, cactusman), здесь тела.
Панцирь скорпиона из пластин внахлёст, хвост гладкий, клешни зубастые; у Царя позолота, бирюзовая мозаика и ступенчатый алтарь на спине.
sting.py [scorpion king cactusman]"""
import os,sys
from concurrent.futures import ProcessPoolExecutor
import desert
from desert import *
from shelled import face,glow,lerp,lump0 as lump,bent0 as bar
from chitin import *
B='Body';mix=tuple_mix;TQ=0x2FA39A;LZ=0x2C5596;CO=0xC8553A
def bent(r,pts,rs,col,bone,n=6,sy=1.,crease=26):
    """как bar, но острое сходится в одну точку, а донышко, спрятанное в теле, не рисуется"""
    if rs[-1]>.004: return bar(r,pts,rs,col,bone,n,sy,crease)
    p=np.array(pts,float);d=np.gradient(p,axis=0);R_=[ring(q,x,n,t,sy=sy) for q,x,t in zip(p[:-1],rs,d)];v=np.vstack(R_+[p[-1:]]);K=len(R_);C=[hexc(x) for x in(col if np.ndim(col) else [col])];cc=lambda i:C[min(len(C)-1,int(i*len(C)/K))];f=[];c=[]
    for i in range(K):
        for k in range(n):
            a,b=i*n+k,i*n+(k+1)%n
            if i<K-1: f+=[[a,b,b+n],[a,b+n,a+n]];c+=[cc(i)]*2
            else: f.append([a,b,len(v)-1]);c.append(cc(i))
    f=np.array(f);x=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);m=np.repeat(p[:-1],n,axis=0).mean(0) if K==1 else None
    k0=np.array([p[min(K,int(t[0]//n))] for t in f]);
    if (x*(v[f].mean(1)-k0)).sum()<0: f=f[:,::-1]
    return M(v,f,np.array(c),wrow(r,len(v),bone),None,crease)
def net(r,P,bands,bone,crease=22,em=None,c=None):
    """полотно по рядам точек; bands[i](k) -> (цвет у ряда i, цвет у ряда i+1) или просто цвет"""
    P=np.array(P,float);R_,K=P.shape[:2];v=P.reshape(-1,3);f=[];cc=[];e=[]
    for i in range(R_-1):
        for k in range(K-1):
            b=bands[i](k) if callable(bands[i]) else bands[i];c0,c1=(b if isinstance(b,tuple) else (b,b));c0,c1=[x if isinstance(x,np.ndarray) else hexc(x) for x in(c0,c1)];a=i*K+k;f+=[[a,a+1,a+K+1],[a,a+K+1,a+K]];cc+=[[c0,c0,c1],[c0,c1,c1]];g=em(i,k) if em else 0.;e+=[g,g]
    cc=np.clip(np.array(cc),0,1);m=M(v,np.array(f),cc.mean(1),wrow(r,len(v),bone),np.array(e,float),crease);m.cc=cc;return face(m,v.mean(0) if c is None else V(*c))
def arch(r,rows,bands,bone,N=13,a=100,keel=((0,.06),(42,.05),(-42,.05)),back=.05,crease=22,em=None,zig=0.):
    """выгнутая пластина: rows — (z, полуширина, высота, низ)"""
    t=np.linspace(-a,a,N);P=[]
    for i,(z,w,h,y) in enumerate(rows):
        q=1+sum(d*np.exp(-((t-c)/9.)**2) for c,d in keel);R0=np.radians(t);P.append(np.c_[w*np.sin(R0)*q,y+h*np.cos(R0)*q,z-back*(np.abs(t)/a)**2-(zig*(np.arange(N)%2) if zig and i>=len(rows)-2 else 0)])
    return net(r,P,bands,bone,crease,em,(0,rows[0][3]-.05,(rows[0][0]+rows[-1][0])/2))
def sting(r,p,king=False,ck=1.):
    """p: панцирь тёмный, светлый, кромка, низ, ноги, суставы, яд, кость"""
    a,a2,c,lo,lg,j,gl,bn=p;o=[];L=(('.L',1),('.R',-1));TPv=[V(*q) for q in desert.TP];hi=mix(a2,1.20);HG=0xFFE9A8;dk=mix(a,.62);sp=(c,HG) if king else (a2,bn)
    o.append(sculpt(r,[ell((0,.30,-.04),(.265,.12,.44),lo,B,k=.04),ell((0,.31,.40),(.20,.09,.16),lo,'Head',k=.04),ell((0,.36,-.42),(.13,.10,.10),lo,B,k=.03)],.045,300,noise=.003,crease=60))
    Z=(.34,.225,.10,-.03,-.16,-.285,-.395,-.49);W=(.285,.330,.352,.350,.322,.275,.215);H=(.185,.215,.232,.228,.208,.178,.150);mos=(TQ,LZ,TQ,CO);N=17 if king else 15
    # рисунок спины: светлый хребет, тёмные пятна по бокам от него
    pat=lambda i,g:lambda t:g*(1+.16*np.exp(-(t/13)**2)-.42*np.exp(-((abs(t)-34)/10)**2)*(1 if i%2 else .75)+.08*np.exp(-((abs(t)-62)/12)**2))
    for i in range(6,-1,-1):
        z0,z1=Z[i]+.012,Z[i+1]-.030;w,h=W[i],H[i];rows=[(z0,w*.86,h*.82,.33),(z0-.030,w*.95,h*.95,.33),((z0+z1)/2+.015,w*1.015,h*1.055,.33),(z1+.036,w*1.03,h*1.09,.33),(z1+.022,w*1.05,h*1.115,.33),(z1+.006,w*1.065,h*1.135,.33),(z1-.006,w*1.045,h*1.105,.33),(z1+.004,w*.88,h*.88,.33)]
        f=pat(i,.96+.08*(i%2));cl=lambda x,g=1.:lambda t:hexc(x)*f(t)*g
        o+=plate(r,rows,[cl(dk),cl(a),cl(a2),cl(hi),cl(hi,1.05)]+([lambda t:mix(c,1.16),lambda t:c,lambda t:mix(c,.45)]),B,N)
        if king:      # бирюзовая мозаика полосой у края
            z=z1+.034;T=np.linspace(-92,92,24)
            for k in range(23):
                P_=[V((w*1.045+.004)*np.sin(np.radians(t)),.33+(h*1.105+.004)*np.cos(np.radians(t)),zz-.05*(abs(t)/100)**2) for zz in(z-.016,z+.018) for t in(T[k]+.7,T[k+1]-.7)];o.append(net(r,[P_[:2],P_[2:]],[mos[(k*3+i)%4]],B,20,None,(0,.28,z)))
        for t in((0,) if not king else (0,-42,42)): R0=np.radians(t);n=V(np.sin(R0),np.cos(R0),0);q_=V(w*1.05*np.sin(R0),.33+h*1.13*np.cos(R0),z1+.03);l=.070 if not king else (.12 if t else .09);o.append(thorn(r,q_,n,l,.026,sp,B,(0,0,-.075)))
        for s in(-1,1):       # боковые шипы
            if i<6: o.append(thorn(r,V(s*w*1.0,.365,z1+.055),(s,.12,-.25),.085+.03*king,.030,(a2,c) if not king else (c,HG),B,(0,.02,-.05)))
    NB=14 if king else 12
    # щит головы: гребни над глазами, вырез спереди
    kh=((26,.10),(-26,.10),(70,.05),(-70,.05));fh=lambda t:1+.14*np.exp(-(t/12)**2)-.34*np.exp(-((abs(t)-40)/13)**2);hd=lambda x:lambda t:hexc(x)*fh(t)
    o+=plate(r,[(.300,.262,.200,.33),(.345,.268,.212,.33),(.400,.262,.206,.33),(.470,.243,.178,.33),(.530,.208,.130,.335),(.562,.178,.093,.340),(.574,.160,.074,.340),(.560,.135,.055,.340)],[hd(dk),hd(a),hd(a2),hd(hi),hd(a2),hd(hi),lambda t:c,lambda t:mix(c,.6)],'Head',17,104,kh,.10,2)
    for s in(-1,1):
        for z,h_ in((.33,.075),(.42,.068)): o.append(thorn(r,V(s*.118,.505,z),(s*.2,1,-.2),h_,.024,(a2,c),'Head',(0,0,-.045)))
    if not king:
        for s in(-1,1):
            o.append(ball(r,(s*.098,.440,.535),(.048,.042,.034),0x1A1012,'Head'));o.append(glow(ball(r,(s*.102,.441,.556),(.034,.030,.024),gl,'Head',1.15,.9,8,3),1.));o.append(hose(r,[(s*.170,.488,.505),(s*.110,.484,.562),(s*.036,.446,.594)],[.010,.028,.012],[a,c],'Head',6,2,sy=.7))
            for x,y,z,q_ in((.168,.430,.490,.016),(.192,.415,.455,.013),(.032,.520,.455,.018)): o.append(glow(ball(r,(s*x,y,z),(q_,)*3,gl,'Head',1.1,.95,6,2),1.))
            o.append(hose(r,[(s*.062,.345,.540),(s*.088,.336,.625),(s*.076,.312,.695)],[.044,.048,.026],[a,a2,hi],'Maw',8,2));o.append(hose(r,[(s*.090,.318,.665),(s*.088,.287,.732),(s*.045,.262,.768)],[.026,.019,.002],[c,bn],'Maw',6,2));o.append(hose(r,[(s*.050,.318,.665),(s*.030,.292,.718),(s*.022,.270,.748)],[.018,.013,.002],[c,bn],'Maw',5,1))
    else: o+=kingface(r,p)
    # хвост: гладкие членики с валиком на конце, два гребня с шипами по спине
    KL=((34,.13,15),(-34,.13,15));SP=((0,.50),(.05,.74),(.18,.93),(.42,1.02),(.66,1.0),(.83,1.03),(.90,1.14),(.965,1.15),(1.,1.02),(1.01,.70))
    for i in range(4):
        p0,p1=TPv[i],TPv[i+1];d=p1-p0;n=np.cross(d/np.linalg.norm(d),V(1,0,0));n*=-1 if n@V(0,1,-1)<0 else 1;w=.138-.011*i;g=.92+.05*i;o.append(hose(r,[p1-d*.12,p1+d*.05],[w*.74,w*.66],[j,j],f'Tail{i}',8,1))
        o.append(bead(r,p0,p1,w,SP,[(0,dk),(.18,a),(.45,mix(a2,g)),(.80,mix(hi,g)),(.86,a2),(.90,c),(.965,mix(c,1.14)),(1.,mix(c,.7))],f'Tail{i}',NB,.96,n,KL,lambda q,t:1-(.42*np.exp(-((abs(t)-84)/20)**2)+.26*np.exp(-(t/11)**2)*(q>.2))*(q<.86)))
        for u,l in((.36,.070),(.64,.085),(.91,.115)):
            for s in(-1,1): e=p0+d*u+(n*.80+V(s*.56,0,0))*w*(1.10+.08*(u>.8));o.append(thorn(r,e,n*.95+V(s*.22,0,0),l,.022+.006*king,sp,f'Tail{i}',d*.11))
        if king: o.append(bead(r,p0+d*.38,p0+d*.62,w*1.10,((0,.86),(.14,1.04),(.24,1.06),(.28,1.02),(.30,1.0),(.70,1.0),(.72,1.02),(.76,1.06),(.86,1.04),(1.,.86)),[(0,mix(c,.8)),(.2,mix(c,1.12)),(.28,c),(.30,TQ),(.5,mix(TQ,1.2)),(.70,TQ),(.72,c),(.8,mix(c,1.12)),(1.,mix(c,.8))],f'Tail{i}',14,.96,n,KL))
    # жало: налитая ядом луковица и крюк
    e=TPv[4];q0,q1=e+V(0,-.02,-.05),e+V(0,.045,.29);o.append(bead(r,q0,q1,.132,((0,.36),(.07,.66),(.20,.94),(.40,1.07),(.60,1.03),(.76,.82),(.88,.60),(.95,.50),(1.,.46)),[(0,dk),(.2,a),(.5,a2),(.75,hi),(.88,c),(1.,mix(c,1.1))],'Tail4',NB,.96,(0,1,0),((0,.06,16),),lambda q,t:1-.38*np.exp(-((abs(t)-52)/18)**2)*(.15<q<.8)))
    for s,y in((-1,-.012),(1,-.012),(0,-.080)): o.append(glow(ball(r,e+V(s*.104,y,.10),(.056,.066,.100) if s else (.070,.060,.112),gl,'Tail4',1.15,.6,8,4),.85))
    o.append(hose(r,[e+V(0,.045,.255),e+V(0,.040,.35),e+V(0,-.040,.430),e+V(0,-.160,.448),e+V(0,-.285,.400)],[.064,.055,.042,.024,.002],[c,mix(c,1.1),bn,bn,gl],'Tail4',9,3,up=(0,1,.6)));o.append(glow(ball(r,e+V(0,-.262,.412),(.018,.040,.018),gl,'Tail4',1.1,1.,6,3),1.))
    for s in(-1,1): o.append(thorn(r,e+V(s*.07,.075,.02),(s*.45,.8,-.2),.125,.028,(a2,c),'Tail4',(0,0,-.05)))
    # клешни
    CP=((0,.44),(.06,.66),(.18,.90),(.36,1.05),(.56,1.06),(.74,.96),(.88,.80),(.97,.62),(1.,.40))
    for sd,s in L:
        P=lambda x,y,z:V(s*(.53+(x-.53)*ck),.37+(y-.37)*ck,.60+(z-.60)*ck);A,F,Q='Arm'+sd,'Fore'+sd,'Pinch'+sd
        o.append(hose(r,[(s*.17,.325,.32),(s*.28,.385,.375),(s*.41,.400,.465),(s*.515,.360,.555)],[.050,.080,.084,.056],[lg,a,a2,hi],A,8,3));o.append(ball(r,(s*.52,.362,.565),(.070,.066,.070),j,F,1.6,.8,8,4))
        for x,z in((.29,.375),(.40,.455)): o.append(thorn(r,(s*x,.450,z),(0,1,-.2),.085,.022,(a2,c),A,(0,0,-.03)))
        o.append(bead(r,P(.525,.37,.585),P(.550,.378,1.0),.165*ck,CP,[(0,dk),(.18,a),(.45,a2),(.75,hi),(.90,a2),(.97,c),(1.,mix(c,.7))],F,NB,.80,(0,1,0),((0,.08,20),(62,.05,14),(-62,.05,14)),lambda q,t:1-.42*np.exp(-((abs(t)-32)/13)**2)*(.12<q<.9)))
        for u,l,x in((.16,.075,.0),(.40,.100,.022),(.66,.085,.0)): o.append(thorn(r,P(.537+x,.37,.60+.4*u)+V(0,.120*ck*(1 if .3<u<.7 else .88),0),(x*4*s,1,-.1),l,.026,sp,F,(0,0,-.045)))
        for u,l in((.30,.060),(.56,.055)): o.append(thorn(r,P(.537+.15,.375,.60+.4*u),(s,.35,-.1),l,.022,sp,F,(0,0,-.03)))
        for bnm,pts in((F,((.600,.382,.92),(.672,.388,1.04),(.668,.380,1.19),(.548,.366,1.345))),(Q,((.462,.384,.92),(.394,.390,1.04),(.402,.380,1.17),(.498,.368,1.305)))):
            o.append(hose(r,[P(*q) for q in pts],[.076*ck,.074*ck,.050*ck,.003],[a,a2,hi,c,c if king else bn],bnm,9 if king else 8,2,sy=.86));sg=-1 if bnm==F else 1
            for u in(.36,.58,.80): i_=min(2,int(u*3));f_=u*3-i_;q_=np.array(P(*pts[i_]))*(1-f_)+np.array(P(*pts[i_+1]))*f_;l=.044*ck*(1.15-.5*u);o.append(thorn(r,q_+V(s*sg*.038*ck,0,0),(s*sg,0,.12),l,.021*ck,(c,bn),bnm))
        if king: o.append(bead(r,P(.527,.371,.605),P(.533,.372,.715),.146*ck,((0,.86),(.14,1.04),(.24,1.06),(.28,1.02),(.30,1.0),(.70,1.0),(.72,1.02),(.76,1.06),(.86,1.04),(1.,.86)),[(0,mix(c,.8)),(.2,mix(c,1.12)),(.28,c),(.30,TQ),(.5,mix(TQ,1.2)),(.70,TQ),(.72,c),(.8,mix(c,1.12)),(1.,mix(c,.8))],F,14,.85))
    for sd,s in L:       # ноги: бедро, голень с когтем, светлые кольца у суставов
        for i,z in enumerate((.24,.06,-.12,-.30)):
            up,lw=f'Up{i}{sd}',f'Lo{i}{sd}';u=r.pos[r.i(up)];q_=r.pos[r.i(lw)];f=V(s*.86,.0,z+(.34,.10,-.18,-.42)[i]);d=f-q_;l1,l2=mix(lg,1.7),mix(a2,.86)
            o.append(hose(r,[u,u*.62+q_*.38+V(0,.055,0),u*.24+q_*.76+V(0,.048,0),q_+V(0,.004,0)],[.044,.066,.060,.040],[lg,l1,l2,a2,c],up,7,2,sy=.84));o.append(ball(r,q_+V(0,.006,0),(.046,.044,.046),j,lw,1.7,.8,7,3))
            o.append(hose(r,[q_,q_+d*.30+V(s*.055,.050,0),q_+d*.66+V(s*.045,.030,0),f],[.038,.048,.031,.003],[a,a2,a2,c,bn],lw,6,2,sy=.80))
            for g in(.30,.52): o.append(thorn(r,q_+d*g+V(s*.075,.055,0),(s,.55,0),.050,.017,(a2,c),lw,n=3))
            o.append(thorn(r,u*.32+q_*.68+V(0,.095,0),(0,1,-.2),.055,.018,(a2,c),up,n=3))
    if king: o+=regalia(r,p)
    return o
def kingface(r,p):
    """морда Царя: золотая маска с рогатыми бровями, злые глаза, пасть с жаром яда"""
    a,a2,c,lo,lg,j,gl,bn=p;o=[];hi=0xFFE08A;dc=mix(c,.62)
    o.append(sculpt(r,[ell((0,.372,.572),(.175,.045,.060),c,'Head',k=.02),ell((0,.330,.552),(.125,.040,.070),0x14240C,'Head',k=.01)],.020,260,smooth=.006));gt=sculpt(r,[ell((0,.330,.590),(.070,.022,.030),gl,'Head',k=.001)],.016,60,smooth=.004);o.append(glow(gt,.95))
    o.append(sculpt(r,[ell((0,.283,.550),(.150,.036,.105),a,'Maw',k=.02),ell((0,.266,.630),(.080,.028,.042),c,'Maw',k=.01)],.022,220,smooth=.006))
    for x,y,z,l,w in((.030,.352,.628,-.060,.014),(.078,.354,.618,-.080,.017),(.118,.354,.596,-.060,.014)):
        for s in(-1,1): o.append(thorn(r,V(s*x,y,z),(0,-1,.1),-l,w,(0xE8D8A8,0xFFF8E4),'Head',n=5))
    for x,y,z,l,w in((.052,.300,.640,.060,.013),(.098,.300,.618,.066,.014)):
        for s in(-1,1): o.append(thorn(r,V(s*x,y,z),(0,1,.1),l,w,(0xE8D8A8,0xFFF8E4),'Maw',n=5))
    for s in(-1,1):
        o+=orb(r,(.108,.448,.540),s,.054,gl,out=20,up=8,glow=.9,lid=a,open_=26,frown=18)
        o.append(hose(r,[(s*.225,.560,.470),(s*.140,.503,.590),(s*.036,.440,.622)],[.012,.038,.018],[dc,c,hi],'Head',8,3,sy=.75))
        o.append(hose(r,[(s*.195,.535,.500),(s*.285,.610,.508),(s*.330,.720,.470),(s*.318,.800,.415)],[.036,.030,.017,.002],[dc,c,hi,bn],'Head',8,3))      # рога бровей
        o.append(hose(r,[(s*.158,.408,.575),(s*.085,.385,.622),(s*.0,.392,.640)],[.012,.021,.024],[c,hi],'Head',6,2))                    # скулы
        o.append(hose(r,[(s*.165,.385,.545),(s*.215,.352,.615),(s*.220,.318,.705),(s*.172,.296,.780),(s*.062,.286,.825)],[.038,.045,.038,.026,.003],[a,a2,c,hi,bn],'Head',8,2))
    o.append(glow(ball(r,(0,.478,.610),(.026,.036,.018),TQ,'Head',1.5,.8,8,4),.5));return o
def regalia(r,p):
    a,a2,c,lo,lg,j,gl,bn=p;o=[];hi=0xFFE08A;dc=mix(c,.60);at=(0,0,-.115)
    # корона: обруч и семь загнутых зубцов с бирюзой
    o.append(hose(r,[V(np.sin(t)*.203,.500,.375+.075*np.cos(t)) for t in np.linspace(-1.25,1.25,7)],[.022,.028,.029,.030,.029,.028,.022],[c,hi,c],'Head',8,2,sy=1.35))
    for i in range(7):
        t=(i-3)*.36;h=(.30,.20,.26,.42,.26,.20,.30)[i]*.82;q=V(np.sin(t)*.197,.500,.375+.072*np.cos(t));out=V(np.sin(t),0,.25*np.cos(t))
        o.append(hose(r,[q,q+V(0,h*.36,0)+out*.040,q+V(0,h*.70,0)+out*.050,q+V(0,h,0)+out*.012],[.034,.052,.033,.002],[dc,c,hi,0xFFF0B8],'Head',8,2,sy=.42,up=out))
        if i%2: o.append(glow(ball(r,q+V(0,h*.38,0)+out*.050+V(0,0,.022),(.019,.030,.014),TQ,'Head',1.6,.8,7,3),.45))
    # ступенчатый алтарь на спине: камень со светлыми рёбрами, золотой валик на каждой ступени, наверху ядовитый самоцвет
    ST=(0xD8B070,0xC79A58,0xE6C486);y=.500
    for i,(w,h) in enumerate(((.205,.080),(.153,.074),(.104,.068))):
        st=ST[i];o+=step(r,at,[(y-.03,w*1.03),(y+h*.30,w*1.0),(y+h*.66,w*.975)],[mix(st,.62),mix(st,.95),mix(st,1.08)],B,20)
        o+=step(r,at,[(y+h*.62,w*.98),(y+h*.68,w*1.06),(y+h*.80,w*1.085),(y+h*.92,w*1.06),(y+h,w*.96)],[mix(c,.5),mix(c,.92),mix(c,1.05),mix(c,1.18),mix(c,.95)],B,20);o+=step(r,at,[(y+h-.004,w*.97),(y+h,w*.60)],[mix(st,1.05),mix(st,.72)],B,20)
        for f_ in range(4):       # самоцветы-плашки по сторонам
            T=EU(0,90*f_,0);o.append(ball(r,V(*at)+T.apply(V(0,y+h*.32,w*.985)),(w*.24,h*.24,.014) if f_%2==0 else (.014,h*.24,w*.24),(TQ,CO,TQ)[i],B,1.5,.75,8,3))
        y+=h
    o+=step(r,at,[(y-.02,.050),(y+.012,.062),(y+.034,.070),(y+.046,.058),(y+.048,.020)],[mix(c,.6),c,hi,c,mix(c,.6)],B,12,3.)
    o.append(crystal(r,V(0,y+.02,-.115),V(0,1,0),.19,.052,gl,B,6,em=.9))
    for k in range(3): t=k*2.1+.5;o.append(crystal(r,V(0,y+.02,-.115)+V(np.sin(t),0,np.cos(t))*.034,V(np.sin(t)*.6,1,np.cos(t)*.6),.085,.022,gl,B,5,em=.8))
    for s in(-1,1):       # жаровни по углам алтаря
        for z in(-.27,.04): q=V(s*.180,.560,z);o.append(hose(r,[q,q+V(0,.045,0),q+V(0,.075,0),q+V(0,.082,0)],[.020,.034,.045,.030],[dc,c,hi,dc],B,9,1,up=(0,0,1),flat=True));o.append(glow(hose(r,[q+V(0,.065,0),q+V(0,.10,0),q+V(.004,.140,0),q+V(-.004,.185,0)],[.030,.030,.016,.001],[0xE8FFB0,gl,mix(gl,.9)],B,6,1,up=(0,0,1),lit=0.),1.))
    return o
# ---------- кактусник ----------
def ribs(r,pts,rads,n,cols,w,deep=.13,soft=None,up=(0,0,1),crease=34):
    """ребристая труба по точкам: n рёбер, soft(точка) убирает рёбра там, где лицо; w — веса рядов {кость: доля}"""
    pts=np.array(pts,float);K=n*2;t=np.arange(K+1)*2*np.pi/K;P=[];d=np.gradient(pts,axis=0);R_=[]
    for p,q,dv in zip(pts,rads,d):
        z=dv/np.linalg.norm(dv);u=V(*up);u=u-z*(u@z);u/=np.linalg.norm(u);x=np.cross(z,u);D=np.sin(t)[:,None]*x+np.cos(t)[:,None]*u;e=np.where(np.arange(K+1)%2==0,1,-1)*deep;f=np.array([soft(p+D[i]*q) if soft else 1. for i in range(K+1)]);P.append(p+D*(max(q,1e-3)*(1+e*f))[:,None]);R_.append(f)
    P=np.array(P);R_=np.array(R_);c0,c1=hexc(cols[0]),hexc(cols[1]);H=np.array([[ (c1 if k%2==0 else c0)*R_[i,k]+(c0*.35+c1*.65)*(1-R_[i,k]) for k in range(K+1)] for i in range(len(pts))])
    v=P.reshape(-1,3);C=H.reshape(-1,3);f=[]
    for i in range(len(pts)-1):
        for k in range(K): a=i*(K+1)+k;f+=[[a,a+1,a+K+2],[a,a+K+2,a+K+1]]
    f=np.array(f);W=np.zeros((len(v),len(r.names)))
    for i,q in enumerate(w):
        for b,x in q.items(): W[i*(K+1):(i+1)*(K+1),r.i(b)]=x
    m=M(v,f,np.clip(C[f].mean(1),0,1),W,np.zeros(len(f)),crease);m.cc=np.clip(C[f],0,1);a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);mid=np.repeat(pts,K+1,axis=0)
    if (a*(v[f].mean(1)-mid[f].mean(1))).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
    return m,P
def bloom(r,c,ax,k,cols,bone,n=7,seed=0):
    """цветок кактуса: два ряда лепестков и жёлтая середина"""
    o=[];c=V(*c);z=V(*ax);z=z/np.linalg.norm(z);x=np.cross(z,V(.3,.1,1.));x/=np.linalg.norm(x);y=np.cross(z,x)
    for lv,(e,l,w) in enumerate(((.62,1.,.40),(1.35,.80,.34))):
        for i in range(n): a=(i+.5*lv)*2*np.pi/n+seed;D=np.cos(a)*x+np.sin(a)*y;T=np.cross(z,D);p=[c+z*(.0+.10*lv)*k,c+(D*.55+z*(.30+.2*lv))*k*l,c+(D*.95+z*e*.62)*k*l,c+(D*1.12+z*e*.80)*k*l];q=[.10,w,w*.80,.02];P=[[p_-T*q_*k,p_+z*(-.05)*k,p_+T*q_*k] for p_,q_ in zip(p,q)];m=net(r,P,[(cols[0],cols[1]),(cols[1],cols[1]),(cols[1],cols[2])],bone,40,None,c+z*k*2.);b=M(m.v.copy(),m.f[:,::-1],m.fc,m.w,m.em,40,None,m.cc[:,::-1]*.85);o+=[m,b]
    o.append(lump(r,c+z*.24*k,(.17*k,.17*k,.17*k),0xFFD34A,bone,5,sub=0,j=.06));return o
def cactusman():
    G0=0x2C6B47;G1=0x7DBB52;SP=0xFFF1CC;PK=(0xC22E72,0xF0619C,0xFFC4DA);RT=0x7A5638
    def body(r):
        o=[];rng=np.random.default_rng(4)
        def soft(p): return 1-np.clip(1.35-np.hypot((p[0])/.235,(p[1]-1.03)/.265)*1.0,0,1)*np.clip((p[2]-.02)/.10,0,1) if p[2]>0 else 1.
        PR_=((.270,.10),(.300,.190),(.36,.250),(.47,.286),(.60,.298),(.73,.296),(.83,.290),(.90,.286),(.97,.283),(1.05,.279),(1.13,.270),(1.21,.248),(1.28,.208),(1.34,.150),(1.375,.080),(1.385,.004))
        w=[{'Body':1-q,'Head':q} for q in(np.clip((y-.68)/.17,0,1) for y,_ in PR_)];b,P=ribs(r,[(0,y,0) for y,_ in PR_],[q for _,q in PR_],13,(G0,G1),w,.105,soft)
        # иголки пучками по рёбрам
        for k in range(0,26,2):
            for i in range(2,14):
                if (i+k//2)%2: continue
                p=P[i,k];y=PR_[i][0];dv=V(p[0],0,p[2]);dv/=np.linalg.norm(dv);dv[1]=.25+max(0,(y-1.1)*3)
                if p[2]>.08 and abs(p[0])<.215 and .80<y<1.27: continue
                bn='Body' if y<.76 else 'Head'
                for g in(-.35,.35): T=np.cross(V(0,1,0),dv);o.append(bent(r,[p,p+(dv+T*g+V(0,g*.5,0))*.095*rng.uniform(.8,1.2)],[.012,.001],SP,bn,3))
        for sd,s in(('.L',1),('.R',-1)):       # руки
            pts=[(s*.20,.850,0),(s*.32,.822,.0),(s*.43,.800,.01),(s*.52,.805,.018),(s*.585,.850,.025),(s*.612,.930,.03),(s*.615,1.03,.035),(s*.610,1.13,.04),(s*.605,1.195,.04),(s*.603,1.225,.04),(s*.602,1.232,.04)];rd=(.085,.100,.104,.108,.110,.110,.112,.104,.078,.040,.003);A='Arm'+sd;F='Fore'+sd;m,P=ribs(r,pts,rd,8,(G0,G1),[{A:1.}]*3+[{A:.6,F:.4},{A:.2,F:.8}]+[{F:1.}]*6,.13,up=(0,.2,1));o.append(m)
            for k in range(0,16,2):
                for i in(2,5,7) if k%4 else (6,8): p=P[i,k];d=p-V(*pts[i]);d/=np.linalg.norm(d);o.append(bent(r,[p-d*.01,p+d*.080+V(0,.02,0)],[.011,.001],SP,A if i<4 else F,3));o.append(bent(r,[p-d*.01,p+d*.055+V(0,-.03,0)],[.009,.001],SP,A if i<4 else F,3))
            # ноги и корни вместо ступней
            g,_=ribs(r,[(s*.115,.37,0),(s*.135,.26,.0),(s*.150,.15,.01),(s*.155,.085,.015),(s*.156,.07,.015)],(.105,.108,.098,.100,.02),7,(G0,mix(G1,.86)),[{'Leg'+sd:1.}]*5,.10,up=(0,0,1));o.append(g);o.append(lump(r,(s*.155,.070,.025),(.105,.055,.115),RT,'Leg'+sd,31,sub=1,j=.08))
            for a,l in((0,.17),(38,.15),(-38,.15),(105,.12),(-105,.12),(180,.12)): D=V(np.sin(np.radians(a)),0,np.cos(np.radians(a)));q=V(s*.155,.055,.025);o.append(bent(r,[q+D*.05+V(0,.02,0),q+D*(.05+l*.55)+V(0,.005,0),q+D*(.05+l)+V(D[2]*.03,-.050,0)],[.042,.030,.003],[RT,0x5E4028],'Leg'+sd,5,crease=26))
        # плоские листья опунции с плодами: на плече и на макушке
        def pad(c,ax,rx,ry,yaw_,bn,fr=3,sd_=0):
            T=EU(*ax)*EU(0,yaw_,0);c=V(*c);m=sculpt(r,[ell(c+T.apply(V(0,ry*.85,0)),(rx,ry,.040),0x8CC25C,bn,T,k=.01)],.030,150,crease=44);yy=(m.v[m.f].mean(1)-c)@T.apply(V(0,1,0));m.fc=np.clip(m.fc*(.70+.42*np.clip(yy/(ry*1.8),0,1))[:,None],0,1);o.append(m)
            for i in range(fr): a=np.radians((i-(fr-1)/2)*38);q=c+T.apply(V(np.sin(a)*rx*.95,ry*.85+np.cos(a)*ry*.98,0));u=T.apply(V(np.sin(a),np.cos(a),0));o.append(bent(r,[q-u*.01,q+u*.035,q+u*.062],[.018,.027,.016],[0xB02A4A,0xE0405A],bn,6,crease=40))
            for i in range(7): x,y=rng.uniform(-.6,.6)*rx,rng.uniform(.35,1.4)*ry;f=1 if i%2 else -1;q=c+T.apply(V(x,y,.034*f));o.append(bent(r,[q,q+T.apply(V(x*.3,.01,f*.050))],[.008,.001],SP,bn,3))
        pad((.225,1.16,-.07),(-8,0,-40),.095,.125,24,'Head',3);pad((.300,1.31,-.08),(-6,0,-12),.070,.092,-20,'Head',2);pad((-.235,1.12,-.08),(-12,0,46),.085,.110,-30,'Head',2);pad((-.09,1.33,-.10),(-26,0,18),.075,.105,10,'Head',3)
        # пояс из верёвки с бусинами
        for y,q in((.445,.300),(.475,.307),(.505,.311)): o.append(rod(r,[V(np.sin(t)*q,y+.006*np.sin(t*9),np.cos(t)*q) for t in np.linspace(0,2*np.pi,19)],[.021]*19,0xC79A58 if y!=.475 else 0xA87840,B,4,crease=40))
        o.append(bent(r,[(0,.475,.300),(0,.475,.335)],[.052,.040],0xF1E4CB,B,7,crease=20));o.append(glow(lump(r,(0,.475,.338),(.024,.024,.014),TQ,B,3,sub=1,j=.03),.3))
        for x,n_ in((-.10,3),(-.055,4),(.055,4),(.10,3)):
            for i in range(n_): o.append(lump(r,(x*1.05,.425-.040*i,.293+.006*i-abs(x)*.25),(.017,.021,.017),(TQ,0xC8553A,0xF1E4CB,TQ)[i],B,40+i,sub=0,j=.03))
        # лицо
        lt=G1
        o+=[gape(r,b,(.905,.140),.0,soft_=.07,teeth=((.96,.032,.016),(.78,.040,.018),(.58,.034,.016),(.40,.026,.014)),low=((.88,.030,.015),(.66,.038,.016),(.46,.026,.014)),lip=0x1A3316,skin=0x7A2438,tongue=0xD0506A,line=.012,arch=.38,ends=60,seal=14),gaze(r,b,(.106,1.078,.22),.068,0xFFD23A,out=20,up=3,sink=.34,glow=.5,lid=G0,frown=26,open_=26,pupil=(12,24))]
        o.append(lump(r,(0,.995,.292),(.030,.036,.036),mix(lt,1.1),'Head',8,sub=1,j=.04))
        for s in(-1,1):
            o.append(bent(r,[(s*.022,1.128,.300),(s*.100,1.172,.290),(s*.205,1.232,.205)],[.022,.040,.016],[0x1F5236,0x357A46],'Head',6,sy=.8,crease=30))
            for k in range(4): u=k/3;q=V(s*(.035+.145*u),1.150+.075*u,.300-.075*u);o.append(bent(r,[q,q+V(s*(.02+.035*u),.085,.030)],[.012,.001],SP,'Head',3))
        for c,ax,k in(((.05,1.375,.02),(.1,1,.15),.125),((-.115,1.325,.075),(-.5,1,.45),.090),((.150,1.300,.060),(.7,1,.4),.075)): o+=bloom(r,c,ax,k,PK,'Head',7,k*30)
        for sd,s in(('.L',1),('.R',-1)): o+=bloom(r,(s*.603,1.215,.04),(s*.1,1,.1),.070 if s>0 else .055,PK if s>0 else (0xD87A1E,0xFFB43A,0xFFE9A0),'Fore'+sd,5)
        return o
    return desert.cactusman(body,1.55)
def scorpion():
    """отлит в stinger.py теми же формулами, что Царь; живые глаза с веками"""
    import stinger
    class Lidless:      # у него нет кости век: веки сидят на голове неподвижно
        def __init__(s,r): s.r=r;s.names=r.names;s.pos=r.pos
        def i(s,n): return s.r.i('Head' if n=='Lids' else n)
    def body(r):
        o=[]
        for s in(-1,1): o+=orb(Lidless(r),(.108,.448,.540),s,.055,0x9CFF4A,out=20,up=8,glow=.9,lid=0x8E2418,open_=28,frown=16)
        return o+stinger.scorpion(r,desert.TP)
    return desert.scorp('scorpion',body,1.0,False,1.15)
def king():
    """Царь отлит по формулам (tyrants.py), из мягких частей остались живые глаза с веками"""
    import tyrants as T
    def body(r):
        o=[]
        for s in(-1,1): o+=orb(r,(.108,.448,.540),s,.056,0x9CFF4A,out=20,up=8,glow=.9,lid=0x4B369A,open_=28,frown=18)
        return o+T.king(r,desert.TP)
    return desert.scorp('king',body,2.35,True,3.4)
JOBS=dict(scorpion=scorpion,king=king,cactusman=cactusman)
def one(n): return JOBS[n]()
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or JOBS)]:
            try: print(q.result()[:3])
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1500:])
