using System; using System.Collections.Generic; using System.IO; using System.Linq; using Ember.Core;

/// <summary>Сила героев: новые не слабее стартовых, а копия заметна в любой земле.</summary>
static class Heroes {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }

  /// Таблица по сохранениям бота (см. KEEP): dotnet Tests.dll heroes ПАПКА. Чем герой полезен и что даёт ещё одна копия.
  public static void Table(string dir){
    foreach(var f in Directory.GetFiles(dir,"*.txt").OrderBy(f=>int.Parse(Path.GetFileNameWithoutExtension(f).Split('_')[2]))){
      var w=new World(1); if(!w.Load(File.ReadAllText(f),0)) { Console.WriteLine("не читается "+f); continue; }
      int land=w.LandNow; Console.WriteLine($"## {Path.GetFileNameWithoutExtension(f)} земля {land}, отряд {string.Join("+",w.Team)}, лучший {string.Join("+",w.BestTeam(land))} x{w.BetterTeam(land,out _):0.00}");
      foreach(var h in Content.Heroes){ int n=w.CopiesOf(h.Id); if(n==0) continue; float hit=w.HeroDamage(h),was=w.HeroDamage(h,Math.Max(1,n-1)),next=w.HeroDamage(h,n+1);
        Console.WriteLine($"   {h.Id,-7} {h.Rarity,-9} x{n,-3} удар {hit,9:0} в секунду {hit/w.Reload(h),9:0}  ещё копия +{(next/hit-1)*100:0.0}%  своя сила {w.HeroPower(h)/(hit)*100:0}%"); }
    }
  }

  static World Grown(float atk,params (string id,int n)[] squad){ var w=new World(1); w.OpenGates=5; w.Slots=2; foreach(var t in new[]{Stat.Melee,Stat.Ranged,Stat.Magic}) w.Bonus[(int)t]=atk; foreach(var h in Content.Heroes) w.Copies[h.Id]=1; foreach(var (id,n) in squad) w.Copies[id]=n; return w; }

  public static int All(){
    var isk=Content.Hero("iskra"); var w=new World(1);
    Check(Math.Abs(Content.Force(isk)*Content.UsualBlow/isk.Cooldown-1)<.001f&&w.HeroDamage(isk)==w.HeroDamage(isk,1),"the first hero has no bonus of its own");
    Check(Content.CopyPower(isk,0)==0&&Content.CopyPower(isk,1)==0&&Content.CopyPower(isk,2)>0,"the first copy is the hero itself");
    for(int i=1;i<4;i++) Check(Content.Grade[i]>Content.Grade[i-1]&&Content.CopyBoost[i]>Content.CopyBoost[i-1],"a rarer hero is stronger, and so is its copy: "+(Rarity)i);
    foreach(Rarity r in Enum.GetValues(typeof(Rarity))) if(r>Rarity.Epic) Check(Content.Heroes.All(h=>h.Rarity!=r)||Content.Grade.Length>(int)r,"no hero is off the table: "+r);

    // На одной копии все герои одной редкости равны по урону в секунду, а медленный бьёт реже, но больнее
    w=Grown(20000); Func<HeroDef,float> dps=h=>w.HeroDamage(h)/w.Reload(h);
    foreach(var g in Content.Heroes.GroupBy(h=>h.Rarity)){ float lo=g.Min(dps),hi=g.Max(dps); Check(hi/lo<1.25f,$"equals of rarity {g.Key} are equal: {lo:0}..{hi:0}"); }
    foreach(var a in Content.Heroes) foreach(var b in Content.Heroes) if(a.Rarity>b.Rarity) if(dps(a)<=dps(b)) Check(false,$"{a.Id} is not stronger than {b.Id}: {dps(a):0} and {dps(b):0}");
    // Столько копий у бота к последней земле: редких меньше, и всё же новые герои сильнее
    w=Grown(20000,("iskra",18),("lisa",26),("veresk",19),("grom",12),("klyk",5),("sever",4),("yara",14),("vikhr",9),("zola",4),("bulat",3)); w.Slots=4;
    var team=w.BestTeam(5); Check(team.Count(id=>Content.Hero(id).Rarity>=Rarity.Rare)>=2&&team.Any(id=>Content.Hero(id).Rarity==Rarity.Epic),"in the last land the best squad is not the first one: "+string.Join("+",team));

    // Копия видна в любой земле и на любом круге
    foreach(float atk in new[]{30f,3000f,30000f,3e6f}) for(int circle=1;circle<=3;circle++){ w=Grown(atk); w.Circle=circle;
      foreach(var h in Content.Heroes) foreach(int n in new[]{1,5,10}){ w.Copies[h.Id]=n; float part=w.CopyGain(h)/w.HeroDamage(h); if(part<.008f) Check(false,$"a copy of {h.Id} x{n} at {atk} gives only {part*100:0.00}%"); } }
    Check(true,"a copy gives at least 0.8% everywhere");
    w=Grown(20000,("bulat",4)); var bul=Content.Hero("bulat"); float was=w.HeroDamage(bul),gain=w.CopyGain(bul); typeof(World).GetMethod("GainHero",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).Invoke(w,new object[]{"bulat",w.Pos}); Check(Math.Abs(w.HeroDamage(bul)-was-gain)<gain*.001f,"the promised gain is the real one");
    int crown=Content.EvolveAt(bul); w.Copies["bulat"]=crown-1; Check(w.CopyGain(bul)/w.HeroDamage(bul)>Content.CrownBoost*.9f,"the copy that crowns the hero counts the crown");
    w.Copies["bulat"]=0; Check(w.CopyGain(bul)==w.HeroDamage(bul,2)-w.HeroDamage(bul,1),"for a hero not owned it is the second copy");

    // Питомец, Титан и вещи меряются обычным ударом: медленный молот их не удваивает
    foreach(var h in Content.Heroes) Check(Math.Abs(w.Punch(h)/Content.UsualBlow-w.HeroDamage(h)/h.Cooldown)<w.HeroDamage(h)*.001f,"the usual blow is fair to "+h.Id);
    return fails;
  }
}
