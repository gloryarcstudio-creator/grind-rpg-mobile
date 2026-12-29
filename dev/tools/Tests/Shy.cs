using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Мирные звери: раненый мечется рядом с отрядом, стадо шарахается и возвращается.</summary>
static class Shy {
  static int fails; const float dt=1/30f; static readonly V2 Still=new V2(0,0);
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static World Meadow(string id,out Enemy a,out Enemy b,float near=1.6f){ var w=new World(3); w.SetDay(20); w.OpenGates=5; w.Bonus[(int)Stat.Hp]=1e9f; w.Hp=w.MaxHp; var x=a=w.Enemies.First(e=>e.Def.Id==id&&e.Alive&&!e.Bare); var y=b=w.Enemies.Last(e=>e.Def.Id==id&&e.Alive&&!e.Bare&&e!=x);
    foreach(var e in w.Enemies) if(e!=x&&e!=y&&!e.Def.Static&&!e.Def.Rooted){ e.Alive=false; e.RespawnLeft=1e9f; }
    a.MaxHp=a.Hp=1e9f; b.Home=b.Pos=a.Home+new V2(1.5f,1.5f); Ready.Move(w,a.Home+new V2(0,-near)); return w; }
  public static int All(){
    var kinds=Content.Enemies.Where(World.Shy).ToList(); Check(kinds.Count>=9&&kinds.All(k=>k.Damage<=0&&!k.Rooted&&!k.Static&&k.Hero==null),"peaceful kinds: "+string.Join(" ",kinds.Select(k=>k.Id)));
    foreach(var id in new[]{"sheep","deer","goat","ram","camel","ashgoat","paledeer"}.Where(i=>Content.Enemies.Any(e=>e.Id==i&&World.Shy(e)))){
      var w=Meadow(id,out var a,out var b); int hits=0,runs=0; float way=0,far=0,herd=0,out_=0; V2 was=a.Pos; int n=0;
      for(float t=0;t<12;t+=dt){ w.Events.Clear(); w.Tick(dt,Still); hits+=w.Events.Count(e=>e.Type==Ev.EnemyHit&&e.Enemy==a); runs+=w.Events.Count(e=>e.Type==Ev.Startled&&e.Enemy==a); way+=V2.Dist(a.Pos,was); was=a.Pos; far=Math.Max(far,V2.Dist(a.Pos,w.Pos)); herd=Math.Max(herd,V2.Dist(b.Pos,b.Home)); n++; if(V2.Dist(a.Pos,w.Pos)>w.RangeOf(w.Party[0])+a.Def.Radius) out_+=dt; }
      Check(hits>=12&&runs>=5&&way>6&&out_<1.2f,$"{id}: {hits} blows, {runs} runs, {way:0.0} m, farthest {far:0.0}, out of reach {out_:0.0} s"); Check(herd>.6f&&herd<5,$"  its neighbour ran {herd:0.0} m");
      Ready.Move(w,a.Home+new V2(0,-12)); for(float t=0;t<16;t+=dt) w.Tick(dt,Still); Check(V2.Dist(a.Pos,a.Home)<3.2f&&V2.Dist(b.Pos,b.Home)<3.2f&&a.Scared<=0&&a.Dash<=0,"  calm again and at home");
      a.Hp=a.MaxHp=1; Ready.Move(w,a.Pos+new V2(0,-1.5f)); for(float t=0;t<5&&a.Alive;t+=dt) w.Tick(dt,Still); Check(!a.Alive&&a.Dash==0&&a.Scared==0,"  it can be beaten"); }
    { var w=Meadow("sheep",out var a,out var b,2.4f); w.Party[0].Cooldown=99; for(float t=0;t<1;t+=dt) w.Tick(dt,Still); V2 to=(w.Pos-a.Pos).Norm; Check(V2.Dist(a.Dir,to)<.1f&&a.Dash==0,"a calm sheep looks at the squad and stays"); }
    { var w=new World(1); w.SetDay(3); int wolves=w.Enemies.Count(e=>World.Shy(e.Def)&&e.Angry); Check(wolves==0,"nobody of them is angry"); }
    return fails; }
}
