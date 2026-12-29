using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Подготовка к боссу: шаги задания, награды, сохранение и честность полоски готовности.</summary>
static class Ready {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly System.Reflection.BindingFlags Own=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static void Call(World w,string name,params object[] a)=>typeof(World).GetMethod(name,Own).Invoke(w,a);
  public static void Move(World w,V2 to)=>Call(w,"Gather",to);
  public static World Copy(World w,int seed){ var x=new World(seed); if(!x.Load(w.Save(1000),1000)) throw new Exception("не загрузилось"); x.SetDay(w.Day); return x; }

  /// <summary>Отряд подходит к врагу здоровым и дерётся до конца. Возвращает долю здоровья врага, которая осталась (0 — победа).</summary>
  public static float Trial(World w,int seed,string id,bool dodge,out float time)=>Trial(w,seed,id,dodge,out time,out _);
  public static float Trial(World w,int seed,string id,bool dodge,out float time,out float least){ least=1;
    var x=Copy(w,seed); var foe=x.Enemies.First(e=>e.Def.Id==id&&!e.Tower); Move(x,foe.Home+new V2(0,-6)); x.Hp=x.MaxHp; const float dt=1/30f; time=0;
    while(time<240&&foe.Alive&&!x.Dead){ x.Events.Clear(); x.Tick(dt,Bot.Fight(x,dodge,foe)); time+=dt; least=Math.Min(least,x.Hp/x.MaxHp); }
    return foe.Alive?foe.Hp/foe.MaxHp:0; }

  static readonly V2 Still=new V2(0,0);
  static List<GameEvent> Wait(World w,float seconds=0.5f){ var all=new List<GameEvent>(); for(float t=0;t<seconds;t+=1/30f){ w.Events.Clear(); w.Tick(1/30f,Still); all.AddRange(w.Events); } return all; }
  static int QuestOf(string target)=>Array.FindIndex(Content.Quests,q=>q.Target==target&&q.Kind==QuestKind.KillId);
  /// <summary>Мир перед боем с target: ворота открыты, разговор позади, отряд стоит у костра этой земли.</summary>
  static World Before(string target,int seed=1){ var w=new World(seed); w.SetDay(20); int land=Content.Enemy(target).Land; w.OpenGates=land; for(int i=0;i<=land+1&&i<w.Lit.Length;i++) w.Lit[i]=true;
    foreach(var b in Content.Enemies.Where(e=>e.Boss&&e.Land<land)){ w.Beaten[b.Id]=1; w.Since[b.Id]=1; } w.Quest=QuestOf(target); w.Heard=w.Quest; Move(w,w.Map.Hearths[Math.Min(land+1,w.Lit.Length-1)].Pos); return w; }
  static void Power(World w,float k){ w.Bonus[(int)Stat.Hp]=1000*k; for(int i=2;i<5;i++) w.Bonus[i]=150*k; w.Hp=w.MaxHp; }
  static void Slay(World w,Enemy e)=>Call(w,"Kill",e);
  static string Say(World w)=>w.Errand==null?"нет шага":$"{w.Errand.Text} {w.ErrandCount}/{w.Errand.Count}";

  /// <summary>Подробная примерка одного босса по файлу сохранений: шансы, исход, здоровье отряда и чем его ранили.</summary>
  public static void Row(string file,string id){ foreach(var line in System.IO.File.ReadAllLines(file).Where(l=>l.StartsWith(id+" "))) foreach(float mark in new[]{.8f,1f,1.15f,1.3f,1.5f,1.8f}){ var b=Scaled(line,mark,out var foe); string said="";
      for(int s=1;s<=3;s++){ var x=Copy(b,s*7); var f=x.Enemies.First(e=>e.Def.Id==id&&!e.Tower); Move(x,f.Home+new V2(0,-6)); x.Hp=x.MaxHp; float t=0, least=1; var hurt=new Dictionary<string,float>(); while(t<240&&f.Alive&&!x.Dead){ x.Events.Clear(); x.Tick(1/30f,Bot.Fight(x,Environment.GetEnvironmentVariable("STAND")!="1",f)); t+=1/30f; least=Math.Min(least,x.Hp/x.MaxHp); foreach(var e in x.Events) if(e.Type==Ev.PlayerHit){ string by=(e.Enemy?.Def.Id??"-")+"/"+e.Damage; hurt[by]=hurt.GetValueOrDefault(by)+e.Value/x.MaxHp; } } said+=$" | {(f.Alive?$"проиграл {f.Hp/f.MaxHp:0.00}":"ПОБЕДА")} {t:0}с низ {least:0.00} {string.Join(" ",hurt.OrderByDescending(h=>h.Value).Take(3).Select(h=>$"{h.Key} {h.Value:0.0}"))}"; }
      Console.WriteLine($"{mark*100:0}% шансы {b.Odds(foe):0.000} hp {b.MaxHp:0} лечение {b.Regen:0} броня {b.Armor(DamageType.Melee):0}/{b.Armor(DamageType.Magic):0} {string.Join("+",b.Team)}{said}"); } }

