import sys
from PIL import Image
out,cols,w,*names=sys.argv[1:];cols=int(cols);w=int(w)
ims=[Image.open(f'/tmp/shots/{n}.jpg').convert('RGB') for n in names];h=round(w*ims[0].height/ims[0].width)
s=Image.new('RGB',(cols*w,-(-len(ims)//cols)*h))
for i,m in enumerate(ims): s.paste(m.resize((w,h),Image.LANCZOS),(i%cols*w,i//cols*h))
s.save(f'/tmp/shots/{out}.jpg',quality=88)
