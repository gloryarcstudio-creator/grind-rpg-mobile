using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Эволюция героев и коронные приёмы: сколько копий, как копится, кого и как бьёт каждый приём.</summary>
static class Regal {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static bool Near(float a,float b,float by=.0004f)=>Math.Abs(a-b)<by;
  static readonly V2 Field=new V2(0,-400);

  /// <summary>Отряд из Искры и героя далеко от всех, вокруг расставлены враги, которых не убить.</summary>
  static World Ring(string id,int copies,int foes,float far,out List<Enemy> list,string kind="wolf"){
    var w=new World(700); w.SetDay(20); w.OpenGates=5; w.Bonus[(int)Stat.Hp]=1e7f; w.Copies["iskra"]=1; w.Copies[id]=copies; w.Slots=2; if(id!="iskra"&&!w.Team.Contains(id)) w.ToggleHero(id); if(id!="iskra") w.ToggleHero("iskra"); w.Hp=w.MaxHp;
    foreach(var e in w.Enemies) if(!e.Def.Rooted) e.Deaf=1e9f; var one=w.Enemies.Where(e=>e.Def.Id==kind&&e.Alive).Take(foes).ToList(); V2 mid=one[0].Home; w.Party[0].Pos=mid;
    for(int i=0;i<one.Count;i++){ double a=i*Math.PI*2/one.Count; one[i].Home=one[i].Pos=mid+new V2((float)Math.Sin(a),(float)Math.Cos(a))*far; one[i].Hp=one[i].MaxHp=1e12f; one[i].Angry=true; one[i].Damage=0; one[i].Deaf=0; } list=one; return w; }
  static void Hold(World w,List<Enemy> foes,V2 mid,float far){ w.Party[0].Pos=mid; for(int i=0;i<foes.Count;i++){ double a=i*Math.PI*2/foes.Count; if(foes[i].Alive) foes[i].Pos=mid+new V2((float)Math.Sin(a),(float)Math.Cos(a))*far; } }

  /// <summary>Даёт герою заряд и считает, сколько ударов и какой урон пришёлся каждому врагу за время приёма.</summary>
  static float[] Use(World w,List<Enemy> foes,float far,out int beats,out float time,out bool held,float seconds=6.5f){
    var got=new float[foes.Count]; V2 mid=w.Party[0].Pos; beats=0; time=0; held=false; float hero=w.HeroDamage(w.Party[0].Hero); bool on=false; w.Party[0].Charge=1; w.Events.Clear();
    for(int i=0;i<30*seconds;i++){ Hold(w,foes,mid,far); w.Tick(1/30f,new V2(0,0)); foreach(var e in w.Events){ if(e.Type==Ev.CrownOn) on=true; if(e.Type==Ev.CrownHit) beats++; if(on&&w.Feats.Count>0) time=i/30f; if(e.Type==Ev.EnemyHit&&on&&foes.Contains(e.Enemy)) got[foes.IndexOf(e.Enemy)]+=e.Value/hero; } if(foes.Any(e=>e.Frozen>0)) held=true; w.Events.Clear(); if(on&&w.Feats.Count==0) break; w.Party[0].Cooldown=on?9:w.Party[0].Cooldown; }
    return got; }

