using System; using System.Collections.Generic; using System.Linq; using Ember.Core;
/// Набеги на посёлки: Tests raids
static class Horde {
  static int bad; static void Check(bool ok,string what){ if(!ok) bad++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly V2 still=new V2(0,0);
  static World Fresh(int seed,int land){ var w=new World(seed); w.SetDay(20); w.OpenGates=5; for(int i=0;i<w.Lit.Length;i++) w.Lit[i]=true; w.Bonus[0]=1e9f; w.Hp=1e9f; w.VipPoints=0; return w; }
  static void Put(World w,V2 p){ foreach(var u in w.Party) u.Pos=p; }
  static float Go(World w,float max,Func<bool> until,Hamlet h=null){ float t=0; while(t<max&&!until()){ w.Tick(1/30f,still); h?.Tick(1/30f,w); t+=1/30f; } return t; }
  /// Где отряду постоять, чтобы никого не задеть и быть подальше от дороги набега
  static V2 Corner(World w,int land){ var h=w.Village(land); foreach(var e in w.Enemies) if(!e.Bare&&Map.ZoneOf(e.Home)==land&&!e.Def.Rooted&&!e.Def.Static){ e.Alive=false; e.RespawnLeft=9999; } V2 best=h.Middle; float far=-1; for(float x=Map.MinX+2;x<Map.MaxX-2;x+=2) for(float y=h.Middle.y-24;y<h.Middle.y+24;y+=2){ var p=new V2(x,y); if(Map.ZoneOf(p)!=land||V2.Dist(w.Map.Resolve(p,.5f,5,0),p)>.05f) continue; float d=V2.Dist(p,h.Middle); if(d<16||d>25) continue; d+=(float)Math.Min(8,w.Map.PathDist(p)); if(d>far){far=d;best=p;} } return best; }
  public static int All(){
    Check(Content.Raids.Length==Content.Hamlets.Length&&Content.RaidCalm.Length==Content.Raids.Length,"a band for every village");
    for(int land=0;land<6;land++) One(land);
    Rules();
    return bad;
  }
  static void One(int land){
    var w=Fresh(40+land,land); var h=w.Village(land); Put(w,Corner(w,land)); w.Hp=1e9f; w.Events.Clear();
    string n=Content.Hamlets[land].Name; int all=Content.Raids[land].Count+1;
    var sw=System.Diagnostics.Stopwatch.StartNew(); bool went=w.StartRaid(land); Console.WriteLine($"     выход ватаги считается {sw.Elapsed.TotalMilliseconds:0.0} мс, посёлок уже известен"); if(!went){ Check(false,n+": no road for the band"); var c=w.Pos; if(land<0) Console.WriteLine($"     отряд {c.x:0.0},{c.y:0.0}, посёлок {h.Middle.x:0.0},{h.Middle.y:0.0}"); for(int i=1;i<w.Map.Path.Count&&land<0;i++){ var p=w.Map.Path[i]; float d=V2.Dist(p,h.Middle); if(d<32) Console.WriteLine($"     дорога {p.x:0.0},{p.y:0.0} до посёлка {d:0} до отряда {V2.Dist(p,c):0} земля {Map.ZoneOf(p)} "+string.Join(" ",w.Map.Hearths.Where(q=>V2.Dist(q.Pos,p)<4).Select(q=>"очаг"))+string.Join(" ",w.Map.Dens.Where(q=>V2.Dist(q.Def.At,p)<9).Select(q=>"лагерь"))+string.Join(" ",w.Enemies.Where(q=>q.Def.Boss&&!q.Bare&&V2.Dist(q.Home,p)<11).Select(q=>q.Def.Id))); } return; }
    Check(w.RaidLand==land&&w.RaidLeft==all&&w.Events.Any(e=>e.Type==Ev.RaidCame),$"{n}: a band of {all} comes, вожак в {V2.Dist(w.RaidLead.Pos,h.Middle):0} м от посёлка и в {V2.Dist(w.RaidLead.Pos,w.Pos):0} м от отряда");
    var band=w.Enemies.Where(e=>e.Raid&&e.Alive).ToList(); Check(band.All(e=>Map.ZoneOf(e.Pos)==land&&V2.Dist(w.Map.Resolve(e.Pos,.35f,5,0),e.Pos)<.1f),"  everyone stands on free ground"); Check(h.Scared,"  the villagers hide");
    float first=Go(w,60,()=>w.RaidStage==RaidStage.Siege), at=first+Go(w,40,()=>band.All(e=>e.Sacks||!e.Alive));
    Check(band.All(e=>e.Sacks),$"  all reach the walls: первый за {first:0} с, все за {at:0} с"+string.Concat(band.Where(e=>!e.Sacks).Select(e=>$" [{e.Pos.x:0.0},{e.Pos.y:0.0} {(e.Angry?"зол":"идёт")}]")));
    float tight=99; for(int i=0;i<band.Count;i++) for(int k=0;k<i;k++) tight=Math.Min(tight,V2.Dist(band[i].Pos,band[k].Pos)); Check(tight>.45f,$"  nobody stands inside another: ближе всего {tight:0.00} м");
    Check(w.Events.Any(e=>e.Type==Ev.RaidBlow),"  they beat on the walls"); 
    float t=at+Go(w,120,()=>w.RaidStage==RaidStage.Leave); Check(w.Events.Any(e=>e.Type==Ev.RaidLost)&&t<115&&t>70,$"  unanswered, the village falls after {t:0} с");
    int gems=w.Crystals; float gone=Go(w,40,()=>w.RaidLand<0); Check(w.RaidLand<0&&band.All(e=>!e.Alive)&&w.RaidDone(land)&&w.Crystals==gems,$"  the band is gone in {gone:0} с, no prize"); Check(!h.Raided,"  the villagers may come out");
    // отбились
    w=Fresh(60+land,land); h=w.Village(land); Put(w,Corner(w,land)); w.StartRaid(land); band=w.Enemies.Where(e=>e.Raid&&e.Alive).ToList(); Go(w,60,()=>w.RaidStage==RaidStage.Siege); w.Bonus[(int)Stat.Melee]=1e8f; w.Events.Clear(); gems=w.Crystals; int rest=w.Rested; float hp=w.Bonus[0]; int kills=w.Kills;
    float s=0; while(s<90&&w.RaidLand>=0){ var foe=band.Where(e=>e.Alive).OrderBy(e=>V2.Dist(e.Pos,w.Pos)).FirstOrDefault(); if(foe!=null&&V2.Dist(foe.Pos,w.Pos)>2) Put(w,foe.Pos+new V2(0,-1)); s+=Go(w,.5f,()=>w.RaidLand<0); } var won=w.Events.FirstOrDefault(e=>e.Type==Ev.RaidBeaten);
    Check(w.Events.Any(e=>e.Type==Ev.RaidBeaten)&&won.Value>=Content.Raids[land].Crystals-2&&won.Value<=Content.Raids[land].Crystals&&w.Crystals>=gems+(int)won.Value,$"  a strong party wins in {s:0} с, кристаллов {won.Value} из {Content.Raids[land].Crystals}"); Check(w.RaidDone(land)&&w.Rested>=rest&&w.Kills>=kills+all,"  written down for today");
    bool Out()=>h.Folk.Where(f=>f.Trade!=Trade.Kid).All(f=>f.Greets); float o=Go(w,12,Out,h); Check(Out(),$"  and the villagers come out to thank in {o:0.0} с: "+string.Join(" ",h.Folk.Select(f=>$"{f.Trade} {f.Pos.x:0.0},{f.Pos.y:0.0} {(f.Inside?"дома":f.Greets?"рад":"идёт")}")));
  }
  static void Rules(){
    // сам приходит, только когда по силам и один раз в день
    var w=new World(71); w.SetDay(20); w.Lit[1]=true; foreach(var e in w.Enemies) if(Map.ZoneOf(e.Home)==0&&!e.Bare){ e.Alive=false; e.RespawnLeft=9999; } Put(w,new V2(-8,4)); w.Waiting?.ToString();
    Check(!w.RaidFair(0),"a newcomer is left in peace"); w.Bonus[0]=60; w.Bonus[(int)Stat.Melee]=22; w.Hp=w.MaxHp; Check(!w.RaidFair(0),"the band waits while the chief together with the crowd is too much"); w.Bonus[0]=130; w.Bonus[(int)Stat.Melee]=30; w.Hp=w.MaxHp; Check(w.RaidFair(0),"after some training the band comes"); Check(!w.RaidFair(1),"but not the next land's one");
    var talk=w.Waiting; Console.WriteLine("     разговор ждёт: "+(talk!=null)); while(w.Waiting!=null) { w.Quest++; }
    Go(w,Content.RaidCalm[0]+20,()=>w.RaidLand>=0); Check(w.Quest<Content.RaidQuest&&w.RaidLand<0,$"no raid while the squad is still learning, quest {w.Quest}"); w.Hp=w.MaxHp; w.Quest=Content.RaidQuest; while(w.Waiting!=null) w.Quest++; Put(w,new V2(-8,4));
    float t=0; for(;t<Content.RaidCalm[0]+30&&w.RaidLand<0;t+=1){ w.Hp=w.MaxHp*.6f; Go(w,1,()=>w.RaidLand>=0); } Check(w.RaidLand<0,"a wounded squad is not raided"); Put(w,new V2(-6,3)); w.Hp=w.MaxHp;
    t+=Go(w,120,()=>w.RaidLand>=0); Check(w.RaidLand==0&&t>=Content.RaidCalm[0]-1,$"it comes by itself after {t:0} seconds"); w.Bonus[0]=1e9f; w.Hp=1e9f; w.Bonus[(int)Stat.Melee]=1e6f; Put(w,w.Village(0).Porch); float spent=0; for(;spent<150&&w.RaidLand>=0;spent+=2){ var thug=w.Enemies.FirstOrDefault(e=>e.Raid&&e.Alive); if(thug!=null&&w.RaidStage==RaidStage.Siege) Put(w,thug.Pos+new V2(0,-1.4f)); Go(w,2,()=>w.RaidLand<0); } Check(w.RaidDone(0),$"beaten in {spent:0} s, dead {w.Dead}, stage {w.RaidStage}, left {w.RaidLeft}"); t=Go(w,200,()=>w.RaidLand>=0); Check(w.RaidLand<0,"no second raid the same day");
    string s=w.Save(1000); var y=new World(3); Check(y.Load(s,1001)&&y.RaidDone(0)&&!y.RaidDone(1),"saved"); Check(y.Load(string.Join(";",s.Split(';').Where(x=>!x.StartsWith("raid="))),1001)&&!y.RaidDone(0),"an old save loads"); w.SetDay(21); Check(!w.RaidDone(0),"tomorrow again");
    // посреди набега
    w=Fresh(80,2); Put(w,Corner(w,2)); w.StartRaid(2); Go(w,5,()=>false); s=w.Save(1000); Check(!s.Contains("scamp")&&y.Load(s,1001)&&y.RaidLand<0&&!y.RaidDone(2)&&y.Enemies.Where(e=>e.Raid).All(e=>!e.Alive),"a raid is not saved halfway"); w.Won=true; Check(w.EnterCircle()&&w.RaidLand<0&&w.Enemies.Where(e=>e.Raid).All(e=>!e.Alive),"the next circle drops it");
    // костёр: у огня ватага сама не бросается
    w=Fresh(81,1); var h=w.Village(1); Put(w,w.Map.Hearths[h.Hearth].Pos+new V2(0,-1.6f)); w.StartRaid(1); w.Hp=w.MaxHp*.5f; float hp=w.Hp; Go(w,30,()=>w.RaidStage==RaidStage.Siege); Console.WriteLine($"     у огня в {V2.Dist(w.Pos,h.Middle):0.0} м от посёлка, злых {w.Enemies.Count(e=>e.Raid&&e.Angry)}");
  }
}
