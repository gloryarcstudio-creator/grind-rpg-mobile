"""Проверка развёртки: OUT=models py/bin/python flat.py [ИМЕНА]. Ищет куски модели, сжатые на листе в точку: они выходят одним чужим цветом."""
import sys,os,glob,numpy as np,lean
RAW=os.environ.get('OUT','models')
def flat(f,uvf):
    b=open(f,'rb').read();h,k,P,sc,N,C,S,T,e=lean.parse(b);uv=np.fromfile(uvf,'<u2').reshape(-1,2)/65535.
    if len(uv)!=len(P): return None
    x=(P*sc)[T];A=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)/2;u=uv[T];B=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1]))/2;r=np.median(B[A>0]/A[A>0]);bad=(B<.004*r*A)&(A>2e-6);return bad.sum(),A[bad].sum()*1e4,A.sum()*1e4,x[bad].mean((0,1)).round(2) if bad.any() else ''
if __name__=='__main__':
    names=sys.argv[1:] or sorted(os.path.basename(u)[:-3] for u in glob.glob(RAW+'/skin/*.uv') if '.thin' not in u);n=0
    for q in names:
        f=next((p for p in(f'{RAW}/{q}.bytes',f'{RAW}/env/{q}.bytes') if os.path.exists(p)),None);r=flat(f,f'{RAW}/skin/{q}.uv') if f else None
        if f is None: continue
        if r is None: print(q,'развёртка от другой модели');n+=1
        elif r[1]>.5: print(q,'сжато в точку',r[0],'треугольников,',round(r[1],1),'см2 из',round(r[2]),'около',r[3]);n+=1
    print('проверено',len(names),'с огрехами',n)
