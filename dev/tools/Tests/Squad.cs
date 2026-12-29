using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Состав отряда и предложения с таймером: замена, лучший отряд, пять видов наград.</summary>
static class Squad {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static World Full(int seed,int copies=6,int slots=4){ var w=new World(seed); w.SetDay(20); w.OpenGates=5; w.Slots=slots; foreach(var h in Content.Heroes) w.Copies[h.Id]=copies; w.SetTeam(new List<string>{"iskra","lisa","veresk","grom"}.Take(slots).ToList()); w.Hp=w.MaxHp; return w; }

  /// <summary>Настоящий бой: сколько секунд отряд валит врага, который не отвечает.</summary>
  static float Dps(World w,Enemy e,float seconds=60){ V2 mid=e.Home; typeof(World).GetMethod("Gather",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public).Invoke(w,new object[]{mid+new V2(0,-1.3f)}); w.Party[0].Pos=mid+new V2(0,-1.3f); foreach(var x in w.Enemies) if(x!=e){ x.Home=x.Pos=new V2(0,-400); x.Deaf=1e9f; } e.Hp=e.MaxHp=1e12f; e.Damage=0; e.Angry=true; double sum=0; for(int i=0;i<30*5;i++){ e.Pos=mid; e.Hp=1e12f; w.Hp=w.MaxHp; w.Party[0].Pos=mid+new V2(0,-1.3f); w.Tick(1/30f,new V2(0,0)); w.Events.Clear(); }
    for(int i=0;i<30*seconds;i++){ e.Pos=mid; e.Hp=1e12f; w.Hp=w.MaxHp; w.Party[0].Pos=mid+new V2(0,-1.3f); w.Tick(1/30f,new V2(0,0)); foreach(var v in w.Events) if(v.Type==Ev.EnemyHit&&v.Enemy==e) sum+=v.Value; w.Events.Clear(); } return (float)(sum/seconds); }