  /// <summary>Мир из сохранения, где сила подогнана ровно под нужное место полоски.</summary>
  static World Scaled(string line,float mark,out Enemy foe){ int cut=line.IndexOf(' '); string id=line[..cut]; var b=new World(1); if(!b.Load(line[(cut+1)..],1000)) throw new Exception("не загрузилось"); b.SetDay(b.Day); Array.Clear(b.Blessed); foe=b.Enemies.First(e=>e.Def.Id==id); var own=(float[])b.Bonus.Clone(); double lo=.02,hi=50;
    for(int i=0;i<40;i++){ double mid=Math.Sqrt(lo*hi); foreach(int s in new[]{0,1,2,3,4,5}) b.Bonus[s]=own[s]*(float)mid; if(Math.Sqrt(b.Odds(foe)/Content.NeedFor(foe.Def))<mark) lo=mid; else hi=mid; } return b; }

  public static int Run(){
    // ---------- Список шагов ----------
    var m=new World(1); foreach(var (target,path) in Content.Paths){ int land=Content.Enemy(target).Land; var bad=new List<string>(); if(path.Length>30) bad.Add("слишком длинный");
      foreach(var s in path){ if(s.Kind==StepKind.Hunt){ int n=m.Enemies.Count(e=>(e.Def.Kin??e.Def.Id)==s.Target&&!e.Tower&&e.Def.Vip==0); if(n<s.Count||Content.Enemy(s.Target).Land>land) bad.Add($"{s.Target} ×{n} из {s.Count}"); }
        if(s.Kind==StepKind.Shrine&&Map.ZoneOf(Content.Shrines[int.Parse(s.Target)].At)>land) bad.Add("святыня дальше ворот"); if(s.Kind==StepKind.Rout&&!m.Map.Dens.Any(d=>d.Land==land)) bad.Add("нет лагеря"); }
      Check(bad.Count==0,$"path to {target}: {path.Length} steps"+(bad.Count>0?" "+string.Join(", ",bad):"")); }
    Check(Content.Enemies.Where(e=>e.Boss).All(b=>Content.Paths.ContainsKey(b.Id)),"every boss has a path");

    // ---------- Когда шаги есть ----------
    var w=new World(1); w.SetDay(20); Wait(w); Check(!w.Preparing&&w.Errand==null&&w.Ready==1,"nothing to prepare for on the first quest");
    w=Before("bear"); w.Heard=w.Quest-1; if(w.Waiting!=null){ Wait(w); Check(!w.Preparing,"first the talk, then the steps"); }
    w=Before("bear"); Wait(w); Check(w.Preparing&&w.Ready<1&&w.Errand!=null,$"before the bear: {Say(w)}, ready {w.Ready:0.00}");
    Check(w.QuestGoal(out var to)&&w.Enemies.Any(e=>e.Def.Id==w.Errand.Target&&V2.Dist(e.Pos,to)<.01f),"the arrow leads to the step, not to the boss");

    // ---------- Готовый отряд уступил ----------
    foreach(string id in new[]{"bear","golem","frost","king","dragon","necro"}){ var b=Before(id); float k=.01f; while(true){ Power(b,k); Wait(b,1); if(b.Ready>=1||k>4000) break; k*=1.15f; } var lord=b.Enemies.First(e=>e.Def.Id==id&&!e.Tower); Check(b.Ready>=1&&b.Errand==null&&b.Setbacks==0,$"{id}: ready at ×{k:0}");
      Move(b,lord.Home+new V2(0,-20)); lord.Hp=lord.MaxHp*.5f; lord.SinceHurt=0; lord.Angry=false; Wait(b,7); Check(lord.Hp==lord.MaxHp*.5f,$"{id} does not heal for the first seconds, one can step back"); var heard=Wait(b,9); Check(lord.Hp==lord.MaxHp,$"{id} is whole again after a quarter of a minute");
      Check(heard.Count(e=>e.Type==Ev.TeamShaken&&e.Enemy==lord)==1&&b.Setbacks==1&&b.Ready<1&&b.Ready>.8f&&b.Errand!=null,$"{id} healed its wounds: the bar steps back to {b.Ready:0.00} and there is something to do: {Say(b)}");
      var c=Copy(b,1); Wait(c); float same=Math.Min(1,(float)Math.Sqrt(c.Odds(c.Enemies[lord.Index])/Content.NeedFor(lord.Def)/Content.SetbackStep)); Check(c.Setbacks==1&&Math.Abs(c.Ready-same)<.02f,$"the save remembers it: {c.Setbacks}, {c.Ready:0.00} as counted {same:0.00}");
      Power(b,k*1.3f); foreach(var e in b.Enemies) if(!e.Def.Boss&&!e.Raid&&!e.Tower&&!e.Bare) e.Alive=true; Check(Wait(b,1).Any(e=>e.Type==Ev.TeamReady)&&b.Errand==null,"a stronger party is ready again"); if(id!="necro"){ Slay(b,lord); Wait(b); Check(b.Setbacks==0,"the next quest starts anew"); } }
    { var b=Before("golem"); Power(b,.02f); Wait(b,1); var lord=b.Enemies.First(e=>e.Def.Id=="golem"&&!e.Tower); Move(b,lord.Home+new V2(0,-20)); lord.Hp=lord.MaxHp*.5f; lord.SinceHurt=0; Wait(b,16); Check(b.Setbacks==0&&b.Ready<1,"a party that was not ready loses nothing"); }
    // ---------- Звери этой земли кончились ----------
    { var b=Before("golem"); Power(b,.3f); foreach(var e in b.Enemies.Where(e=>e.Def.Land==1&&!e.Def.Boss)){ e.Alive=false; e.Revived=e.Def.PerDay; } Array.Clear(b.Blessed); var seen=new HashSet<string>(); for(int i=0;i<900&&b.Errand!=Content.PastHunt;i++){ Wait(b,1); seen.Add(Say(b)); } Check(b.Errand==Content.PastHunt&&b.QuestGoal(out var there)&&Map.ZoneOf(there)==0,$"the hunt moves to the land behind: {string.Join(", ",seen)}");
      var prey=b.Enemies.First(e=>e.Alive&&e.Def.Id=="wolf"); Check(b.Wanted(prey),"a wolf counts there"); Slay(b,prey); Wait(b,.1f); Check(b.ErrandCount==1,"counted"); var c=Copy(b,1); Check(c.Errand==Content.PastHunt&&c.ErrandCount==1,"the save keeps it"); }
    // ---------- Мимо чужого босса дорога идёт стороной ----------
    { var b=Before("stoker"); var lord=b.Enemies.First(e=>e.Def.Id=="dragon"&&!e.Tower); var road=new Route(b.Map); var pts=new V2[400]; int bad=0, all=0; float worst=99; foreach(var e in b.Enemies.Where(e=>e.Def.Land==4&&!e.Tower&&!e.Bare&&!e.Raid&&!e.Def.Boss&&V2.Dist(e.Home,lord.Home)>lord.Def.Aggro+2)){ b.Aim(road,e.Home); int n=road.Trace(b.Pos,pts,.5f,900); float near=99; for(int i=0;i<n;i++) near=Math.Min(near,V2.Dist(pts[i],lord.Home)); all++; if(near<lord.Def.Aggro) bad++; worst=Math.Min(worst,near); if(n==0) bad++; }
      Check(all>20&&bad==0,$"{all} roads on the mountain pass the dragon no closer than {worst:0.0} m"); b.Aim(road,lord.Home); Check(road.Trace(b.Pos,pts,.5f,900)>10,"and the road to the dragon itself is there"); }

    // ---------- Удар босса по отмеченному месту ----------
    { var b=Before("bear"); Power(b,.3f); b.Heard=b.Quest; var bear=b.Enemies.First(e=>e.Def.Id=="bear"&&!e.Tower); Move(b,bear.Home+new V2(0,-3)); Wait(b,.2f); int told=0, hits=0;
      bool Blow(bool flee){ bool warned=false; for(float t=0;t<14;t+=1/30f){ b.Hp=b.MaxHp; b.Events.Clear(); b.Tick(1/30f,flee&&bear.SlamWarn>0?(b.WayOut(bear)-b.Pos).Norm:Still); warned|=bear.SlamWarn>0; foreach(var e in b.Events) if(e.Type==Ev.Dodged) told++; else if(e.Type==Ev.PlayerHit&&e.Crit) hits++; if(b.Events.Any(e=>e.Type==Ev.Slam)) return warned; } return false; }
      Check(Blow(true)&&told==1&&hits==0,"the squad that walks out of the red circle is not hurt and is told so"); Check(Blow(false)&&told==1&&hits==1,"the squad that stays is hit, no praise");
      Blow(false); b.Hp=1; for(float t=0;t<9&&!b.Dead;t+=1/30f){ b.Events.Clear(); b.Hp=Math.Min(b.Hp,1); b.Tick(1/30f,Still); } Check(b.Dead&&b.Slayer==bear&&b.SlayerBlows>=2,$"after the defeat the window knows how many heavy hits were taken: {b.SlayerBlows}");
      int free=0, all=0; foreach(var lord in b.Enemies.Where(e=>e.Def.Boss&&!e.Tower&&!e.Bare)) foreach(float a in new[]{0f,1.6f,3.1f,4.7f}){ var field=new World(3); field.OpenGates=9; Move(field,lord.Home+new V2((float)Math.Cos(a),(float)Math.Sin(a))*3); var foe=field.Enemies[lord.Index]; foe.SlamAt=field.Pos; var end=field.WayOut(foe); all++; if(V2.Dist(end,field.Pos)>World.SlamRadius&&V2.Dist(field.Map.Resolve(end,.4f,9,9),end)<.1f) free++; } Check(all==24&&free==all,$"there is a way out of the circle in every arena, {free} of {all}"); }

    // ---------- Мимо лагеря, который не по силам, тоже стороной ----------
    { var b=Before("wolf"); Wait(b,1); var camp=b.Map.Dens[0]; var men=camp.Men.Select(i=>b.Enemies[i]).ToList(); var road=new Route(b.Map); var pts=new V2[400];
      float Near(V2 from,V2 to){ Move(b,from); b.Aim(road,to); int n=road.Trace(b.Pos,pts,.5f,900); float near=99; for(int i=0;i<n;i++) foreach(var g in men) near=Math.Min(near,V2.Dist(pts[i],g.Home)-g.Def.Aggro); return n==0?-99:near; }
      V2 fire=b.Map.Hearths[1].Pos+new V2(1.5f,1); var wolves=b.Enemies.Where(e=>e.Def.Id=="wolf"&&!e.Tower&&!e.Bare&&!e.Raid).ToList(); float worst=99; int all=0; foreach(var a in wolves.Select(e=>e.Home).Append(fire)) foreach(var z in wolves) if(V2.Dist(a,z.Home)>2){ all++; worst=Math.Min(worst,Near(a,z.Home)); }
      Check(all>40&&worst>0,$"{all} roads between the wolves pass the camp {worst:0.0} m out of its sight");
      Check(Near(fire,camp.Def.At-camp.Out*1.3f)<-2,"and the road into the camp itself is there");
      Power(b,60); Wait(b,1); float bold=Near(new V2(-9.3f,31.6f),new V2(-19.4f,15.1f)); foreach(var man in men){ man.Alive=false; man.RespawnLeft=600; } Wait(b,1); Check(bold>-99&&Math.Abs(Near(new V2(-9.3f,31.6f),new V2(-19.4f,15.1f))-bold)<.01f,"a strong party takes the short road, as past an empty camp");
      var lone=Before("wolf"); Wait(lone,1); var bear=lone.Enemies.First(e=>e.Def.Id=="bear"&&!e.Tower); Move(lone,new V2(4,20)); lone.QuestGoal(out var prey); Check(V2.Dist(prey,bear.Home)>bear.Def.Aggro+4,$"the arrow starts with the wolves away from the bear, {V2.Dist(prey,bear.Home):0.0} m"); }

    // ---------- Счёт и награда ----------
    var step=w.Errand; int gems=w.Crystals; float hp=w.Bonus[0]; Slay(w,w.Enemies.First(e=>e.Alive&&e.Def.Id=="rabbit")); Wait(w,.1f); Check(w.ErrandCount==0,"another beast does not count");
    hp=w.Bonus[0]; float each=w.Enemies.First(e=>e.Def.Id==step.Target).Amount; for(int i=0;i<step.Count-1;i++) Slay(w,w.Enemies.First(e=>e.Alive&&e.Def.Id==step.Target)); w.Events.Clear(); Check(w.ErrandCount==step.Count-1&&w.Errand==step,$"counted: {Say(w)}");
    var x=Copy(w,1); Check(x.Errand==step&&x.ErrandCount==step.Count-1,$"the save keeps the step: {Say(x)}");
    Slay(w,w.Enemies.First(e=>e.Alive&&e.Def.Id==step.Target)); var got=Wait(w); Check(got.Count(e=>e.Type==Ev.StepDone)==1&&w.Crystals==gems+Content.StepCrystals,$"done once, +{w.Crystals-gems} crystals");
    float gift=w.Bonus[0]-hp-each*step.Count; Check(Math.Abs(gift-each*step.Count*Content.StepGift[0])<1.01f,$"the gift: +{gift} over {each*step.Count} from the beasts"); Check(w.Errand!=null&&w.Errand!=step&&w.ErrandCount==0,$"the next one: {Say(w)}");
    x=Copy(w,1); int had=x.Crystals; Wait(x,1); Check(x.Crystals==had&&x.Errand==w.Errand,"no second reward after loading");
    int back=w.Enemies.Sum(e=>e.Revived); Check(back==0,"steps give no extra returns of beasts");
    w=Before("frost"); foreach(float k in new[]{3f,5f,8f,12f,18f}){ w=Before("frost"); Power(w,k); foreach(var e in w.Enemies.Where(e=>e.Def.Kin=="ram")) e.Alive=true; Wait(w); if(w.Errand?.Target=="ram") break; } if(w.Errand?.Target=="ram"){ Slay(w,w.Enemies.First(e=>e.Def.Kin=="ram")); Check(w.ErrandCount==1,"a marked ram is a ram too"); } else Check(false,"expected rams, got "+Say(w));

    // ---------- Другие дела ----------
    void Until(World v,StepKind kind){ for(int i=0;i<60&&(v.Errand==null||v.Errand.Kind!=kind);i++){ typeof(World).GetField("errandIdle",Own).SetValue(v,1e6f); Wait(v,.5f); v.Hp=v.MaxHp; if(v.Errand!=null&&v.Ready>=1) break; } }
    w=Before("golem"); Power(w,1.2f); Until(w,StepKind.Shrine); if(w.Errand?.Kind==StepKind.Shrine){ int i=int.Parse(w.Errand.Target); Move(w,Content.Shrines[i].Front); got=Wait(w); Check(got.Any(e=>e.Type==Ev.StepDone),"a shrine: "+Content.Shrines[i].Place); } else Check(false,"no shrine step: "+Say(w));
    foreach(float k in new[]{1.8f,2.4f,3f,3.6f,4.2f}){ w=Before("golem"); Power(w,k); Until(w,StepKind.Rout); if(w.Errand?.Kind==StepKind.Rout) break; } if(w.Errand?.Kind==StepKind.Rout){ int d=w.ErrandDen; Check(d>=0&&w.Map.Dens[d].Land==1,"a camp of this land: "+w.Map.Dens[d].Def.Name); Move(w,w.Map.Dens[d].Def.At+new V2(0,-14)); Wait(w,.1f); foreach(int i in w.Map.Dens[d].Men) if(w.Enemies[i].Alive) Slay(w,w.Enemies[i]); got=Wait(w); Check(got.Any(e=>e.Type==Ev.StepDone),"the camp fell, the step is done"); } else Check(false,"no camp step: "+Say(w));
    w=Before("golem"); Power(w,1.2f); Until(w,StepKind.Mark); if(w.Errand?.Kind==StepKind.Mark){ Slay(w,w.Enemies.First(e=>e.Alive&&e.Def.Kin!=null&&Map.ZoneOf(e.Home)<=1)); got=Wait(w); Check(got.Any(e=>e.Type==Ev.StepDone),"a marked beast"); } else Check(false,"no marked step: "+Say(w));

    // ---------- Терпение и конец дня ----------
    w=Before("bear"); Wait(w); step=w.Errand; gems=w.Crystals; got=Wait(w,Content.StepPatience+2); Check(w.Errand!=step&&got.All(e=>e.Type!=Ev.StepDone)&&w.Crystals==gems,$"a step nobody does gives way with no reward: {Say(w)}");
    w=Before("bear"); Wait(w); step=w.Errand; foreach(var e in w.Enemies.Where(e=>e.Def.Id==step.Target)){ e.Alive=false; e.Revived=e.Def.PerDay; } Wait(w); Check(w.Errand!=step,$"no sheep left today: {Say(w)}");
    foreach(var e in w.Enemies.Where(e=>!e.Def.Boss)){ e.Alive=false; e.Revived=e.Def.PerDay; } for(int i=0;i<w.DenDay.Length;i++) w.DenDay[i]=w.Day; Move(w,Content.Shrines[0].Front); Wait(w,1); Check(w.Errand==null&&w.Preparing&&w.QuestGoal(out to)&&V2.Dist(to,w.Enemies.First(e=>e.Def.Id=="bear").Pos)<1,"nothing left today: only the boss");

    // ---------- Готовность ----------
    w=Before("frost"); Power(w,3); got=Wait(w,1); float low=w.Ready; Power(w,60); got=Wait(w,1); Check(low<1&&w.Ready>=1&&w.Errand==null&&got.Count(e=>e.Type==Ev.TeamReady)==1,$"ready {low:0.00} → {w.Ready:0.00}, said once"); got=Wait(w,3); Check(got.All(e=>e.Type!=Ev.TeamReady),"and not again");
    { var y=Before("golem"); Power(y,1); Wait(y); foreach(var e in y.Enemies.Where(e=>!e.Def.Boss)){ e.Alive=false; e.Revived=e.Def.PerDay; } for(int i=0;i<y.DenDay.Length;i++) y.DenDay[i]=y.Day; for(int i=0;i<2;i++) Move(y,Content.Shrines[i].Front); Wait(y,1); y.Bonus[0]=1e6f; y.Bonus[2]=1e5f; Check(Wait(y,1).Any(e=>e.Type==Ev.TeamReady),"ready is said even when no step was running"); }
    Check(w.QuestGoal(out to)&&V2.Dist(to,w.Enemies.First(e=>e.Def.Id=="frost").Pos)<.01f,"now the arrow leads to the boss"); x=Copy(w,1); got=Wait(x,1); Check(got.All(e=>e.Type!=Ev.TeamReady),"loading does not say it again"); Power(w,3); Wait(w,1); Check(w.Errand!=null,"a weak team gets steps again");
    w=Before("king"); float was=0; bool grows=true; foreach(float k in new[]{1f,3,10,30,100,300}){ Power(w,k); Wait(w); grows&=w.Ready>=was; was=w.Ready; } Check(grows&&was==1,"the bar only grows with strength");
    w=Before("frost"); Power(w,8); float plain=w.Odds(w.Enemies.First(e=>e.Def.Id=="frost")); w.Bonus[1]=1e5f; float healed=w.Odds(w.Enemies.First(e=>e.Def.Id=="frost")); Check(healed>plain&&healed<plain*5.1f,$"healing helps but does not make immortal: {plain:0.000} → {healed:0.000}");

    // ---------- Сохранения ----------
    w=Before("golem"); Wait(w); string save=w.Save(1000); string old=string.Join(";",save.Split(';').Where(p=>!p.StartsWith("step="))); x=new World(1); Check(x.Load(old,1000),"a save without steps loads"); x.SetDay(20); Wait(x); Check(x.Preparing&&x.Errand!=null&&x.Quest==w.Quest,"and starts from the first step: "+Say(x));
    x=new World(1); Check(x.Load(old+";step=999,7,3,2,1",1000)&&x.Errand==null,"steps of another quest are forgotten"); x=new World(1); Check(x.Load(old+$";step={w.Quest},0,28,2,0",1000)&&x.Errand==null,"a step that is no longer in the list is forgotten");
    w=Before("golem"); w.Circle=1; w.Quest=Array.FindIndex(Content.CircleQuests,q=>q.Target=="golem"); w.Heard=w.Quest; Wait(w); Check(w.Preparing&&w.Errand!=null&&w.Ready<1,$"the second circle has steps too: {Say(w)}");

    // ---------- Полоска не врёт ----------
    // Сохранения бота перед боссами: силу подгоняем так, чтобы полоска стояла ровно на нужном месте, и дерёмся по-настоящему
    var lines=System.IO.File.ReadAllLines(System.IO.Path.Combine(AppContext.BaseDirectory,"ready.txt")); var said=new string[lines.Length]; var fair=new bool[lines.Length];
    System.Threading.Tasks.Parallel.For(0,lines.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=4},n=>{ string id=lines[n][..lines[n].IndexOf(' ')]; float spare=1, mean=0; int stood=0; var wins=new int[3]; float[] marks={.55f,.8f,1f};
      for(int k=0;k<3;k++){ var b=Scaled(lines[n],marks[k],out _); for(int s=1;s<=(k==2?8:3);s++) { if(Trial(b,s*7,id,true,out _,out float least)==0&&s<=3) wins[k]++; if(k==2){ spare=Math.Min(spare,least); mean+=least/8; if(s<=3&&Trial(b,s*7,id,false,out _)==0) stood++; } } }
      fair[n]=wins[2]==3&&stood==3&&mean>=.4f&&spare>=.2f&&wins[0]<=1&&wins[0]<=wins[1]; said[n]=$"{id}: 55% — {wins[0]} из 3, 80% — {wins[1]} из 3, 100% — {wins[2]} из 3, здоровье в среднем не ниже {mean*100:0}%, в худшем из восьми боёв {spare*100:0}%, стоя на месте {stood} из 3"; }); // человек отступит задолго до нуля, поэтому нужен запас
    for(int n=0;n<lines.Length;n++) Check(fair[n],said[n]);
    // TRIES=20 печатает, как меняется запас здоровья на многих зёрнах: три боя слишком мало, чтобы сравнить две версии правил
    if(int.TryParse(Environment.GetEnvironmentVariable("TRIES"),out int tries)) System.Threading.Tasks.Parallel.For(0,lines.Length,new System.Threading.Tasks.ParallelOptions{MaxDegreeOfParallelism=4},n=>{ string id=lines[n][..lines[n].IndexOf(' ')]; int won=0,stood=0; var left=new List<float>(); var b=Scaled(lines[n],1f,out _); for(int i=1;i<=tries;i++){ if(Trial(b,i*7,id,true,out _,out float least)==0) won++; left.Add(least); if(Trial(b,i*7,id,false,out _)==0) stood++; } left.Sort(); Console.WriteLine($"ЗАПАС {id}: побед {won} и стоя {stood} из {tries}, здоровье в худшем бою {left[0]*100:0}%, в среднем {left.Average()*100:0}%"); });
    return fails; }
}
