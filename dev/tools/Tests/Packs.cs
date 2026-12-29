using System; using System.Collections.Generic; using System.IO; using System.Linq; using System.Threading.Tasks; using Ember.Core;

/// <summary>Стаи: честно ли игра говорит, что отряд готов к волкам или жукам. Отряд идёт от костра к намеченному врагу и дерётся со всеми, кто вступится.</summary>
static class Packs {
  static readonly System.Reflection.BindingFlags Own=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static Enemy Mark(World w,string id,out float ready){ var a=new object[]{id,0f}; var e=(Enemy)typeof(World).GetMethod("Mark",Own).Invoke(w,a); ready=(float)a[1]; return e; }
  /// Шансы без потолка в единицу, корнем: 1 — ровно столько, сколько игра считает достаточным
  static float Measure(World w,string id){ var e=Mark(w,id,out float r); if(e==null) return 0; var a=new object[]{e,0}; float odds=(float)typeof(World).GetMethod("PackOdds",Own).Invoke(w,a); int n=(int)a[1]; return (float)Math.Sqrt(odds/(n>1?Pace.PackNeed[e.Def.Land]*(e.Def.Hero!=null?Content.CampNeed:1):Content.FoeNeed)); }

  /// <summary>Отряд идёт к врагу дорогой игры и бьётся, пока тот не падёт. Возвращает, жив ли, самое малое здоровье и время.</summary>
  public static (bool won,float least,float time) Trial(World w,int seed,string id){
    var x=Ready.Copy(w,seed); int near=0; for(int i=0;i<x.Lit.Length;i++) if(x.Lit[i]&&Map.ZoneOf(x.Map.Hearths[i].Pos)<=x.OpenGates) near=i; Ready.Move(x,x.Map.Hearths[near].Pos+new V2(1.5f,1)); x.Hp=x.MaxHp;
    var foe=Mark(x,id,out _); var way=new Route(x.Map); var steps=new V2[40]; const float dt=1/30f; float t=0,least=1; float side=1,sideT=0,stuck=0; V2 last=x.Pos;
    while(t<150&&foe.Alive&&!x.Dead){ V2 dir=new V2(0,0); if(V2.Dist(foe.Pos,x.Pos)>foe.Def.Radius+1.2f){ dir=(foe.Pos-x.Pos).Norm; x.Aim(way,foe.Pos); if(way.Trace(x.Pos,steps,1f)>0) dir=(steps[0]-x.Pos).Norm; }
      stuck+=dt; if(stuck>.5f){ if(dir.Len>0&&V2.Dist(last,x.Pos)<.4f){ sideT=.7f; side=-side; } last=x.Pos; stuck=0; } if(sideT>0&&dir.Len>0){ sideT-=dt; dir=(dir*.35f+new V2(-dir.y,dir.x)*side).Norm; }
      x.Events.Clear(); x.Tick(dt,dir); t+=dt; least=Math.Min(least,x.Hp/x.MaxHp); }
    return (!foe.Alive&&!x.Dead,least,t); }

  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static int[] Mates(World w,Enemy e)=>(int[])typeof(World).GetMethod("Mates",Own).Invoke(w,new object[]{e});
  /// Сила отряда подгоняется ровно под нужное место полоски
  static void Fit(World b,string id,float mark){ var own=(float[])b.Bonus.Clone(); double lo=.1,hi=30; for(int i=0;i<30;i++){ double mid=Math.Sqrt(lo*hi); foreach(int s in new[]{0,1,2,3,4,5}) b.Bonus[s]=own[s]*(float)mid; if(Measure(b,id)<mark) lo=mid; else hi=mid; } }

