using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Поражение: кто победил и сколько ему оставалось, когда отряд встаёт и какие советы получает.</summary>
static class Falls {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly System.Reflection.BindingFlags Any=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static void Kill(World w,Enemy by){ typeof(World).GetMethod("HurtPlayer",Any).Invoke(w,new object[]{1e12f,by,DamageType.Melee,true,0}); }
  static void Run(World w,float t){ for(float x=0;x<t;x+=1/30f) w.Tick(1/30f,new V2(0,0)); }
  static Enemy Near(World w,string id,float share){ var e=w.Enemies.First(q=>q.Def.Id==id&&q.Alive); w.Party[0].Pos=e.Pos+new V2(-1.5f,-1); e.Hp=e.MaxHp*share; return e; }
  static string Kinds(World w,int most=9)=>string.Join(" ",w.Advise(most).Select(a=>a.Kind));

  public static int All(){
    var w=new World(1); w.SetDay(20); var wolf=Near(w,"wolf",.63f); Check(w.Slayer==null&&!w.Rise(),"nobody has fallen yet, nothing to rise from");
    Kill(w,wolf); Check(w.Dead&&w.Slayer==wolf&&Math.Abs(w.SlayerLeft-.63f)<.001f,"the slayer and its health are remembered");
    Check(!w.Rise()&&w.Dead,"the party cannot rise in the first blink"); Run(w,.7f); w.Events.Clear(); Check(w.Rise()&&!w.Dead&&w.Hp==w.MaxHp&&w.Events.Any(e=>e.Type==Ev.PlayerRevived),"then it rises at once, healthy");
    Check(V2.Dist(w.Pos,w.Map.Hearths[w.LastHearth].Pos)<3,"at the last campfire");
    w=new World(2); w.SetDay(20); Kill(w,Near(w,"wolf",1)); Run(w,2.4f); bool lies=w.Dead; Run(w,.4f); Check(lies&&!w.Dead,"without a reader it rises by itself after 2.6 s");
    w=new World(2); w.SetDay(20); w.FallTime=25; Kill(w,Near(w,"wolf",1)); Run(w,20); lies=w.Dead; Run(w,6); Check(lies&&!w.Dead,"with a reader it waits longer, but not forever");
    // В бою с боссом виноват босс, даже если добил кто-то другой
    w=new World(3); w.SetDay(20); w.Bonus[(int)Stat.Hp]=1e9f; w.Hp=w.MaxHp; var bear=Near(w,"bear",.4f); Run(w,3); bear.Hp=bear.MaxHp*.12f; Check(w.Duel==bear,"the duel is on"); Kill(w,w.Enemies.First(e=>e.Def.Id=="wolf"&&e.Alive)); Check(w.Slayer==bear&&w.SlayerLeft<.13f&&w.SlayerLeft>.05f,"in a duel the boss is the slayer");
    w=new World(4); w.SetDay(20); Kill(w,null); Check(w.Slayer==null&&w.SlayerLeft==0,"the ground itself has no face");
    // Титан
    w=new World(5); w.SetDay(20); w.TitanLevel=1; w.Rage=1; Kill(w,Near(w,"wolf",1)); Check(w.TitanUnused&&Kinds(w).Contains("Titan"),"an unused Titan is noticed");
    w=new World(5); w.SetDay(20); w.TitanLevel=1; w.Rage=.9f; Kill(w,Near(w,"wolf",1)); Check(!w.TitanUnused&&!Kinds(w).Contains("Titan"),"an unready Titan is not");
    // Советы: сначала то, что даёт больше
    w=new World(6); w.SetDay(20); Check(Kinds(w).StartsWith("Kits Errand Today"),"a beginner takes the free kits and goes on: "+Kinds(w)); Check(w.Advise(2).Count==2,"no more than asked");
    foreach(var s in Content.KitStats) if(w.KitFree(s,0)) w.BuyKit(s,0); w.Crystals=0; Check(Kinds(w)=="Errand Today","kits taken, kits forgotten: "+Kinds(w));
    w.Crystals=35; Check(Kinds(w).StartsWith("Chest"),"thirty crystals buy a hero chest: "+Kinds(w)); w.Crystals=45; Check(Kinds(w).StartsWith("Gear Chest"),"forty buy gear: "+Kinds(w));
    w.VipPoints=20; Check(Kinds(w).StartsWith("Daily"),"the daily chest goes first: "+Kinds(w)); 
    w.OpenGates=5; w.Slots=2; w.Copies["zola"]=9; if(w.Team.Contains("zola")) w.ToggleHero("zola"); var first=w.Advise(1)[0]; Check(first.Kind==AdviceKind.Team&&first.Gain>=Content.BetterBy,"a much stronger squad is the first advice: ×"+first.Gain.ToString("0.0"));
    List<string> best; w.BetterTeam(w.LandNow,out best); w.SetTeam(best); Check(!Kinds(w).Contains("Team"),"the best squad needs no advice");
    w=new World(7); w.SetDay(20); for(int i=0;i<40;i++){ w.Quest++; if(w.CurrentQuest==null) break; } Check(w.Advise(3).Count>0,"there is always something to say");
    return fails;
  }
}
