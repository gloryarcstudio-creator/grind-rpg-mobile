using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Второй и следующие круги: боссы возвращаются в новом облике и с новым приёмом.</summary>
static class Forms {
  static int fails; const float dt=1/30f; static readonly V2 Still=new V2(0,0);
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly string[] Bosses={"bear","golem","frost","king","dragon","necro"};
  static World Lair(string id,int circle,float near,out Enemy b,int seed=1){
    var w=new World(seed); w.SetDay(20); w.OpenGates=5; w.Circle=circle; w.Bonus[(int)Stat.Hp]=1e12f; w.Hp=w.MaxHp; foreach(var e in w.Enemies){ Size.Invoke(w,new object[]{e}); e.Hp=e.MaxHp; } b=w.Enemies.First(e=>e.Def.Id==id&&!e.Tower);
    foreach(var e in w.Enemies) if(e!=b&&!e.Def.Static&&V2.Dist(e.Pos,b.Pos)<22){ e.Alive=false; e.RespawnLeft=1e9f; }
    Ready.Move(w,b.Home+new V2(0,-near)); b.Angry=b.Met=true; b.Slam=0; b.SlamWarn=0; b.Cooldown=9; w.Events.Clear(); return w; }
  static readonly System.Reflection.MethodInfo Size=typeof(World).GetMethod("Size",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
  static int Hurts(World w)=>w.Events.Count(e=>e.Type==Ev.PlayerHit);
  /// Идёт бой, way говорит, куда бежать. Обычные удары босса выключены: меряем только приём.
  static int Act(World w,Enemy b,float time,Func<float,V2> way){ int hits=0; for(float t=0;t<time;t+=dt){ w.Events.Clear(); b.Cooldown=9; w.Tick(dt,way(t)); hits+=Hurts(w); } return hits; }
  static void Two(World w){ w.Tick(dt,Still); w.Tick(dt,Still); }
  static V2 Turn(V2 d,double a)=>new V2((float)(d.x*Math.Cos(a)-d.y*Math.Sin(a)),(float)(d.x*Math.Sin(a)+d.y*Math.Cos(a)));

  public static int All(){
    var w=new World(1); var bear=w.Enemies.First(e=>e.Def.Id=="bear"&&!e.Tower);
    Check(w.FormOf(bear)==null&&w.NameOf(bear)==bear.Def.Name,"the first circle has plain bosses");
    w.Circle=1; Check(w.FormOf(bear)==Content.Forms[0]&&w.NameOf(bear)=="Лунный Шатун","the second one brings new forms: "+w.NameOf(bear));
    Check(w.Enemies.Where(e=>!e.Def.Boss||e.Tower).All(e=>w.FormOf(e)==null&&w.NameOf(e)==e.Def.Name),"beasts and the bosses of the tower keep their names");
    for(int c=1;c<9;c++) Check(Content.Form(c)==Content.Forms[(c-1)%4],"form of circle "+(c+1)+": "+Content.Form(c).Name);
    foreach(var f in Content.Forms) Check(f.Name.Length>0&&f.Trick.Length>0&&f.Hint.Length is >0 and <56&&(f.Move==BossMove.None||Content.FormOf(f.Move)==f),"words of the form "+f.Name);

    // Очередь: приём облика первым и потом каждым третьим большим ударом, свои приёмы не пропадают
    foreach(var id in Bosses) for(int c=1;c<=4;c++){ w=Lair(id,c,4,out var b); b.Hp=b.MaxHp*.4f; b.Enraged=true; var seen=new List<string>(); bool busy=false;
      for(float t=0;t<75&&seen.Count<9;t+=dt){ w.Events.Clear(); b.Cooldown=9; b.Hp=b.MaxHp*.4f; w.Hp=w.MaxHp; V2 to=b.Pos-w.Pos; w.Tick(dt,to.Len>4?to.Norm:Still);
        bool now=b.Act!=BossMove.None||b.SlamWarn>0||b.Breath>0||b.Rain>0; if(now&&!busy) seen.Add(b.Act!=BossMove.None?b.Act.ToString():b.Rain>0?"Rain":b.Breath>0?"Breath":"Slam"); busy=now; }
      var own=new[]{"Shards","Brand","Beams"}; bool good=seen.Count==9; for(int i=0;i<seen.Count;i++) good&=own.Contains(seen[i])==(i%3==0); 
      if(c<4) good&=seen.Where(own.Contains).All(s=>s==own[c-1]); else good&=seen.Where(own.Contains).Distinct().Count()==3;
      good&=seen.Where(s=>!own.Contains(s)).Distinct().Count()>=2; Check(good,$"{id} in circle {c+1}: {string.Join(" ",seen)}"); }

    foreach(var id in Bosses){
      // Осколки
      w=Lair(id,1,3.6f,out var b); Two(w); Check(b.Act==BossMove.Shards&&w.Hazards.Count==6&&w.Hazards.Count(h=>h.Covers(w.Pos))==1,id+": six shards, one of them is over the party");
      int stands=Act(w,b,3.2f,t=>Still); Check(stands==Content.ShardWaves&&!w.Hazards.Any(h=>h.Owner==b)&&b.Act==BossMove.None,$"{id}: who stands is hit by every wave: {stands}");
      int worst=0; for(int s=0;s<12;s++){ w=Lair(id,1,3.6f,out b,s+1); double a=s*Math.PI/6; Two(w); worst=Math.Max(worst,Act(w,b,3.2f,t=>Escape(w,Turn(new V2(1,0),a)))); } Check(worst<=1,$"{id}: who leaves the circles is nearly safe: {worst}");
      // Метка
      w=Lair(id,2,3.6f,out b); Two(w); Check(b.Act==BossMove.Brand&&w.Hazards.Count==1,id+": the mark is out"); var mark=w.Hazards[0]; V2 from=mark.Pos; Act(w,b,1,t=>new V2(1,0)); Check(V2.Dist(from,mark.Pos)>2,"  it runs after the party: "+V2.Dist(from,mark.Pos).ToString("0.0")); 
      while(mark.Warn>Content.BrandLock) Act(w,b,dt,t=>new V2(1,0)); from=mark.Pos; Act(w,b,.4f,t=>new V2(1,0)); Check(V2.Dist(from,mark.Pos)<.01f,"  and stops before the blow");
      w=Lair(id,2,3.6f,out b); Two(w); stands=Act(w,b,4.6f,t=>Still); Check(stands>=3&&w.Venoms.Count(v=>v.Burns)==2,$"{id}: who stands is hit twice and burns: {stands}");
      w=Lair(id,2,3.6f,out b); Two(w); int runs=Act(w,b,4.6f,t=>Along(b,w,1,3.4f)); Check(runs==0,$"{id}: who keeps running is safe: {runs}");
      // Лучи
      w=Lair(id,3,3f,out b); Two(w); Check(b.Act==BossMove.Beams&&w.Hazards.Count==Content.BeamCount&&!w.Hazards.Any(h=>h.Covers(w.Pos)),id+": beams rise on both sides of the party");
      var first=w.Hazards.Select(h=>h.To).ToArray(); Act(w,b,Content.BeamWarn-.1f,t=>Still); Check(w.Hazards.Select((h,i)=>V2.Dist(h.To,first[i])).Max()<.01f,"  and wait"); Act(w,b,1,t=>Still); Check(w.Hazards.Select((h,i)=>V2.Dist(h.To,first[i])).Min()>3,"  then turn");
      w=Lair(id,3,3f,out b); Two(w); stands=Act(w,b,5.4f,t=>Still); Check(stands>=1&&!w.Hazards.Any(h=>h.Owner==b)&&b.Act==BossMove.None,$"{id}: who stands is burnt: {stands}");
      w=Lair(id,3,3f,out b); Two(w); runs=Act(w,b,5.4f,t=>b.Act==BossMove.Beams&&b.ActTime>Content.BeamWarn-.2f?Along(b,w,b.Spin,2.6f+b.Def.Radius*.2f,Content.BeamTurn):Still); Check(runs==0,$"{id}: who goes round with them is safe: {runs}");
      // Приём сбит: отметки гаснут
      w=Lair(id,2,2.4f,out b); Act(w,b,.5f,t=>Still); b.Hp=1; w.Bonus[(int)Stat.Melee]=1e20f; for(int i=0;i<90&&b.Alive;i++){ w.Events.Clear(); w.Tick(dt,Still); } Act(w,b,.1f,t=>Still); Check(!b.Alive&&!w.Hazards.Any(h=>h.Owner==b),id+": the mark dies with him");
      w=Lair(id,1,3.6f,out b); Act(w,b,.5f,t=>Still); Ready.Move(w,b.Home+new V2(0,-40)); Act(w,b,.5f,t=>Still); Check(!b.Angry&&!w.Hazards.Any(h=>h.Owner==b)&&b.Act==BossMove.None,id+": the party is gone, the sky is clear");
    }
    w=Lair("bear",1,4,out bear); var y=new World(3); Check(y.Load(w.Save(1000),1000)&&y.FormOf(y.Enemies.First(e=>e.Def.Id=="bear"&&!e.Tower))==Content.Forms[0],"the form comes back with the save");
    float plain,odd; w=Lair("bear",1,4,out bear); w.Bonus[(int)Stat.Hp]=1e6f; odd=w.Odds(bear); Check(odd>0,"odds are counted: "+odd.ToString("0.0000")); plain=odd;
    return fails; }

  /// Бежит в сторону way, но не дальше восьми метров от логова.
  static V2 Escape(World w,V2 way)=>w.Hazards.Any(h=>h.Covers(w.Pos))?way:Still;
  /// Кружит вокруг босса на расстоянии far в сторону side. turn — скорость в градусах в секунду, 0 — бегом.
  static V2 Along(Enemy b,World w,float side,float far,float turn=0){ V2 r=w.Pos-b.Pos; V2 n=r.Norm; V2 t=new V2(-n.y,n.x)*side; V2 go=(t*1f+n*Math.Max(-1,Math.Min(1,(far-r.Len)*1.5f))); float k=turn>0?Math.Min(1,turn*(float)Math.PI/180*r.Len/w.Speed*1.15f):1; return go.Norm*k; }
}