  public static int All(){
    // ---------- Сила по глубине ----------
    var w=new World(1); var wild=w.Enemies.Where(e=>!e.Tower&&!e.Bare&&!e.Raid&&!e.Def.Static&&!e.Def.Boss&&e.Def.Damage>0&&e.Def.Gem==0&&e.Def.Kin==null&&e.Def.Vip==0&&e.Den<0).ToList();
    for(int circle=0;circle<3;circle++){ w.Circle=circle; Call(w,"Grow"); foreach(int land in new[]{0,1,2,3,4,5}){ var k=wild.Where(e=>e.Def.Land==land&&!e.Haunted&&!e.Wanted).Select(e=>(y:e.Home.y,k:e.MaxHp/Content.CircleHp(e.Def,circle))).OrderBy(q=>q.y).ToList(); float near=k.First().k,far=k.Last().k,mean=k.Average(q=>q.k);
      bool grows=true; for(int i=1;i<k.Count;i++) if(k[i].k<k[i-1].k-.09f) grows=false; // числа округлены, поэтому с запасом
      Check(land==0?Math.Abs(near-1)<.05f&&Math.Abs(far-1)<.05f:grows&&near<.9f&&near>=Pace.Near[land]-.05f&&far>1&&far<=Pace.Far[land]+.05f,$"circle {circle+1} land {land}: the first beast has ×{near:0.00} health, the last ×{far:0.00}, mean ×{mean:0.00}"); } }
    w.Circle=0; Call(w,"Grow"); Check(w.Enemies.Where(e=>!e.Tower&&!e.Bare&&!e.Raid&&!e.Haunted&&!e.Wanted&&(e.Def.Boss||e.Def.Static||e.Def.Gem>0||e.Def.Kin!=null||e.Den>=0)).All(e=>e.MaxHp==e.Def.Hp),"bosses, cages, guards, marked beasts and camps are as strong as in the table");
    foreach(var e in wild.Where(e=>e.Haunted==false&&e.Wanted==false&&e.Def.Land>0).Take(1)) { var x=Ready.Copy(w,3); var twin=x.Enemies[e.Index]; Check(twin.MaxHp==e.MaxHp&&twin.Damage==e.Damage,"the save brings the same beast back"); }

    // ---------- Карьер начинается с жуков ----------
    var fire=w.Map.Hearths[2].Pos; 
    var road=new Route(w.Map); var steps=new V2[400]; var first=w.Enemies.Where(e=>e.Def.Id=="beetle").OrderBy(e=>V2.Dist(e.Home,fire)).First(); road.Aim(fire+new V2(1.5f,1),first.Home,1,0); int got=road.Trace(fire+new V2(1.5f,1),steps,.5f); var woken=new HashSet<string>(); int eyes=0; for(int i=0;i<got;i++) foreach(var e in w.Enemies) if(e.Alive&&!e.Tower&&!e.Raid&&!e.Def.Boss&&e.Def.Damage>0&&e!=first&&e.Def.Id!="beetle"&&V2.Dist(e.Home,steps[i])<e.Def.Aggro&&woken.Add(e.Def.Id+e.Index)) eyes++;
    Check(got>5&&eyes<=2,$"on the way from the fire to the first beetle {eyes} other enemies wake: {string.Join(" ",woken)}");
    foreach(var p in Story.Places) if(p.Name==Lang.T("Жучий отвал")||p.Name==Lang.T("Застава стрелков")){ string who=p.Name==Lang.T("Жучий отвал")?"beetle":"imp_archer"; Check(w.Enemies.Count(e=>e.Def.Id==who&&V2.Dist(e.Home,p.At)<p.R+1.5f)>=3,$"«{p.Name}» is named after those who live there"); }

    // ---------- Кто вступится ----------
    var wolves=w.Enemies.Where(e=>e.Def.Id=="wolf").ToList(); Check(wolves.All(e=>Mates(w,e).All(i=>w.Enemies[i].Def.Kin!="wolf")),"the marked wolf does not stand among the first wolves"); Check(wolves.Any(e=>Mates(w,e).Length>0),"wolves live in packs");
    foreach(var e in w.Enemies.Where(e=>!e.Tower&&!e.Bare&&!e.Raid&&!e.Def.Static&&!e.Def.Boss)){ var near=Mates(w,e); if(near.Contains(e.Index)||near.Distinct().Count()!=near.Length) Check(false,$"{e.Def.Id} {e.Index} is its own mate or counted twice"); foreach(int d in near.Select(i=>w.Enemies[i].Den).Where(d=>d>=0).Distinct()) if(w.Map.Dens[d].Men.Any(i=>i!=e.Index&&!near.Contains(i))) Check(false,$"only a part of the camp stands up for {e.Def.Id} {e.Index}"); } Check(true,"a camp stands up as a whole");

    // ---------- Полоска не обманывает ----------
    var lines=File.ReadAllLines(Path.Combine(AppContext.BaseDirectory,"packs.txt")); var said=new (bool ok,string text)[lines.Length*2];
    Parallel.For(0,said.Length,new ParallelOptions{MaxDegreeOfParallelism=4},n=>{ string line=lines[n/2]; int cut=line.IndexOf(' '); string id=line[..cut]; var b=new World(1); if(!b.Load(line[(cut+1)..],1000)) throw new Exception("не загрузилось"); b.SetDay(b.Day); Array.Clear(b.Blessed);
      b.Heard=b.Quest; if(n%2==0){ var mark=Mark(b,id,out float ready); b.Tick(1/30f,new V2(0,0)); for(int i=0;i<20;i++) b.Tick(1/30f,new V2(0,0)); bool shown=b.QuestGoal(out var at); mark=Mark(b,id,out ready); said[n]=(b.Preparing&&shown&&(b.Errand!=null||V2.Dist(at,mark.Pos)<Content.PreyNear*2),$"{id}: ready {b.Ready:0.00}, now {(b.Errand==null?"to the target":b.Errand.Text)}"); return; }
      Fit(b,id,1.02f); int won=0; float least=0; for(int k=0;k<6;k++){ var r=Trial(b,k*7+1,id); if(r.won) won++; least+=r.least/6; } said[n]=(won>=4,$"{id}: a full bar wins {won} of 6 on foot from the fire, least health {least*100:0}%"); });
    foreach(var s in said) Check(s.ok,s.text);

    // Стрелка ведёт к посильной стае, а не к ближней
    w=new World(1); if(!w.Load(lines[0][(lines[0].IndexOf(' ')+1)..],1000)) throw new Exception("не загрузилось"); w.Heard=w.Quest; Fit(w,"wolf",1.02f); for(int i=0;i<40;i++){ w.Hp=w.MaxHp; w.Tick(1/30f,new V2(0,0)); } var prey=Mark(w,"wolf",out float full); Check(full>=1&&w.Preparing&&w.Errand==null&&w.QuestGoal(out var aim)&&V2.Dist(aim,prey.Home)<Content.PreyNear+3,"the arrow leads to the pack the squad can beat");
    foreach(var target in Content.Quests.Where(q=>q.Kind==QuestKind.KillId&&!Content.Enemy(q.Target).Boss&&Content.Enemy(q.Target).Damage>0).Select(q=>q.Target).Distinct()) Check(Content.Paths.ContainsKey(target)||Content.Enemy(target).Static,$"there is something to do before {target}");
    // Лагерь вокруг клетки: уступив его людям, отряд снова готовится
    { string line=lines.First(l=>l.StartsWith("cage_yara ")); w=new World(1); w.Load(line[10..],1000); w.SetDay(w.Day); w.Heard=w.Quest; Fit(w,"cage_yara",1.02f); for(int i=0;i<40;i++){ w.Hp=w.MaxHp; w.Tick(1/30f,new V2(0,0)); } var cage=Mark(w,"cage_yara",out float can); var camp=w.CampOf(cage); Check(can>=1&&w.Errand==null&&w.QuestGoal(out var there)&&V2.Dist(there,cage.Home)<1,"a ready squad is led to the cage"); Check(camp!=null&&camp.Men.Count==5,"the cage stands inside the goblin camp");
      var man=w.Enemies[camp.Men[0]]; bool back=(bool)typeof(World).GetMethod("Setback",Own).Invoke(w,new object[]{man}); Check(back&&w.Ready<1&&w.Errand!=null,"a lost fight with the camp sends the squad to prepare again"); foreach(int i in camp.Men){ w.Enemies[i].Alive=false; w.Enemies[i].RespawnLeft=60; } for(int i=0;i<40;i++) w.Tick(1/30f,new V2(0,0)); Check(w.Ready>=1&&w.Errand==null,"an empty camp needs no preparing"); }
    Console.WriteLine(fails==0?"ALL OK":"FAILED "+fails); return fails;
  }
  static void Call(World w,string name,params object[] a)=>typeof(World).GetMethod(name,Own).Invoke(w,a);

