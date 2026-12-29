using System; using System.Linq; using Ember.Core;

/// <summary>Сильный удар как награда, потолки, слагаемые характеристик и поиск того, кто их даёт.</summary>
static class Might {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static World Rich(int seed,int gates=5){ var w=new World(seed); w.Bonus[(int)Stat.Hp]=1e6f; w.Bonus[(int)Stat.Melee]=1e7f; w.Hp=w.MaxHp; w.OpenGates=gates; w.SetDay(20); return w; }
  static Enemy Find(World w,string id)=>w.Enemies.First(e=>e.Def.Id==id&&e.Alive);
  static void Slay(World w,Enemy e){ for(int i=0;i<900&&e.Alive;i++){ w.Party[0].Pos=e.Pos+new V2(0,-1); w.Tick(1/30f,new V2(0,0)); } }
  static bool Near(float a,float b,float by=.0004f)=>Math.Abs(a-b)<by;

  public static int Run(){
    // Кто даёт
    var crit=Content.Enemies.Where(d=>d.Stat==Stat.Crit).ToList(); var edge=Content.Enemies.Where(d=>d.Stat==Stat.Edge&&!Content.Raids.Any(r=>r.Lead==d.Id)).ToList();
    Check(crit.Count==4&&edge.Count==4,"four kinds give the chance, four the power: "+string.Join(" ",crit.Concat(edge).Select(d=>d.Id)));
    Check(Content.Enemies.Where(d=>Content.Steady(d.Stat)).All(d=>d.InHealth>0&&d.Amount>0&&d.Amount<.3f),"each of them has a spare reward in health");
    Check(Content.Enemies.Where(d=>!Content.Steady(d.Stat)).All(d=>d.InHealth==0),"the others do not need it");

    // Награда за победу
    var w=Rich(900); Check(Near(w.CritChance,.15f)&&Near(w.CritTimes,1.5f),"fifteen percent and one and a half at the start");
    var r=Find(w,"rider"); Slay(w,r); Check(Near(w.Bonus[(int)Stat.Crit],.01f)&&Near(w.CritChance,.16f),"a rider gives one percent: "+w.CritChance);
    Slay(w,Find(w,"tomb")); Check(Near(w.Bonus[(int)Stat.Edge],.01f)&&Near(w.CritTimes,1.51f),"a tomb guard gives power: "+w.CritTimes);
    w.Rested=5; Slay(w,Find(w,"rider")); Check(w.Rested==5&&Near(w.Bonus[(int)Stat.Crit],.02f),"rest is not spent on percents");
    w.Fast=true; Check(Near(Find(w,"rider").Amount,.01f),"fast growth does not touch percents"); w.Fast=false;

    // Чаще и сильнее бьём
    float Share(float bonus,out float times){ var x=Rich(901); x.Bonus[(int)Stat.Melee]=1e4f; x.Bonus[(int)Stat.Regen]=1e6f; x.Bonus[(int)Stat.Crit]=bonus; x.Bonus[(int)Stat.Edge]=bonus*2; var e=Find(x,"bear"); e.Hp=e.MaxHp=1e9f; int hits=0,crits=0; float sum=0,plain=0; foreach(var o in x.Enemies) if(o!=e&&o.Def.Damage>0){ o.Alive=false; o.RespawnLeft=1e6f; }
      for(int i=0;i<30*2500;i++){ x.Hp=x.MaxHp; x.Party[0].Pos=e.Pos+new V2(0,-1.2f); x.Events.Clear(); x.Tick(1/30f,new V2(0,0)); foreach(var v in x.Events) if(v.Type==Ev.EnemyHit&&v.Enemy==e){ hits++; if(v.Crit){ crits++; sum+=v.Value; } else plain+=v.Value; } } times=sum/crits/(plain/(hits-crits)); return crits/(float)hits; }
    float few=Share(0,out var weak), many=Share(.35f,out var strong); Check(few>.12f&&few<.18f&&many>.46f&&many<.54f,$"critical hits: {few:0.000} and {many:0.000}"); Check(Near(weak,1.5f,.05f)&&Near(strong,2.2f,.05f),$"they are {weak:0.00} and {strong:0.00} times stronger");

    // Потолок
    w=Rich(902); w.Bonus[(int)Stat.Crit]=.345f; r=Find(w,"rider"); var other=w.Enemies.Last(e=>e.Def.Id=="rider"); w.Events.Clear(); bool told=false; float hp=w.Bonus[0]; for(int i=0;i<900&&r.Alive;i++){ w.Party[0].Pos=r.Pos+new V2(0,-1); w.Tick(1/30f,new V2(0,0)); told|=w.Events.Any(e=>e.Type==Ev.StatFilled&&e.Stat==Stat.Crit); w.Events.Clear(); }
    Check(Near(w.Bonus[(int)Stat.Crit],.35f)&&w.StatFull(Stat.Crit)&&told,"the last win fills it up to the cap"); Check(other.Gives==Stat.Hp&&Near(other.Amount,200,.1f)&&w.Bonus[0]==hp,"then riders give health: "+other.Amount);
    Slay(w,other); Check(Near(w.Bonus[(int)Stat.Crit],.35f)&&w.Bonus[0]>=hp+199,"and it is paid"); Check(Find(w,"hunter").Gives==Stat.Hp&&Find(w,"tomb").Gives==Stat.Edge&&Find(w,"deer").Gives==Stat.Speed,"only for this stat");
    string save=w.Save(1000); var y=new World(3); Check(y.Load(save,1001)&&y.Bonus.SequenceEqual(w.Bonus)&&y.Enemies.Where(e=>e.Def.Stat==Stat.Crit).All(e=>e.Gives==Stat.Hp),"saved and loaded with the cap");
    w.Won=true; w.EnterCircle(); Check(!w.StatFull(Stat.Crit)&&Find(w,"rider").Gives==Stat.Crit&&Near(Find(w,"rider").Amount,.01f)&&Near(Content.StatCap(Stat.Crit,1),.4f)&&Near(Content.StatCap(Stat.Edge,1),2),"the next circle raises the cap"); Check(Near(Content.StatCap(Stat.Crit,9),.5f),"but not above fifty");
    w=Rich(903); w.Bonus[(int)Stat.Speed]=2.9f; y.Load(w.Save(1000),1001); Check(y.StatFull(Stat.Speed)&&Find(y,"deer").Gives==Stat.Hp&&Find(y,"deer").Amount==6,"with full speed deer give health"); w.Bonus[(int)Stat.Speed]=5; y.Load(w.Save(1000),1001); Check(Near(y.Total(Stat.Speed),7.5f),"an old save above the cap is not faster: "+y.Total(Stat.Speed));

    // Прежние сохранения
    w=Rich(904); save=string.Join(";",w.Save(1000).Split(';').Select(p=>p.StartsWith("stat=")?string.Join(",",p.Split(',').Take(9)):p)); Check(y.Load(save,1001)&&y.Bonus[(int)Stat.Crit]==0&&y.Bonus[(int)Stat.Edge]==0&&y.Bonus[0]==w.Bonus[0],"a save without them loads");
    w.Bonus[(int)Stat.Crit]=.2f; save=string.Join(";",w.Save(1000).Split(';').Where(p=>!p.StartsWith("pace="))); Check(y.Load(save,1001)&&Near(y.Bonus[(int)Stat.Crit],.2f)&&y.Bonus[0]>w.Bonus[0]*1.5f,"lifting an old save does not touch percents");

    // Слагаемые
    w=Rich(905); foreach(var b in new[]{"bear","golem","frost","king","dragon","necro"}) w.Beaten[b]=1; foreach(var h in Content.Heroes) w.Copies[h.Id]=40; w.Slots=4; foreach(var id in new[]{"cleaver","bearhood"}){ w.Gear[id]=3; w.Wear(id); } for(int i=0;i<w.Boons.Length;i++) w.Boons[i]=2; for(int i=0;i<w.Blessed.Length;i++) w.Blessed[i]=99; w.Pets["cub"]=50; w.SetPet("cub"); w.Tick(1/30f,new V2(0,0));
    foreach(var h in new[]{"lisa","veresk","grom"}) if(!w.Team.Contains(h)) w.ToggleHero(h);
    Check(Near(w.Total(Stat.Hp)/w.MaxHp,1),"health adds up: "+w.PartsOf(Stat.Hp).Count+" parts"); Check(Near(w.Total(Stat.Regen)/w.Regen,1),"healing adds up"); Check(Near(w.Total(Stat.Speed)/w.Speed,1),$"speed adds up: {w.Total(Stat.Speed)} {w.Speed}");
    var lisa=Content.Hero("lisa"); w.Copies["lisa"]=1; w.Bonus[(int)Stat.Ranged]=1000; float with=w.HeroDamage(lisa); w.Bonus[(int)Stat.Ranged]=0; float without=w.HeroDamage(lisa); w.Bonus[(int)Stat.Ranged]=1000; Check(Near(w.Total(Stat.Ranged)*Content.Force(lisa)/(with-without),1,.001f),$"attack is what each archer gets: {w.Total(Stat.Ranged)} {with-without}");
    w.Bonus[(int)Stat.Cover]=7; Check(w.Total(Stat.Cover)==7&&w.Armor(DamageType.Ranged)==7,"armor is just wins"); Check(w.CritChance>.45f&&w.CritChance<=1&&w.PartsOf(Stat.Crit).Count==5,$"chance has five sources: {w.CritChance}");
    foreach(Stat x in Enum.GetValues(typeof(Stat))){ float t=w.Total(x); var some=w.PartsOf(x).Select(p=>p.From).ToList(); var every=w.PartsOf(x,true).Select(p=>p.From).ToList(); Check(some.All(every.Contains)&&every.Distinct().Count()==every.Count&&every.Count<=6&&every.Count>=some.Count&&w.Total(x)==t,$"{x}: {some.Count} of {every.Count} sources give something"); }

    // Кто даёт сейчас
    w=new World(906); w.SetDay(20); float wait; int land; bool hard; var g=w.GiverOf(Stat.Hp,out wait,out land,out hard); Check(g!=null&&Map.ZoneOf(g.Home)==0&&!g.Def.Boss,"a new party is led to "+g?.Def.Id); Check(w.GiverOf(Stat.Magic,out wait,out land,out hard)==null&&land==2&&!hard,"magic waits behind the second gate: "+land); Check(w.GiverOf(Stat.Crit,out wait,out land,out hard)==null&&hard,"the chief is too strong yet");
    w=Rich(907,3); g=w.GiverOf(Stat.Crit,out wait,out land,out hard); Check(g?.Def.Id=="chief"&&g.Amount==.02f,"a strong party is led to the best one: "+g?.Def.Id); foreach(var e in w.Enemies.Where(e=>e.Gives==Stat.Crit)){ e.Alive=false; e.RespawnLeft=50+e.Index; } g=w.GiverOf(Stat.Crit,out wait,out land,out hard); Check(g==null&&wait>50&&!hard&&land==-1,"all are away, the first is back in "+wait); foreach(var e in w.Enemies.Where(e=>e.Gives==Stat.Crit)) e.Revived=e.Def.PerDay; w.GiverOf(Stat.Crit,out wait,out land,out hard); Check(wait==0,"tomorrow");
    foreach(Stat s in Enum.GetValues(typeof(Stat))){ w=Rich(908); g=w.GiverOf(s,out wait,out land,out hard); Check(g!=null&&g.Gives==s&&V2.Dist(w.Map.Resolve(g.Pos,.3f,5,0),g.Pos)<1.2f,s+" comes from "+g?.Def.Id); }
    Console.WriteLine(fails==0?"ALL OK":"FAILED "+fails); return fails;
  }
}
