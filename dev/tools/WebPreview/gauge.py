"""Делает копию GameRoot.cs с отметками после каждого шага кадра: так видно, кто сколько памяти и времени тратит."""
import re,sys
src,out=sys.argv[1:3];L=open(src,encoding='utf-8').read().split('\n');names=[];new=[];inside=False;depth=0
def mark(n): names.append(n);return f' Preview.Gauge.Mark({len(names)-1});'
for k,s in enumerate(L):
    after=next((x.strip() for x in L[k+1:] if x.strip() and not x.strip().startswith('//')),'')
    if s.strip()=='void Update()': inside=True;new.append(s);continue
    if inside:
        depth+=s.count('{')-s.count('}')
        t=s.strip()
        if after.startswith('else'): new.append(s);continue
        if depth==1 and s.startswith('            ') and s.rstrip().endswith((';','}')) and not t.startswith(('//','return')) or depth==1 and re.search(r';\s*//',s) and not t.startswith('//'):
            n=re.sub(r'\s*//.*','',t);n=re.split(r'[(;=]',n.replace('if (','').replace('for (',''))[0].strip()[:34];code=re.sub(r'\s*//.*$','',s.rstrip());new.append(code+mark(n));continue
        if t=='{' and depth==1: new.append(s+' Preview.Gauge.Start();');continue
        if t=='}' and depth==0: inside=False;new.append('        Preview.Gauge.End(); }');continue
    new.append(s)
open(out,'w',encoding='utf-8').write('\n'.join(new))
open(sys.argv[3],'w',encoding='utf-8').write('''using System;using System.Diagnostics;using System.Linq;using System.Runtime.InteropServices.JavaScript;
namespace Preview{public static partial class Gauge{
static readonly string[] Names={%s};static readonly long[] mem=new long[%d],tic=new long[%d];static long m,t,frames,peak,frame,began,worstT;static int worst;static bool on;static readonly System.Collections.Generic.List<(double ms,long mem,string who,long n)> top=new();
public static void Start(){if(!on)return;m=frame=GC.GetAllocatedBytesForCurrentThread();t=began=Stopwatch.GetTimestamp();worstT=0;}
public static void Mark(int i){if(!on)return;long a=GC.GetAllocatedBytesForCurrentThread(),b=Stopwatch.GetTimestamp();mem[i]+=a-m;tic[i]+=b-t;if(b-t>worstT){worstT=b-t;worst=i;}m=GC.GetAllocatedBytesForCurrentThread();t=Stopwatch.GetTimestamp();}
public static void End(){if(!on)return;frames++;peak=Math.Max(peak,GC.GetAllocatedBytesForCurrentThread()-frame);double q=(Stopwatch.GetTimestamp()-began)*1000.0/Stopwatch.Frequency;if(top.Count<12||q>top[^1].ms){top.Add((q,GC.GetAllocatedBytesForCurrentThread()-frame,Names[worst],frames));top.Sort((a,b)=>b.ms.CompareTo(a.ms));if(top.Count>12)top.RemoveAt(12);}}
public static void Reset(bool go){on=go;Array.Clear(mem);Array.Clear(tic);frames=peak=0;top.Clear();}
public static string Peaks()=>string.Join("\\n",top.Select(x=>$"  кадр {x.n,5}: {x.ms,7:0.0} мс, {x.mem/1024,6} КБ, {x.who}"));
public static string Read(){double ms=1000.0/Stopwatch.Frequency/Math.Max(1,frames);return $"кадров {frames}, память {mem.Sum()/Math.Max(1,frames)} Б на кадр, больше всего {peak}, время {tic.Sum()*ms:0.00} мс\\n"+string.Join("\\n",Enumerable.Range(0,mem.Length).OrderByDescending(i=>mem[i]).ThenByDescending(i=>tic[i]).Where(i=>mem[i]>0||tic[i]*ms>0.05).Take(26).Select(i=>$"  {Names[i],-36}{mem[i]/Math.Max(1,frames),8} Б {tic[i]*ms,8:0.000} мс"));}
}}
namespace UnityEngine{public static partial class Engine{[JSExport] public static void GaugeReset(bool go)=>Preview.Gauge.Reset(go);[JSExport] public static string GaugeRead()=>Preview.Gauge.Read();[JSExport] public static string GaugePeaks()=>Preview.Gauge.Peaks();}}'''%(','.join('"'+n.replace('"','')+'"' for n in names),len(names),len(names)))