  /// <summary>Дорога новичка от точки к точке: точками, для рисунка поверх карты.</summary>
  public static void Road(float x,float y,float tx,float ty,bool shy){ var w=new World(1); for(int i=0;i<2;i++) w.Lit[i]=true; for(float t=0;t<1;t+=1/30f) w.Tick(1/30f,new V2(0,0)); Ready.Move(w,new V2(x,y)); if(!shy) typeof(World).GetField("feared",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).SetValue(w,0); var r=new Route(w.Map); w.Aim(r,new V2(tx,ty)); var pts=new V2[400]; int n=r.Trace(w.Pos,pts,.5f,900); Console.WriteLine(string.Join(" ",pts.Take(n).Select(p=>$"{p.x:0.00},{p.y:0.00}"))); }

  /// <summary>Кого стерегут лагеря: звери и дороги у самых ворот. Печатает зверей, чей дом виден людям лагеря.</summary>
  public static void Doors(){ var w=new World(1); foreach(var b in w.Enemies.Where(b=>b.Def.Boss&&!b.Tower&&!b.Bare)) Console.WriteLine($"{b.Def.Id} {b.Home.x:0.0},{b.Home.y:0.0} взгляд {b.Def.Aggro}: "+string.Join(" ",w.Enemies.Where(e=>e!=b&&!e.Tower&&!e.Raid&&!e.Bare&&V2.Dist(e.Home,b.Home)<b.Def.Aggro+5).OrderBy(e=>V2.Dist(e.Home,b.Home)).Select(e=>$"{e.Def.Id}+{V2.Dist(e.Home,b.Home)-b.Def.Aggro:0.0}"))); foreach(var d in w.Map.Dens){ Console.WriteLine($"{d.Def.Name} {d.Def.At.x:0.0},{d.Def.At.y:0.0} ворота {d.Gate.x:0.0},{d.Gate.y:0.0} люди {string.Join(" ",d.Men.Select(i=>w.Enemies[i]).Select(e=>$"{e.Def.Id}@{e.Home.x:0.0},{e.Home.y:0.0}/{e.Def.Aggro}"))}");
    foreach(var e in w.Enemies.Where(e=>!e.Tower&&!e.Raid&&!e.Bare&&e.Den<0&&!d.Has(e.Home))){ float near=d.Men.Select(i=>w.Enemies[i]).Min(m=>V2.Dist(m.Home,e.Home)-m.Def.Aggro); if(near<3.5f) Console.WriteLine($"    {e.Def.Id} {e.Home.x:0.0},{e.Home.y:0.0} до взгляда {near:0.0}"); } } }

