using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Дёргаются ли бойцы и враги: резкие повороты и частые остановки. Печатает бот в конце круга.</summary>
static class Jitter {
  class Track { public V2 Dir,Pos; public bool Moving; public float Ago=9,Turned=9,Swap=9; }
  static readonly Dictionary<object,Track> all=new Dictionary<object,Track>(); static readonly float[] time=new float[4]; static float petTime,under,bite,walk; static readonly int[] turns=new int[4],stops=new int[4]; static readonly Dictionary<string,int> who=new Dictionary<string,int>();
  static void One(int kind,object o,V2 dir,V2 pos,bool moving,float dt,string name){ Track t; if(!all.TryGetValue(o,out t)){ all[o]=new Track{ Dir=dir,Pos=pos,Moving=moving }; return; } time[kind]+=dt; t.Turned+=dt; t.Swap+=dt;
    if(V2.Dist(pos,t.Pos)<3){ if(dir.x*t.Dir.x+dir.y*t.Dir.y<0){ if(t.Turned<.6f){ turns[kind]++; string k=kind+name; who[k]=(who.ContainsKey(k)?who[k]:0)+1; } t.Turned=0; } if(moving!=t.Moving){ if(t.Swap<.25f){ stops[kind]++; string k=kind+name+"~"; who[k]=(who.ContainsKey(k)?who[k]:0)+1; } t.Swap=0; } }
    t.Dir=dir; t.Pos=pos; t.Moving=moving; }
  public static void See(World w,float dt){ if(w.Dead) return; for(int i=0;i<w.Party.Count;i++){ var u=w.Party[i]; One(i==0?0:1,u,u.Dir,u.Pos,u.Moving,dt,u.Hero.Id); } if(w.Buddy!=null&&!w.Buddy.Def.Flies){ petTime+=dt; if(w.Party.Exists(u=>V2.Dist(u.Pos,w.Buddy.Pos)<.55f)){ under+=dt; if(w.Buddy.Foe!=null) bite+=dt; else if(w.Party[0].Moving) walk+=dt; } }
    if(w.Buddy!=null) One(2,w.Buddy,w.Buddy.Dir,w.Buddy.Pos,w.Buddy.Moving,dt,w.Buddy.Def.Id); foreach(var e in w.Enemies) if(e.Alive&&e.Angry&&!e.Def.Static&&V2.Dist(e.Pos,w.Pos)<9) One(3,e,e.Dir,e.Pos,e.Moving,dt,e.Def.Id); else all.Remove(e); }
  public static string Say(){ var n=new[]{"ведущий","бойцы","питомец","враги"}; return "дёрганье в минуту: "+string.Join(", ",Enumerable.Range(0,4).Select(k=>$"{n[k]} вертится {turns[k]/Math.Max(1,time[k])*60:0.0} семенит {stops[k]/Math.Max(1,time[k])*60:0.0}"))+$", питомец под ногами {under/Math.Max(1,petTime)*100:0.0}% времени (в бою {bite/Math.Max(1,petTime)*100:0.0}, на ходу {walk/Math.Max(1,petTime)*100:0.0}) | "+string.Join(" ",who.OrderByDescending(x=>x.Value).Take(14).Select(x=>x.Key+"×"+x.Value)); }
}
