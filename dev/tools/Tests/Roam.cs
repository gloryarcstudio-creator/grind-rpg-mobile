using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Наездники в открытых песках: скачут ли по кругу, не застревая, как налетают и куда возвращаются.</summary>
static class Roam {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  const float Dt=1/30f; static readonly V2 Still=new V2(0,0);
  static World Fresh(int seed,float hp=1e7f){ var w=new World(seed); w.SetDay(20); w.OpenGates=9; w.Bonus[(int)Stat.Hp]=hp; w.Hp=w.MaxHp; return w; }
  /// Отряд один на один с наездником: остальных врагов нет
  static void Alone(World w,Enemy but){ foreach(var e in w.Enemies) if(e!=but&&!e.Def.Static){ e.Alive=false; e.RespawnLeft=1e9f; e.Revived=99; } }
  static float Off(V2[] round,V2 p){ float d=99; for(int i=0;i<round.Length;i++) d=Math.Min(d,V2.Dist(Map.OnSegment(round[i],round[(i+1)%round.Length],p),p)); return d; }

  public static int All(){
    var w=Fresh(1); var m=w.Map; var all=w.Enemies.Where(e=>e.Round!=null).ToList(); var def=Content.Enemy("courser");
    Check(all.Count==4&&all.All(e=>e.Def==def&&e.Den<0)&&def.PerDay>=1&&def.PerDay<=6,"four riders, 1 to 6 lives a day");
    int first=all[0].Index; Check(first==m.Spawns.Count-4&&m.Spawns[first-1].Def.Id=="cage_voron","they stand at the very end of the list: saves keep their numbers, from "+first);
    foreach(var e in all){
      float len=0; int bad=0; string where=""; for(int i=0;i<e.Round.Length;i++){ V2 a=e.Round[i],b=e.Round[(i+1)%e.Round.Length]; len+=V2.Dist(a,b); for(int s=0;s<4;s++){ V2 p=a+(b-a)*(s*.25f); if(V2.Dist(m.Resolve(p,.7f,9,10),p)>.12f){ bad++; where+=$" {p.x:0.0},{p.y:0.0}"; } } }
      Check(len>25&&len<60&&bad==0,$"round of {e.Index}: {len:0} m, blocked points {bad}{where}");
      Check(e.Round.All(p=>Map.ZoneOf(p)==3&&m.Hearths.All(h=>V2.Dist(h.Pos,p)>7.5f)&&m.Dens.All(d=>V2.Dist(d.Def.At,p)>d.Def.R+.9f)&&w.Enemies.Where(b=>b.Def.Boss&&!b.Tower).All(b=>V2.Dist(b.Home,p)>b.Def.Aggro)),"it stays in the sands, away from fires, camps and the boss"); }
    for(int n=0;n<all.Count;n++){
      w=Fresh(10+n); var e=w.Enemies[all[n].Index]; Alone(w,e); V2 mid=Still; foreach(var p in e.Round) mid=mid+p*(1f/e.Round.Length); V2 was=e.Pos; float run=0,far=0,halt=0,most=0,still=0,turn=0;
      for(float t=0;t<90;t+=Dt){ Stand(w,mid+new V2(0,-19)); V2 d0=e.Dir; w.Tick(Dt,Still); float step=V2.Dist(e.Pos,was); run+=step; far=Math.Max(far,Off(e.Round,e.Pos)); if(step<.001f){ halt+=Dt; still+=Dt; most=Math.Max(most,still); } else { still=0; turn=Math.Max(turn,V2.Dist(d0,e.Dir)); } was=e.Pos; }
      Check(run>200&&far<1.6f,$"rider {e.Index} covers {run:0} m in 90 s and leaves his round by {far:0.0} m at most"); Check(halt>3&&halt<24&&most<6,$"stops for a breath: {halt:0.0} s in all, {most:0.0} s at once"); Check(turn<.9f,$"does not jerk: sharpest turn in one step {turn:0.00}"); }

    // среди остальных зверей: не скачет сквозь них
    w=Fresh(31); float ran=0,through=0; string whom=""; for(float t=0;t<120;t+=Dt){ Stand(w,new V2(0,125)); w.Hp=w.MaxHp; w.Tick(Dt,Still); foreach(var one in all){ var e=w.Enemies[one.Index]; if(!e.Moving||e.Angry) continue; ran+=Dt; foreach(var o in w.Enemies) if(o!=e&&o.Alive&&V2.Dist(o.Pos,e.Pos)<(o.Def.Radius+e.Def.Radius)*.65f){ through+=Dt; if(!whom.Contains(o.Def.Id)) whom+=" "+o.Def.Id; } } }
    Check(ran>200&&through<ran*.02f,$"rides past the others, not through them: {through:0.0} s of {ran:0}{whom}");

    // налёт
    w=Fresh(21); var r=w.Enemies[first]; Alone(w,r); w.Bonus[(int)Stat.Melee]=0; r.Hp=r.MaxHp=1e9f; V2 at=r.Round[4]; r.Pos=r.Round[0]; var sides=new List<V2>(); int blows=0,wheels=0; float seen=-1,near=99,rode=0; bool calm=true;
    for(float t=0;t<40;t+=Dt){ Stand(w,at); w.Events.Clear(); w.Tick(Dt,Still); if(r.Angry&&seen<0) seen=t; if(seen>=0&&!r.Angry) calm=false; if(r.Wheel>0) rode=Math.Max(rode,V2.Dist(r.Pos,at)); near=Math.Min(near,V2.Dist(r.Pos,at)); foreach(var ev in w.Events){ if(ev.Type==Ev.PlayerHit&&ev.Enemy==r){ blows++; sides.Add((r.Pos-at).Norm); } if(ev.Type==Ev.Wheel) wheels++; } }
    Check(seen>=0&&seen<25&&calm,$"sees the squad on his way after {seen:0.0} s and does not let go"); Check(wheels>=3&&Math.Abs(blows-wheels*2)<=2,$"{blows} blows, breaks away {wheels} times: after every second one"); Check(rode>2.4f&&rode<6,$"rides round the squad {rode:0.0} m away"); float spread=0; foreach(var a in sides) foreach(var b in sides) spread=Math.Max(spread,V2.Dist(a,b)); Check(spread>1.2f,$"comes in from different sides: {spread:0.0}");

    // отстал: возвращается на свой круг, а не в точку, где родился
    w=Fresh(22); r=w.Enemies[first+1]; Alone(w,r); at=r.Round[8]; r.Pos=r.Round[8]+new V2(0,3); for(float t=0;t<3;t+=Dt){ Stand(w,at); w.Tick(Dt,Still); r.Hp=r.MaxHp; } bool hot=r.Angry; V2 left=r.Pos; float back=0; for(;back<20&&(r.Angry||Off(r.Round,r.Pos)>1);back+=Dt){ Stand(w,left+new V2(0,-17)); w.Tick(Dt,Still); }
    Check(hot&&!r.Angry&&back<12,$"gives up and is on his round again in {back:0.0} s"); Check(V2.Dist(r.Pos,left)<14,"near the place where he left it");

    // пал: дом переезжает на ближайшую точку круга, счёт жизней не меняется
    w=Fresh(23); r=w.Enemies[first+2]; Alone(w,r); w.Bonus[(int)Stat.Melee]=1e8f; float speed=w.Bonus[(int)Stat.Speed]; int lives=0; for(int life=0;life<9;life++){ if(!r.Alive) break; lives++; V2 p=r.Round[(life*5+3)%16]; r.Pos=p; for(float t=0;t<8&&r.Alive;t+=Dt){ Stand(w,r.Pos+new V2(0,-1.2f)); w.Tick(Dt,Still); } if(life==0) Check(!r.Alive&&V2.Dist(r.Home,p)<4&&Array.IndexOf(r.Round,r.Home)>=0,$"falls and will come back near this place: {V2.Dist(r.Home,p):0.0} m"); r.RespawnLeft=Math.Min(r.RespawnLeft,.1f); for(float t=0;t<1&&!r.Alive;t+=Dt){ Stand(w,r.Home+new V2(0,-14)); w.Tick(Dt,Still); } }
    Check(lives==1+def.PerDay&&!r.Alive,$"{lives} lives in a day, no more"); Check(Math.Abs(w.Bonus[(int)Stat.Speed]-speed-def.Amount*lives)<.001f,$"each one gives speed: {w.Bonus[(int)Stat.Speed]-speed:0.000}");

    // сохранение: раненый день помнится, старое сохранение без наездников читается
    string save=w.Save(1000); var again=Fresh(24); again.Load(save,1000); Check(!again.Enemies[r.Index].Alive&&again.Enemies[r.Index].RevivesLeft==0,"the save remembers that he is out for today");
    // у костра не нападает, а погоня к костру не даёт лечиться
    w=Fresh(25); r=w.Enemies[first]; Alone(w,r); V2 fire=m.Hearths[4].Pos; w.Lit[4]=true; r.Pos=fire+new V2(5,1); w.Party[0].Pos=fire+new V2(1,0); for(float t=0;t<4;t+=Dt) { Stand(w,fire+new V2(1,0)); w.Tick(Dt,Still); } Check(!r.Angry,"does not attack those who rest by the fire");
    return fails; }
  public static void Watch(){ var w=Fresh(21); var r=w.Enemies.First(e=>e.Round!=null); Alone(w,r); w.Bonus[(int)Stat.Melee]=0; r.Hp=r.MaxHp=1e9f; V2 at=r.Round[4]; r.Pos=r.Round[0]; float next=0;
    for(float t=0;t<14;t+=Dt){ Stand(w,at); w.Events.Clear(); w.Tick(Dt,Still); foreach(var ev in w.Events) if(ev.Enemy==r&&ev.Type!=Ev.EnemyHit) Console.WriteLine($"      {t:0.00} {ev.Type}"); if(t>=next){ next+=.25f; Console.WriteLine($"{t:0.00} rel {r.Pos.x-at.x:0.0},{r.Pos.y-at.y:0.0} far {V2.Dist(r.Pos,at):0.00} angry {r.Angry} wheel {r.Wheel:0.0} cd {r.Cooldown:0.0} wind {r.Windup:0.00}"); } } }
  /// Где и с кем сталкиваются: отладка
  public static void Crowd(){ var w=Fresh(31); var last=new Dictionary<int,float>(); for(float t=0;t<120;t+=Dt){ Stand(w,new V2(0,125)); w.Hp=w.MaxHp; w.Tick(Dt,Still); foreach(var e in w.Enemies) if(e.Round!=null&&e.Moving&&!e.Angry) foreach(var o in w.Enemies) if(o!=e&&o.Alive&&V2.Dist(o.Pos,e.Pos)<(o.Def.Radius+e.Def.Radius)*.65f){ int k=e.Index*1000+o.Index; if(!last.TryGetValue(k,out var was)||t-was>1){ V2 d=o.Pos-e.Pos; Console.WriteLine($"{t:0.0} {e.Index} {e.Pos.x:0.0},{e.Pos.y:0.0} with {o.Index} {o.Def.Id} r {o.Def.Radius} home {o.Home.x:0.0},{o.Home.y:0.0} moving {o.Moving} ahead {d.x*e.Dir.x+d.y*e.Dir.y:0.0} across {-d.x*e.Dir.y+d.y*e.Dir.x:0.0} off round {Off(e.Round,e.Pos):0.0}"); } last[k]=t; } } }
  static void Stand(World w,V2 at){ w.Party[0].Pos=at; }
}