  public static int Run(){
    // Копии
    var w=new World(1); Check(Content.Heroes.All(h=>h.Crown!=Crown.None&&h.CrownName.Length>3&&h.CrownText.Length<=48)&&Content.Heroes.Select(h=>h.Crown).Distinct().Count()==12,"twelve heroes, twelve crowns");
    Check(string.Join(" ",Content.Heroes.Select(h=>Content.EvolveAt(h)))==string.Join(" ",Content.Heroes.Select(h=>h.Rarity==Rarity.Common?25:h.Rarity==Rarity.Uncommon?20:h.Rarity==Rarity.Rare?15:8)),"copies by rarity");
    var lisa=Content.Hero("lisa"); w.Copies["lisa"]=24; Check(!w.Ascended(lisa),"24 copies are not enough"); float was=w.HeroDamage(lisa); w.Copies["lisa"]=25; float now=w.HeroDamage(lisa); Check(w.Ascended(lisa)&&now>was*1.2f&&now<was*1.27f,$"25 are: damage {was:0} to {now:0}");
    w=new World(2); w.Copies["zola"]=7; w.Events.Clear(); typeof(World).GetMethod("GainHero",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public).Invoke(w,new object[]{"zola",w.Pos});
    Check(w.Events.Count(e=>e.Type==Ev.Ascended&&e.Id=="zola")==1,"the eighth copy brings the news"); w.Events.Clear(); typeof(World).GetMethod("GainHero",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Public).Invoke(w,new object[]{"zola",w.Pos}); Check(w.Events.All(e=>e.Type!=Ev.Ascended),"the ninth does not");

    // Заряд копится одинаково у быстрых и медленных
    foreach(var id in new[]{"iskra","klyk","sever"}){ w=Ring(id,30,1,1.3f,out var foe); V2 mid=w.Party[0].Pos; float t=0; bool fired=false; for(int i=0;i<30*40&&!fired;i++){ Hold(w,foe,mid,1.3f); w.Tick(1/30f,new V2(0,0)); t+=1/30f; fired=w.Events.Any(e=>e.Type==Ev.CrownOn); w.Events.Clear(); } Check(fired&&t>13&&t<18.5f,$"{id} is ready after {t:0.0} s of fighting"); }
    w=Ring("lisa",12,1,3,out var weak); V2 at=w.Party[0].Pos; for(int i=0;i<900;i++){ Hold(w,weak,at,3); w.Tick(1/30f,new V2(0,0)); } Check(w.Party[0].Charge==0&&w.Feats.Count==0,"without evolution nothing is charged");

    // Каждый приём: сколько ударов и какая сила
    foreach(var h in Content.Heroes){ CrownDef d=Content.CrownOf(h.Crown); float far=d.Length>0?1.5f:d.Around?Math.Min(d.Radius-.4f,h.Range):Math.Min(1.2f,h.Range); w=Ring(h.Id,40,d.Length>0||h.Crown==Crown.Flock?1:4,far,out var foes); w.Bonus[(int)Stat.Crit]=-1; var got=Use(w,foes,far,out int beats,out float time,out bool held); float per=d.Power*d.Hits/w.Reload(h), top=got.Max();
      Check(beats==d.Hits,$"{h.Id}: {beats} blows in {time:0.0} s"); Check(top>per*.75f&&top<per*1.65f,$"  each target takes {string.Join(" ",got.Select(x=>x.ToString("0.0")))} hits, the table says {per:0.0}"); Check(held==(d.Hold>0),"  "+(d.Hold>0?"enemies are held":"nobody is held")); }

    // Далёкие, спящие и деревья
    w=Ring("grom",30,4,1.6f,out var near); var calm=w.Enemies.First(e=>e.Alive&&!near.Contains(e)&&e.Def.Damage>0&&!e.Def.Boss&&!e.Def.Rooted); var tree=w.Enemies.First(e=>e.Def.Rooted&&e.Alive); var rabbit=w.Enemies.First(e=>e.Alive&&e.Def.Damage<=0&&!e.Def.Rooted&&!e.Def.Static);
    V2 c=w.Party[0].Pos; calm.Pos=calm.Home=c+new V2(2.5f,1); calm.Hp=calm.MaxHp=1e12f; tree.Pos=c+new V2(-2.5f,1); float bark=tree.Hp=tree.MaxHp=1e12f; rabbit.Pos=c+new V2(0,2.5f); rabbit.Hp=rabbit.MaxHp=1e6f; w.Party[0].Charge=1; bool done=false;
    for(int i=0;i<90&&!done;i++){ Hold(w,near,c,1.6f); calm.Pos=c+new V2(2.5f,1); calm.Angry=false; rabbit.Pos=c+new V2(0,2.5f); w.Tick(1/30f,new V2(0,0)); done=w.Events.Any(e=>e.Type==Ev.CrownHit); w.Events.Clear(); if(w.Feats.Count>0) w.Party[0].Cooldown=9; }
    Check(done&&calm.Hp==calm.MaxHp&&!calm.Angry,"a calm "+calm.Def.Id+" is not woken"); Check(tree.Hp==bark,"trees are not cut"); Check(rabbit.Hp<rabbit.MaxHp,"harmless "+rabbit.Def.Id+" is hit");

    // Один слабый враг приёма не стоит, босс стоит
    w=Ring("lisa",30,1,3,out var single); at=w.Party[0].Pos; single[0].Hp=single[0].MaxHp=w.HeroDamage(lisa)*2.5f; Check(!w.CrownNext(Full(w),single[0]),"a weak enemy is not worth it"); single[0].Hp=w.HeroDamage(lisa)*5; Check(w.CrownNext(Full(w),single[0]),"a strong one is");
    w=Ring("lisa",30,4,3,out var pack); foreach(var e in pack) e.Hp=5; Check(w.CrownNext(Full(w),pack[0]),"and so is a pack"); var bear=w.Enemies.First(e=>e.Def.Id=="bear"); bear.Hp=1; Check(w.CrownNext(Full(w),bear),"and any boss"); tree=w.Enemies.First(e=>e.Def.Rooted); Check(!w.CrownNext(w.Party[0],tree),"but not a tree");

    // Лечение, жатва, поджог
    w=Ring("veresk",30,3,1.2f,out var some); w.Bonus[(int)Stat.Regen]=0; w.Hp=w.MaxHp*.3f; float before=w.Hp; w.Party[0].Charge=1; at=w.Party[0].Pos; for(int i=0;i<90&&w.Feats.Count==0;i++){ Hold(w,some,at,1.2f); w.Tick(1/30f,new V2(0,0)); } Check(w.Hp>before+w.MaxHp*.19f&&w.Hp<before+w.MaxHp*.24f,$"roots heal a fifth: {before/w.MaxHp:0.00} to {w.Hp/w.MaxHp:0.00}");
    w=Ring("mara",30,5,2.4f,out var souls); w.Hp=w.MaxHp*.3f; before=w.Hp; foreach(var e in souls.Skip(3)) e.Hp=e.MaxHp*.2f; w.Party[0].Charge=1; at=w.Party[0].Pos; for(int i=0;i<150&&!(w.Feats.Count==0&&i>40);i++){ Hold(w,souls,at,2.4f); w.Tick(1/30f,new V2(0,0)); } Check(souls.Count(e=>e.Alive)==3,"the harvest finishes the weak: "+souls.Count(e=>e.Alive)+" of 5 stay"); Check(w.Hp>before+w.MaxHp*.2f,"and heals for each soul");
    w=Ring("zola",30,3,1.2f,out var hot); w.Party[0].Charge=1; at=w.Party[0].Pos; bool burnt=false; for(int i=0;i<90;i++){ Hold(w,hot,at,1.2f); w.Tick(1/30f,new V2(0,0)); burnt|=hot.All(e=>e.Burn>0); } Check(burnt,"the star sets everyone on fire");
    var big=Ring("sever",30,1,2,out _,"wolf"); bear=big.Enemies.First(e=>e.Def.Id=="bear"); big.Party[0].Pos=bear.Pos+new V2(0,-3); bear.Hp=bear.MaxHp=1e12f; bear.Angry=true; big.Party[0].Charge=1; bool ice=false; int blows=0; for(int i=0;i<150;i++){ big.Hp=big.MaxHp; big.Tick(1/30f,new V2(0,0)); ice|=bear.Frozen>0; blows+=big.Events.Count(e=>e.Type==Ev.CrownHit); big.Events.Clear(); } Check(!ice&&blows>=6,"a boss is hit by the storm but does not freeze");

    // Чакрамы кружат, пока Вихрь дерётся
    w=Ring("vikhr",30,2,2.4f,out var pair); w.Party[0].Charge=1; at=w.Party[0].Pos; int shots=0; for(int i=0;i<130;i++){ Hold(w,pair,at,2.4f); w.Tick(1/30f,new V2(0,0)); if(w.Feats.Count>0) shots+=w.Events.Count(e=>e.Type==Ev.HeroAttack); w.Events.Clear(); } Check(shots>=2,"Vikhr keeps throwing while the ring turns: "+shots);

    // Всё гаснет, когда отряд меняется, гибнет или уходит
    w=Ring("vikhr",30,2,2.4f,out pair); w.Party[0].Charge=1; at=w.Party[0].Pos; for(int i=0;i<30;i++){ Hold(w,pair,at,2.4f); w.Tick(1/30f,new V2(0,0)); } Check(w.Feats.Count==1,"the ring turns"); w.Party[0].Charge=.5f; var keep=w.Party[0]; w.ToggleHero("iskra"); Check(w.Party.Any(u=>u.Hero.Id=="vikhr"),"the party changed"); w.Tick(1/30f,new V2(0,0)); Check(w.Feats.All(f=>w.Party.Contains(f.By)),"a crown never outlives its hero");
    w.Hp=0; typeof(World).GetMethod("Die",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic)?.Invoke(w,null); w=Ring("sever",30,3,1.2f,out some); w.Party[0].Charge=1; at=w.Party[0].Pos; for(int i=0;i<25;i++){ Hold(w,some,at,1.2f); w.Tick(1/30f,new V2(0,0)); } Check(w.Feats.Count==1,"the storm blows"); w.Bonus[(int)Stat.Hp]=0; w.Hp=1; foreach(var e in some){ e.Damage=1e6f; e.Cooldown=0; e.Frozen=0; } for(int i=0;i<200&&!w.Dead;i++){ Hold(w,some,at,1.2f); w.Tick(1/30f,new V2(0,0)); } Check(w.Dead&&w.Feats.Count==0,"death stops it");

    // Сохранение
    w=new World(5); w.Copies["lisa"]=26; w.Copies["grom"]=19; var y=new World(6); Check(y.Load(w.Save(1000),1001)&&y.Ascended(lisa)&&!y.Ascended(Content.Hero("grom")),"evolution comes from the copies in the save");
    Console.WriteLine(fails==0?"ALL OK":"FAILED "+fails); return fails;
  }
  static Unit Full(World w){ w.Party[0].Charge=1; return w.Party[0]; }
}