  /// <summary>Таблица: клетки заданий посреди лагерей. Отряд идёт к клетке сразу, как получил задание (бот с QUESTS=папка).</summary>
  public static void Cages(string dir){
    foreach(var f in Directory.GetFiles(dir,"*.txt").OrderBy(f=>f)){ var b=new World(1); b.Load(File.ReadAllText(f),1000); b.SetDay(b.Day); var q=b.CurrentQuest; if(q==null||q.Kind!=QuestKind.KillId||!q.Target.StartsWith("cage")) continue;
      var cage=b.Enemies.First(e=>e.Def.Id==q.Target); int den=b.Map.Dens.FindIndex(d=>d.Has(cage.Home)); var men=den<0?new List<Enemy>():b.Map.Dens[den].Men.Select(i=>b.Enemies[i]).ToList(); int alive=men.Count(e=>e.Alive);
      float odds=0; if(alive>0){ var a=new object[]{men.First(e=>e.Alive),0}; odds=(float)typeof(World).GetMethod("PackOdds",Own).Invoke(b,a); }
      var r=new (bool won,float least,float time)[6]; Parallel.For(0,6,new ParallelOptions{MaxDegreeOfParallelism=4},k=>r[k]=Trial(b,k*7+1,q.Target));
      Console.WriteLine($"{Path.GetFileNameWithoutExtension(f)} {q.Target,-11} {(den<0?"без лагеря":b.Map.Dens[den].Def.Name),-22} людей {alive} шансы {odds:0.0} готов {(alive==0?9:Math.Sqrt(odds/Pace.PackNeed[cage.Def.Land])):0.00} hp {b.MaxHp:0}: освободил {r.Count(x=>x.won)}/6 низ {r.Average(x=>x.least)*100:0}% {r.Average(x=>x.time):0}с"); }
  }

  /// <summary>Таблица: сохранения в начале заданий (бот с QUESTS=папка) при разной готовности.</summary>
  public static void Table(string dir,string id){
    foreach(var f in Directory.GetFiles(dir,"*.txt").OrderBy(f=>f)){ var b=new World(1); b.Load(File.ReadAllText(f),1000); b.SetDay(b.Day); if(b.CurrentQuest?.Target!=id) continue; var own=(float[])b.Bonus.Clone(); string line=$"{Path.GetFileNameWithoutExtension(f)} сейчас {Measure(b,id):0.00}";
      foreach(float mark in (Environment.GetEnvironmentVariable("MARKS")??"0.8 1 1.2 1.5").Split(" ").Select(x=>float.Parse(x,System.Globalization.CultureInfo.InvariantCulture))){ double lo=.1,hi=30; for(int i=0;i<30;i++){ double mid=Math.Sqrt(lo*hi); foreach(int s in new[]{0,1,2,3,4,5}) b.Bonus[s]=own[s]*(float)mid; if(Measure(b,id)<mark) lo=mid; else hi=mid; }
        var r=new (bool won,float least,float time)[6]; Parallel.For(0,6,new ParallelOptions{MaxDegreeOfParallelism=4},k=>r[k]=Trial(b,k*7+1,id)); line+=$" | {mark:0.0} (×{lo:0.0}, hp {b.MaxHp:0}): побед {r.Count(q=>q.won)}/6 низ {r.Average(q=>q.least)*100:0}% {r.Average(q=>q.time):0}с"; }
      Console.WriteLine(line); }
  }
}