  public static int Run(){
    // Замена и места
    var w=Full(1); Check(w.Team.SequenceEqual(new[]{"iskra","lisa","veresk","grom"}),"the team is set whole");
    w.Hp=w.MaxHp*.4f; Check(w.SwapHero("lisa","yara")&&w.Team.SequenceEqual(new[]{"iskra","yara","veresk","grom"})&&w.Party[1].Hero.Id=="yara","the newcomer takes the same place"); Check(Math.Abs(w.Hp/w.MaxHp-.4f)<.001f,"wounds stay the same share");
    Check(!w.SwapHero("lisa","zola")&&!w.SwapHero("iskra","yara"),"one who is not in the team is not replaced, one who is in is not doubled"); w.Copies.Remove("zola"); Check(!w.SwapHero("iskra","zola"),"one who has not come cannot join");
    Check(w.SetTeam(new List<string>{"zola","sever","sever","mara","lisa","grom","klyk"})&&w.Team.SequenceEqual(new[]{"sever","mara","lisa","grom"}),"strangers, doubles and extra ones are left out"); Check(!w.SetTeam(new List<string>{"zola"})&&w.Team.Count==4,"the team is never empty");
    V2 at=w.Pos; w.SetTeam(new List<string>{"mara","iskra"}); Check(V2.Dist(at,w.Pos)<.01f,"the leader stands where the squad stood");

    // Лучший отряд: проверяем перебором снаружи
    foreach(int land in new[]{0,1,2,3,4,5}){ w=Full(3,1+land); w.Copies["klyk"]=4; w.Copies["zola"]=9; for(int t=2;t<5;t++) w.Bonus[t]=200*(land+1)*(t==2+land%3?2:1); var best=w.BestTeam(land); float top=w.LineupScore(best,land), real=0; var ids=Content.Heroes.Select(h=>h.Id).ToList();
      for(int m=0;m<1<<11;m++) if(System.Numerics.BitOperations.PopCount((uint)m)==4) real=Math.Max(real,w.LineupScore(ids.Where((_,i)=>(m>>i&1)==1),land)); Check(top>=real*.9999f&&best.Distinct().Count()==4,$"land {land}: best is {string.Join(" ",best)}, x{top/w.LineupScore(w.Team,land):0.00}");
      float k=w.BetterTeam(land,out var next); w.SetTeam(next); Check(k>=1&&Math.Abs(w.BetterTeam(land,out _)-1)<.0001f,"  after it nothing is better"); }
    w=Full(4); var keep=new List<string>(w.Team); w.SetTeam(w.BestTeam(2)); Check(keep.Select((id,i)=>!w.Team.Contains(id)||w.Team[i]==id).All(x=>x),"those who stay keep their places");
    w=new World(5); Check(w.BestTeam(0).SequenceEqual(new[]{"iskra"})&&w.BetterTeam(0,out _)==1,"with one hero there is nothing to choose"); w.Copies["lisa"]=1; w.Slots=2; Check(w.BestTeam(0).Count==2&&w.BetterTeam(0,out _)>1.2f,"a free place is filled");
    Check(Enumerable.Range(0,6).All(l=>Enumerable.Range(0,3).All(t=>w.LandVersus(l,(DamageType)t)>.3f&&w.LandVersus(l,(DamageType)t)<2.5f)),"weapons by land: "+string.Join(", ",Enumerable.Range(0,6).Select(l=>string.Join("/",Enumerable.Range(0,3).Select(t=>w.LandVersus(l,(DamageType)t).ToString("0.00"))))));

    // Оценка похожа на настоящий бой: порядок составов тот же
    var sets=new[]{new[]{"iskra","lisa"},new[]{"grom","klyk"},new[]{"yara","sever"},new[]{"zola","vikhr"},new[]{"bulat","voron"},new[]{"voron","mara"}}; float before=0; bool grows=true; string said="";
    foreach(var s in sets){ w=Full(6,4,2); w.SetTeam(s.ToList()); var foe=w.Enemies.First(e=>e.Alive&&e.Def.Id=="wolf"); float dps=Dps(w,foe), guess=w.TeamDamage(0); said+=$" {string.Join("+",s)} {dps:0}/{guess:0}"; if(dps<before) grows=false; before=dps; Check(dps/guess>.55f&&dps/guess<1.8f,$"  {string.Join("+",s)}: fight {dps:0} a second, the window says {guess:0}"); } Check(grows,"the order is the same in a fight");

    // Предложения
    var seen=new Dictionary<OfferKind,int>(); w=Full(7); for(int i=0;i<4000;i++){ w.OfferActive=false; w.OfferIn=0; w.Wrath=0; w.Hp=w.MaxHp; typeof(World).GetMethod("TickOffer",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).Invoke(w,new object[]{.01f}); seen[w.Offer]=seen.GetValueOrDefault(w.Offer)+1; }
    Check(seen.Count==5&&seen[OfferKind.Stat]>1800&&seen[OfferKind.Stat]<2200&&seen[OfferKind.Copy]>240&&seen[OfferKind.Copy]<400,"five kinds: "+string.Join(", ",seen.OrderBy(x=>x.Key).Select(x=>x.Key+" "+x.Value)));
    w=Full(8); w.Suggest(OfferKind.Crystals); int had=w.Crystals, want=(int)w.OfferAmount; w.TakeOffer(); w.TakeOffer(); Check(w.Crystals==had+want&&want==6,"crystals come once: +"+want);
    w.Suggest(OfferKind.Copy); string id=w.OfferHero; int n=w.CopiesOf(id); w.TakeOffer(); Check(w.CopiesOf(id)==n+1,"the promised copy came: "+id); w=new World(9); for(int i=0;i<200;i++){ w.Suggest(OfferKind.Copy); if(w.OfferHero!="iskra") Check(false,"a closed hero is offered: "+w.OfferHero); } Check(true,"before the first boss only the open hero is offered");
    w=Full(10); w.Suggest(OfferKind.Double); int r=w.Rested; w.TakeOffer(); Check(w.Rested==r+10,"ten double wins");
    w=Full(11,4,1); var one=w.Enemies.First(e=>e.Alive&&e.Def.Id=="wolf"); float calm=Dps(w,one,40); w=Full(11,4,1); one=w.Enemies.First(e=>e.Alive&&e.Def.Id=="wolf"); w.Suggest(OfferKind.Wrath); w.TakeOffer(); w.Wrath=1e6f; float wild=Dps(w,one,40); Check(wild/calm>1.85f&&wild/calm<2.15f,$"rage doubles the blows: x{wild/calm:0.00}");
    w=Full(12); w.Suggest(OfferKind.Wrath); w.TakeOffer(); w.Suggest(OfferKind.Wrath); Check(w.Offer==OfferKind.Stat,"no second rage while the first lasts"); w.OfferActive=false; w.OfferIn=1e6f; float t2=0; while(w.Wrath>0&&t2<100){ w.Tick(.05f,new V2(0,0)); t2+=.05f; w.Events.Clear(); } Check(t2>59&&t2<61,$"it lasts {t2:0} s");
    w=Full(13); w.Suggest(OfferKind.Stat); for(int i=0;i<30*21;i++){ w.Tick(1/30f,new V2(0,0)); w.Events.Clear(); } Check(!w.OfferActive&&w.OfferIn>70,"an offer waits 20 seconds and goes");
    Console.WriteLine(fails==0?"ALL OK":"FAILED "+fails); return fails;
  }
}
