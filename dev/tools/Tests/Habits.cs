using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Повадки обычных зверей во втором и следующих кругах.</summary>
static class Habits {
  static int fails; const float dt=1/30f; static readonly V2 Still=new V2(0,0);
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly System.Reflection.MethodInfo Size=typeof(World).GetMethod("Size",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
  static World Wild(int circle,int day=20,int seed=1){ var w=new World(seed); w.SetDay(day); w.OpenGates=5; w.Circle=circle; w.Bonus[(int)Stat.Hp]=1e12f; w.Hp=w.MaxHp; foreach(var e in w.Enemies){ Size.Invoke(w,new object[]{e}); e.Hp=e.MaxHp; } return w; }
  /// Один зверь с повадкой, остальные рядом убраны, отряд стоит к югу от него.
  static World One(int circle,Habit h,float near,out Enemy b,string id=null,int seed=1){ World w=null; b=null; for(int day=1;day<60&&b==null;day++){ w=Wild(circle,day,seed); b=w.Enemies.Where(e=>e.Habit==h&&(id==null||e.Def.Id==id)&&Clear(w,e,near)).Skip((seed-1)*2).FirstOrDefault(); }
    var x=b; foreach(var e in w.Enemies) if(e!=x&&!e.Def.Static&&V2.Dist(e.Pos,x.Pos)<22){ e.Alive=false; e.RespawnLeft=1e9f; }
    Ready.Move(w,b.Home+new V2(0,-near)); b.Angry=true; b.Cooldown=9; w.Events.Clear(); return w; }
  static bool Clear(World w,Enemy e,float near){ for(float k=0;k<=near+1.5f;k+=.5f){ V2 p=e.Home+new V2(0,-k); if(V2.Dist(w.Map.Resolve(p,.6f,5,0),p)>.02f) return false; } for(float s=-2.2f;s<=2.2f;s+=.4f){ V2 p=e.Home+new V2(s,-near); if(V2.Dist(w.Map.Resolve(p,.6f,5,0),p)>.02f) return false; } return true; }
  static int Run(World w,Enemy b,float time,Func<float,V2> way,List<GameEvent> all=null){ int hits=0; for(float t=0;t<time;t+=dt){ w.Events.Clear(); if(b!=null) b.Cooldown=9; w.Tick(dt,way(t)); hits+=w.Events.Count(e=>e.Type==Ev.PlayerHit); all?.AddRange(w.Events); } return hits; }

  public static int All(){
    // Кому достаётся
    var w=Wild(0); Check(w.Enemies.All(e=>e.Habit==Habit.None&&e.Shell==0),"the first circle has plain beasts");
    for(int c=1;c<=8;c++){ w=Wild(c); var odd=w.Enemies.Where(e=>e.Habit!=Habit.None).ToList(); int able=w.Enemies.Count(e=>!e.Def.Boss&&!e.Def.Static&&e.Def.Damage>0&&e.Def.Hero==null&&e.Def.Gem==0&&e.Def.Vip==0&&e.Den<0&&!e.Bare); int kinds=odd.Select(e=>e.Habit).Distinct().Count();
      Check(odd.Count>able*.15&&odd.Count<able*.45&&kinds==(c%4==0?3:1)&&(c%4==0||odd[0].Habit==(Habit)(c%4)),$"circle {c+1}: {odd.Count} of {able} beasts, habits {kinds}");
      Check(odd.All(e=>!e.Def.Boss&&!e.Def.Static&&e.Def.Damage>0&&e.Def.Hero==null&&e.Def.Gem==0&&e.Def.Vip==0&&e.Den<0&&!e.Bare&&!e.Haunted&&!e.Wanted),"  only common beasts"); Check(odd.All(e=>e.Habit!=Habit.Leap||!e.Def.Shoots&&e.Def.Pots<=0),"  those who shoot do not jump"); Check(odd.All(e=>(e.Shell==Content.ShellHits)==(e.Habit==Habit.Shell)),"  shields are whole");
      foreach(int land in new[]{0,1,2,3,4,5}) Check(odd.Any(e=>Map.ZoneOf(e.Home)==land),"  land "+land+": "+odd.Count(e=>Map.ZoneOf(e.Home)==land)); }
    w=Wild(2); var y=new World(9); Check(y.Load(w.Save(1000),1000),"loads"); y.SetDay(w.Day); Check(w.Enemies.Zip(y.Enemies).All(p=>p.First.Habit==p.Second.Habit),"the same beasts after the save");
    var next=Wild(2,21); Check(w.Enemies.Zip(next.Enemies).Count(p=>p.First.Habit!=p.Second.Habit)>20,"tomorrow others learn it");
    var a=w.Enemies.First(e=>e.Habit!=Habit.None&&!Content.Steady(e.Def.Stat)); float usual=w.Enemies.First(e=>e.Def==a.Def&&e.Habit==Habit.None&&!e.Haunted&&!e.Wanted&&!e.Bare).Amount; Check(Math.Abs(a.Amount/usual-Content.HabitReward)<.01f,$"it gives more: {a.Amount/usual:0.00}");
    foreach(var h in Content.Habits) Check(h.Of.Length>1&&h.Trick.Length>0&&h.News.Length is >0 and <60&&h.Hint.Length>0&&Content.HabitOf(h.Kind)==h,"words: "+World.Called(new Enemy{Def=Content.Enemy("wolf"),Habit=h.Kind}));

    // Прыжок
    foreach(int seed in new[]{1,2,3}){
      w=One(1,Habit.Leap,5,out var b,null,seed); var log=new List<GameEvent>(); w.Tick(dt,Still); w.Tick(dt,Still); Check(b.Air>0&&w.Hazards.Count(h=>h.Look==HazardLook.Leap)==1&&w.Hazards[0].Covers(w.Pos),b.Def.Id+" leaps, the place is marked");
      V2 land=w.Hazards[0].Pos; int hits=Run(w,b,1.2f,t=>Still,log); Check(hits==1&&V2.Dist(log.First(e=>e.Type==Ev.HazardHit).From,land)<.05f&&b.Air==0&&!w.Hazards.Any(h=>h.Look==HazardLook.Leap),$"  who stands is hit once: {hits}"); Check(log.Count(e=>e.Type==Ev.HazardHit&&e.Id=="Leap")==1,"  one landing");
      for(int side=-1;side<=1;side+=2){ w=One(1,Habit.Leap,5,out b,null,seed); w.Tick(dt,Still); w.Tick(dt,Still); hits=Run(w,b,.9f,t=>new V2(side,0)); Check(hits==0,"  who steps aside is safe: "+hits); }
      w=One(1,Habit.Leap,5,out b,null,seed); log.Clear(); Run(w,b,14,t=>b.Air>0?Still:new V2(0,-1)*(V2.Dist(b.Pos,w.Pos)<4?1:0),log); int leaps=log.Count(e=>e.Type==Ev.HazardWarn&&e.Id=="Leap"); Check(leaps>=1&&leaps<=3,"  not too often: "+leaps);
      w=One(1,Habit.Leap,5,out b,null,seed); w.Tick(dt,Still); w.Tick(dt,Still); b.Frozen=1; hits=Run(w,b,.95f,t=>Still); Check(hits==0&&w.Hazards.Count==0,"  frozen in the air it does not hit"); }
    w=Wild(1); foreach(int seed in new[]{1,2}){ w=One(1,Habit.Leap,5,out var b,null,seed); w.Bonus[(int)Stat.Hp]=1; w.Hp=1; Run(w,b,1.4f,t=>Still); Check(w.Dead&&b.Air==0&&w.Hazards.Count==0,"the squad fell, the sky is clear"); }

    // Взрыв
    foreach(int seed in new[]{1,2,3}){
      w=One(2,Habit.Burst,1.6f,out var b,null,seed); w.Bonus[(int)Stat.Melee]=w.Bonus[(int)Stat.Ranged]=w.Bonus[(int)Stat.Magic]=1e20f; for(int i=0;i<150&&b.Alive;i++){ w.Events.Clear(); w.Tick(dt,Still); } V2 at=b.Pos; Check(!b.Alive&&w.Hazards.Count(h=>h.Look==HazardLook.Flare)==1,b.Def.Id+" fell, the ground burns under it");
      int hits=Run(w,null,1.4f,t=>Still); Check(hits==1&&w.Hazards.Count==0,"  who stands is hit: "+hits);
      w=One(2,Habit.Burst,1.6f,out b,null,seed); w.Bonus[(int)Stat.Melee]=w.Bonus[(int)Stat.Ranged]=w.Bonus[(int)Stat.Magic]=1e20f; for(int i=0;i<150&&b.Alive;i++){ w.Events.Clear(); w.Tick(dt,Still); } hits=Run(w,null,1.4f,t=>new V2(0,-1)); Check(hits==0,"  who steps back is safe: "+hits); }
    { w=One(2,Habit.Burst,8,out var b); var pal=w.Enemies.First(e=>!e.Alive&&!e.Bare&&!e.Def.Boss&&!e.Def.Static&&e.Def.Damage>0&&e.Def.Vip==0); pal.Alive=true; pal.Hp=pal.MaxHp; pal.Pos=b.Pos+new V2(1,0); typeof(World).GetMethod("Kill",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).Invoke(w,new object[]{b}); Run(w,null,1.3f,t=>new V2(0,-1)); Check(pal.Hp<pal.MaxHp*(1-Content.FlareBeasts*.9f),$"beasts nearby are hurt: {pal.Hp/pal.MaxHp:0.00}"); }

    // Щит
    foreach(int seed in new[]{1,2,3}){ w=One(3,Habit.Shell,1.6f,out var b,null,seed); float full=b.Hp; var log=new List<GameEvent>(); for(int i=0;i<600&&b.Shell>0;i++){ w.Events.Clear(); b.Cooldown=9; w.Tick(dt,Still); log.AddRange(w.Events); }
      int hits=log.Count(e=>e.Type==Ev.ShellHit); Check(b.Shell==0&&hits<=Content.ShellHits&&hits>=Content.ShellHits/Content.ShellWeak,$"{b.Def.Id}: the shield took {hits} blows"); Check(log.Where(e=>e.Type==Ev.ShellHit).All(e=>e.Crit==(b.Def.Versus(e.Damage)>1)),"  weak spots are marked");
      Run(w,b,2,t=>Still); Check(b.Hp<full,"  then it is hurt"); Ready.Move(w,b.Home+new V2(0,-14)); Run(w,b,14,t=>Still); Check(b.Shell==Content.ShellHits&&!b.Angry,"  it rests and the shield is back"); }
    { w=One(3,Habit.Shell,1.6f,out var b); w.Bonus[(int)Stat.Melee]=w.Bonus[(int)Stat.Ranged]=w.Bonus[(int)Stat.Magic]=1e20f; int n=0; for(int i=0;i<150&&b.Alive;i++){ w.Events.Clear(); w.Tick(dt,Still); n+=w.Events.Count(e=>e.Type==Ev.ShellHit); } Check(!b.Alive&&n==1,"a mighty blow breaks it at once: "+n); }
    return fails; }
}
