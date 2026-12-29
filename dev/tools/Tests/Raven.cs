using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Ворон: мушкет, картечь, засада, стая, клетка и сдвиг заданий в старых сохранениях.</summary>
static class Raven {
  static int fails; static readonly V2 Still=new V2(0,0); const float T=1/30f;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }

  /// Ворон один (или с кем-то) на пустом месте, враги стоят там, где сказано
  static World Yard(int copies,out List<Enemy> foes,out V2 mid,string kind,params V2[] at){ return Yard(copies,out foes,out mid,kind,null,at); }
  static World Yard(int copies,out List<Enemy> foes,out V2 mid,string kind,string mate,V2[] at){
    var w=new World(900); w.SetDay(20); w.OpenGates=5; w.Bonus[(int)Stat.Hp]=1e7f; w.Bonus[(int)Stat.Crit]=-1; w.Slots=2; w.Copies["voron"]=copies; w.Beaten["dragon"]=1; if(!w.Team.Contains("voron")) w.ToggleHero("voron"); w.ToggleHero("iskra"); if(mate!=null){ w.Copies[mate]=1; w.ToggleHero(mate); } w.Hp=w.MaxHp;
    foreach(var e in w.Enemies) if(!e.Def.Rooted) e.Deaf=1e9f; mid=new V2(0,212.5f); foes=w.Enemies.Where(e=>e.Def.Id==kind&&e.Alive&&!e.Bare).Take(at.Length).ToList(); w.Party[0].Pos=mid; w.Party[0].Cooldown=1e6f;
    for(int i=0;i<foes.Count;i++){ foes[i].Home=foes[i].Pos=mid+at[i]; foes[i].Hp=foes[i].MaxHp=1e12f; foes[i].Angry=true; foes[i].Damage=0; } return w; }
  static void Pin(World w,List<Enemy> foes,V2 mid,V2[] at){ w.Party[0].Pos=mid; for(int i=0;i<foes.Count;i++) if(foes[i].Alive) foes[i].Pos=mid+at[i]; }
  static Dictionary<Enemy,float> Watch(World w,List<Enemy> foes,V2 mid,V2[] at,float time,out int blows){ var got=foes.ToDictionary(e=>e,e=>0f); blows=0; w.Events.Clear(); for(float t=0;t<time;t+=T){ Pin(w,foes,mid,at); w.Tick(T,Still); foreach(var e in w.Events){ if(e.Type==Ev.EnemyHit&&got.ContainsKey(e.Enemy)) got[e.Enemy]+=e.Value; if(e.Type==Ev.CrownHit) blows++; } w.Events.Clear(); if(w.Party[0].Cooldown<50) w.Party[0].Cooldown=1e6f; } return got; }

  public static int Run(){
    var h=Content.Hero("voron"); var w=new World(1);
    Check(Content.Heroes.Last()==h&&Content.Heroes.Length==12&&!w.HeroOpen(h),"the twelfth hero is written last and closed at first"); w.Beaten["dragon"]=1; Check(w.HeroOpen(h),"the dragon opens him");
    Check(Content.Heroes.GroupBy(x=>x.Type).All(g=>g.Count()==4),"four heroes of each weapon");
    var cage=w.Enemies.First(e=>e.Def.Id=="cage_voron"); Check(w.Map.Props.All(p=>V2.Dist(Map.Closest(p,cage.Home),cage.Home)>p.R+cage.Def.Radius)&&w.Enemies.Where(e=>e!=cage&&!e.Tower&&!e.Bare).All(e=>V2.Dist(e.Home,cage.Home)>2.5f)&&Map.ZoneOf(cage.Home)==5,"his cage stands free in the graveyard: "+w.Map.Props.Min(p=>V2.Dist(Map.Closest(p,cage.Home),cage.Home)-p.R).ToString("0.0")+" to things, "+w.Enemies.Where(e=>e!=cage&&!e.Tower&&!e.Bare).Select(e=>(V2.Dist(e.Home,cage.Home),e.Def.Id)).Min());

    // Обычный выстрел: одна пуля, летит быстро
    var at=new[]{new V2(0,5),new V2(1,5.5f),new V2(0,-5)}; w=Yard(1,out var foes,out var mid,"wolf",at); w.Party[0].Cooldown=0; w.Tick(T,Still); Check(w.Shots.Count==1&&w.Shots[0].Speed==h.Flight&&w.Shots[0].Speed>20,"one fast bullet"); var got=Watch(w,foes,mid,at,.4f,out _); Check(got.Count(x=>x.Value>0)==1&&Math.Abs(got.Values.Max()/w.HeroDamage(h)-1)<.02f,"it hits one enemy within 0.4 s: "+string.Join(" ",got.Values.Select(v=>(v/w.HeroDamage(h)).ToString("0.00"))));
    w=Yard(4,out foes,out mid,"wolf",at); w.Party[0].Attacks=3; w.Party[0].Cooldown=0; w.Tick(T,Still); Check(w.Shots.Count==1&&w.Events.All(e=>e.Type!=Ev.Scatter),"no buckshot before the second star");

    // Картечь: всех перед ним, никого сзади и сбоку, спящих и дальних не трогает
    at=new[]{new V2(0,4),new V2(1.8f,4),new V2(-1.6f,3),new V2(0,6.4f),new V2(4,1),new V2(0,-4.5f),new V2(.6f,8.2f),new V2(-.8f,5)};
    w=Yard(5,out foes,out mid,"wolf",at); var asleep=foes[7]; asleep.Angry=false; w.Party[0].Attacks=3; w.Party[0].Cooldown=0; w.Events.Clear(); float hit=w.HeroDamage(h); var hp=foes.Select(e=>e.Hp).ToArray(); w.Tick(T,Still);
    var took=w.Events.Where(e=>e.Type==Ev.EnemyHit).GroupBy(e=>foes.IndexOf(e.Enemy)).ToDictionary(g=>g.Key,g=>g.Sum(e=>e.Value)/hit);
    Check(w.Events.Count(e=>e.Type==Ev.Scatter)==1&&w.Shots.Count==0,"every fourth shot is buckshot"); bool near=foes.Take(4).Select((e,i)=>i).Count(took.ContainsKey)>=3;
    Check(near&&!took.ContainsKey(5)&&!took.ContainsKey(6)&&!took.ContainsKey(7),"it hits those in front, not behind, not far, not asleep: "+string.Join(" ",took.Select(x=>x.Key+":"+x.Value.ToString("0.00")))); Check(took.Values.All(v=>Math.Abs(v-h.Sweep)<.02f),"each takes 1.8 blows"); Check(!asleep.Angry,"a sleeping wolf sleeps on");

    // Засада: всему отряду, пока врагу больше 60 % здоровья
    float Bite(int copies,float left){ var x=Yard(copies,out var f,out var m,"wolf",new[]{new V2(0,4)}); f[0].Hp=f[0].MaxHp*left; x.Party[0].Cooldown=0; var g=Watch(x,f,m,new[]{new V2(0,4)},.6f,out _); return g[f[0]]/x.HeroDamage(h); }
    Check(Math.Abs(Bite(9,1)-1)<.02f,"no ambush before the third star"); Check(Math.Abs(Bite(10,1)-1.3f)<.02f&&Math.Abs(Bite(10,.62f)-1.3f)<.02f,"a fresh enemy takes 30% more: "+Bite(10,1)); Check(Math.Abs(Bite(10,.58f)-1)<.02f,"a wounded one does not");
    { var pair=new[]{new V2(0,1.2f)}; w=Yard(10,out foes,out mid,"wolf","iskra",pair); w.Party[1].Cooldown=0; w.Party[1].Pos=mid+new V2(.6f,.2f); w.Events.Clear(); for(int i=0;i<40&&w.Events.All(e=>e.Type!=Ev.EnemyHit);i++) w.Tick(T,Still); var blow=w.Events.FirstOrDefault(e=>e.Type==Ev.EnemyHit); Check(blow.Value>0&&Math.Abs(blow.Value/w.HeroDamage(Content.Hero("iskra"))-1.3f)<.05f,"the talent works for the whole squad: "+blow.Value/w.HeroDamage(Content.Hero("iskra"))); }

    // Стая: клюёт самых крепких, цели выбраны заранее, пустое место не роняет игру
    var d=Content.CrownOf(Crown.Flock); Check(d.Delay>Content.FlockDive&&d.Step>0,"the first bird has time to dive");
    at=new[]{new V2(0,3),new V2(2,2),new V2(-2,2)}; w=Yard(8,out foes,out mid,"wolf",at); foes[1].Hp=foes[1].MaxHp=2e12f; w.Party[0].Charge=1; w.Party[0].Cooldown=0; float dps=w.HeroDamage(h)/w.Reload(h);
    bool ahead=true; int seen=0; got=foes.ToDictionary(e=>e,e=>0f); int blows=0; Feat feat=null; for(float t=0;t<4;t+=T){ Pin(w,foes,mid,at); w.Tick(T,Still); feat=w.Feats.FirstOrDefault()??feat; foreach(var e in w.Events){ if(e.Type==Ev.EnemyHit&&got.ContainsKey(e.Enemy)) got[e.Enemy]+=e.Value; if(e.Type==Ev.CrownHit){ blows++; if(feat.Prey.Count<blows||feat.Prey[blows-1]==null) ahead=false; } } w.Events.Clear(); w.Party[0].Cooldown=1e6f; }
    Check(blows==d.Hits&&ahead&&feat.Prey.Count==d.Hits,"ten birds, every target is known before the blow"); Check(got[foes[1]]>0&&got[foes[0]]==0&&got[foes[2]]==0&&Math.Abs(got[foes[1]]/dps/(d.Power*d.Hits)-1)<.03f,"all of them go for the toughest: "+string.Join(" ",got.Values.Select(v=>(v/dps).ToString("0.0")))+" seconds of fighting");
    w=Yard(8,out foes,out mid,"wolf",at); foreach(var e in foes) e.Hp=e.MaxHp=w.HeroDamage(h)/w.Reload(h)*d.Power*2.5f; w.Party[0].Charge=1; w.Party[0].Cooldown=0; got=Watch(w,foes,mid,at,4,out blows); Check(foes.All(e=>!e.Alive)&&blows==d.Hits,"weak ones are shared out: nine birds for three wolves, the rest find nobody");
    w=Yard(8,out foes,out mid,"wolf",new[]{new V2(0,3)}); w.Party[0].Charge=1; w.Party[0].Cooldown=0; w.Tick(T,Still); w.Tick(T,Still); foes[0].Pos=new V2(0,150); Check(w.Feats.Count==1,"the flock is called"); foreach(var e in w.Enemies) if(V2.Dist(e.Pos,mid)<9) e.Pos=new V2(0,140); for(int i=0;i<120;i++) w.Tick(T,Still); Check(w.Feats.Count==0,"nobody around: the flock simply flies away");

    // Старые сохранения: задание про Ворона встало перед некромантом
    string Before(World x)=>string.Join(";",x.Save(1000).Split(';').Where(s=>!s.StartsWith("book="))); World Back(int quest,int heard,int circle=0){ var x=new World(3); x.SetDay(5); x.Circle=circle; x.Quest=quest; x.Heard=heard; x.OpenGates=5; foreach(var b in new[]{"bear","golem","frost","king","dragon"}) x.Beaten[b]=x.Since[b]=1; var y=new World(4); if(!y.Load(Before(x),1001)) throw new Exception("не читается"); return y; }
    Check(Content.Quests[Content.RavenQuest].Target=="cage_voron"&&Content.Quests[Content.RavenQuest+1].Target=="necro","quest numbers"); Check(Story.Talks.Any(t=>t.Quest==Content.RavenQuest+1)&&Story.Talks.All(t=>t.Quest!=Content.RavenQuest),"the talk before the necromancer moved along");
    var o=Back(31,31); Check(o.Quest==31&&o.Heard==31&&o.CurrentQuest.Target=="butcher","earlier quests stay"); o=Back(32,32); Check(o.CurrentQuest.Target=="necro"&&o.Heard==33,"the necromancer is still the necromancer, the talk is not repeated"); o=Back(32,30); Check(o.CurrentQuest.Target=="necro"&&o.Heard==30,"an unheard talk is still ahead");
    o=Back(33,32); Check(o.CurrentQuest.Target=="cage_mara","Mara is still Mara"); o=Back(34,34); Check(o.CurrentQuest.Kind==QuestKind.EnterPortal,"the portal is still the portal"); o=Back(12,12,1); Check(o.Quest==12&&o.Heard==12,"other circles are not touched"); var again=new World(5); o=Back(33,33); again.Load(o.Save(2000),2001); Check(again.Quest==o.Quest&&again.Quest==34,"and only once");
    Console.WriteLine(fails==0?"ALL OK":"FAILED "+fails); return fails; }
}
