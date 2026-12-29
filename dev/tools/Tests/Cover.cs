using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Видно ли ведущего среди своих: камера смотрит с юга сверху, и тот, кто стоит чуть южнее, закрывает его собой.</summary>
static class Cover {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly V2 still=new V2(0,0);
  static readonly string[][] Teams={new[]{"lisa","veresk","grom"},new[]{"grom","veresk","yara","sever"},new[]{"klyk","grom","lisa","sever"},new[]{"yara","sever","vikhr","bulat"},new[]{"zola","vikhr","bulat","klyk"},new[]{"mara","voron","bulat","zola"}};
  static readonly System.Reflection.BindingFlags Own=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static void Put(World w,V2 at){ foreach(var u in w.Party)u.Pos=at; var tr=(List<V2>)typeof(World).GetField("trail",Own).GetValue(w); tr.Clear(); tr.Add(at); }
  static World Squad(int seed,string[] team){ var w=new World(seed); w.SetDay(20); w.OpenGates=9; w.Slots=5; foreach(var h in team){ w.Copies[h]=3; if(!w.Team.Contains(h))w.ToggleHero(h); } w.Bonus[(int)Stat.Hp]=1e9f; w.Hp=w.MaxHp; return w; }
  /// <summary>Какую долю фигуры a закрывает стоящий ближе к камере b. Фигура 0,84 м в ширину и 1,65 в высоту, наклон камеры 53 градуса.</summary>
  public static float Hides(V2 a,V2 b){ float up=a.y-b.y; if(up<=0)return 0; return Math.Max(0,.84f-Math.Abs(a.x-b.x))/.84f*Math.Max(0,.99f-.8f*up)/.99f; }

  public static int All(){
    for(int land=0;land<6;land++){ Walk(land); Fight(land); }
    return fails; }

  /// <summary>Отряд гуляет куда попало и встаёт. Через три секунды смотрим, кто где стоит.</summary>
  static void Walk(int land){ var w=Squad(300+land,Teams[land]); var rnd=new Random(land); foreach(var e in w.Enemies){ e.Alive=false; e.RespawnLeft=1e6f; }
    float lo=new[]{-12f,38,82,126,171,215}[land],hi=new[]{34f,78,121,166,210,256}[land]; int stops=0,stack=0,bad=0; double cover=0,mates=0;
    for(int s=0;s<90;s++){ V2 at; do at=new V2((float)rnd.NextDouble()*44-22,lo+(float)rnd.NextDouble()*(hi-lo)); while(V2.Dist(w.Map.Resolve(at,.6f,9,0),at)>.01f); Put(w,at);
      for(int leg=0;leg<3;leg++){ double a=rnd.NextDouble()*6.283; var dir=new V2((float)Math.Cos(a),(float)Math.Sin(a)); for(int i=0;i<45;i++){ w.Events.Clear(); w.Tick(1/30f,dir); } for(int i=0;i<90;i++){ w.Events.Clear(); w.Tick(1/30f,still); }
        stops++; float c=0; var p=w.Party; for(int i=1;i<p.Count;i++){ c+=Hides(p[0].Pos,p[i].Pos); for(int j=0;j<i;j++){ if(V2.Dist(p[i].Pos,p[j].Pos)<.5f)stack++; if(j>0)mates+=Math.Max(Hides(p[i].Pos,p[j].Pos),Hides(p[j].Pos,p[i].Pos)); } } cover+=Math.Min(1,c); if(c>.3f)bad++; } }
    Check(cover/stops<.05&&stack<stops*.06,$"земля {land}, стоят: ведущего закрывают на {cover/stops*100:0}%, больше трети в {bad*100/stops}% остановок, друг в друге {stack*100/stops} на сто остановок, свои друг друга {mates/stops*100:0}%"); }

  /// <summary>Отряд стоит посреди стаи, враги не кончаются.</summary>
  static void Fight(int land){ double mates=0,foes=0,frames=0,bad=0; var w0=Squad(1,Teams[land]);
    var packs=w0.Enemies.Where(e=>!e.Tower&&!e.Bare&&!e.Def.Boss&&e.Def.Damage>0&&Map.ZoneOf(e.Home)==land&&e.Def.Vip==0).OrderByDescending(e=>w0.Enemies.Count(o=>o.Def.Damage>0&&!o.Tower&&!o.Bare&&V2.Dist(o.Home,e.Home)<5)).Where((e,i)=>i%4==0).Take(8).Select(e=>e.Index).ToList();
    int f=0; foreach(int k in packs)foreach(var from in new[]{new V2(0,-5),new V2(4,3)}){ var w=Squad(400+f++,Teams[land]); var foe=w.Enemies[k]; Put(w,w.Map.Resolve(foe.Home+from,.5f,9,0)); foreach(var e in w.Enemies)if(e.Alive&&e.Def.Damage>0)e.Hp=e.MaxHp=1e9f; V2 to=(foe.Home-w.Pos).Norm;
      for(int i=0;i<330;i++){ w.Events.Clear(); w.Hp=w.MaxHp; w.Tick(1/30f,i<20?to:still); if(i<75)continue; var near=w.Enemies.Where(e=>e.Alive&&e.Angry&&!e.Def.Rooted&&!e.Under&&V2.Dist(e.Pos,w.Pos)<4).ToList(); if(near.Count==0)continue; frames++;
        float c=0; for(int j=1;j<w.Party.Count;j++)c+=Hides(w.Pos,w.Party[j].Pos); mates+=Math.Min(1,c); if(c>.3f)bad++; float q=0; foreach(var e in near)q+=Hides(w.Pos,e.Pos); foes+=Math.Min(1,q); } }
    Check(mates/Math.Max(1,frames)<.05,$"земля {land}, бой: свои закрывают ведущего на {mates/frames*100:0}%, больше трети {bad/frames*100:0}% времени, враги на {foes/frames*100:0}%"); }
}
