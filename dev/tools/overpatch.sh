# сборка с автоматом, где каждый нарисованный знак записывается: bash overpatch.sh ОТКУДА КУДА
rm -rf "$2"; cp -r "$1" "$2"; python3 - "$2/host.js" <<'E'
import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
a="for(const q of l){if(d[k+16])"
assert s.count(a)==1
s=s.replace(a,"if(self.drawn&&d[k+12]>.35&&l.length){const m=ctx.getTransform(),W=Math.max(...l.map(q=>ctx.measureText(q).width)),X=a===0?0:a===2?w-W:(w-W)/2;const q0=m.transformPoint({x:X,y:y-s*.75}),q1=m.transformPoint({x:X+W,y:y-s*.75+l.length*lh-s*.3});self.drawn.push(['t',texts[d[k+13]],q0.x,q0.y,q1.x,q1.y,d[k+12],i])}"+a)
a="if(t===0){ctx.fillStyle=col"
assert s.count(a)==1
s=s.replace(a,"if(self.drawn&&t<5&&d[k+12]>.45){const m=ctx.getTransform(),q0=m.transformPoint({x:0,y:0}),q1=m.transformPoint({x:w,y:h});self.drawn.push(['pbi oa'[t],t===2?String(d[k+13]):'',Math.min(q0.x,q1.x),Math.min(q0.y,q1.y),Math.max(q0.x,q1.x),Math.max(q0.y,q1.y),d[k+12],i])}"+a)
s=s.replace("ctx.clearRect(","if(self.drawn)self.drawn=[];ctx.clearRect(",1)
open(p,'w',encoding='utf8').write(s)
E
