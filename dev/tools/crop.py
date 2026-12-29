# лист из вырезок: crop.py out cols x y w h names... (доли кадра)
import sys
from PIL import Image
out,cols,*r=sys.argv[1:7];names=sys.argv[7:];cols=int(cols);x,y,w,h=map(float,r)
ims=[Image.open(f'/tmp/shots/{n}.jpg').convert('RGB') for n in names];W,H=ims[0].size;ims=[m.crop((int(x*W),int(y*H),int((x+w)*W),int((y+h)*H))) for m in ims];cw,ch=ims[0].size
k=min(1,1500/(cw*cols));cw2,ch2=int(cw*k),int(ch*k);s=Image.new('RGB',(cols*cw2,-(-len(ims)//cols)*ch2))
for i,m in enumerate(ims): s.paste(m.resize((cw2,ch2),Image.LANCZOS),(i%cols*cw2,i//cols*ch2))
s.save(f'/tmp/shots/{out}.jpg',quality=88);print(s.size)
