using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Ведущий: кто угодно из отряда, место на земле не меняется, порядок переживает сохранение, драться может любой.</summary>
static class Leads {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly System.Reflection.BindingFlags Own=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static readonly V2 still=new V2(0,0);
  static World Squad(int seed,params string[] team){ var w=new World(seed); w.SetDay(20); w.OpenGates=9; w.Slots=4; foreach(var h in team){ w.Copies[h]=3; if(!w.Team.Contains(h))w.ToggleHero(h); } return w; }
  static void Put(World w,V2 at){ foreach(var u in w.Party)u.Pos=at; var tr=(List<V2>)typeof(World).GetField("trail",Own).GetValue(w); tr.Clear(); tr.Add(at); }
  static bool Same(World w)=>w.Team.Count==w.Party.Count&&Enumerable.Range(0,w.Team.Count).All(i=>w.Party[i].Hero.Id==w.Team[i]);

  public static int All(){
    // обмен местами
    { var w=Squad(1,"lisa","grom","veresk"); for(int i=0;i<60;i++)w.Tick(1/30f,new V2(.3f,1)); var spots=w.Party.Select(u=>u.Pos).ToArray(); w.Hp=w.MaxHp*.6f; w.Events.Clear(); bool ok=w.Lead("grom");
      Check(ok&&string.Join(",",w.Team)=="grom,lisa,iskra,veresk"&&Same(w),"Гром во главе, Искра на его месте, остальные где были");
      Check(V2.Dist(w.Pos,spots[0])<.001f&&V2.Dist(w.Party[2].Pos,spots[2])<.001f,"места на земле те же, поменялись только герои"); Check(Math.Abs(w.Hp/w.MaxHp-.6f)<.001f,"раны не лечатся"); var e=w.Events.Single(x=>x.Type==Ev.LeaderSet); Check(e.Id=="grom"&&e.Unit==2&&V2.Dist(e.To,spots[0])<.001f&&V2.Dist(e.From,spots[2])<.001f,"событие говорит, кто откуда вышел"); }
    // отказы
    { var w=Squad(2,"lisa"); w.Copies["grom"]=2; string was=string.Join(",",w.Team); Check(!w.Lead("iskra")&&!w.Lead("grom")&&!w.Lead("bulat")&&!w.Lead("нет такого")&&string.Join(",",w.Team)==was,"ведущий, запасной, закрытый и неизвестный: отказ");
      w.DeadFor=0; Check(!w.Lead("lisa")&&!w.CanLead("lisa"),"после гибели нельзя"); }
    { var w=Squad(3,"lisa"); w.TitanLeft=5; bool titan=w.IsTitan; Check(titan&&!w.Lead("lisa")&&w.Team[0]=="iskra","в облике Титана нельзя"); }
    // старые кнопки отряда не ставят двоих в одну точку
    { var w=Squad(4,"lisa","grom","veresk"); for(int i=0;i<60;i++)w.Tick(1/30f,new V2(.3f,1)); V2 at=w.Pos; w.SetTeam(new[]{"veresk","iskra","lisa","grom"}); Check(V2.Dist(w.Pos,at)<.001f&&V2.Dist(w.Party[1].Pos,w.Pos)>.3f&&Same(w),"состав целиком: прежний ведущий не стоит в новом"); w.Lead("grom"); w.ToggleHero("grom"); Check(V2.Dist(w.Pos,at)<.001f&&w.Team.Count==3&&Same(w),"убрали ведущего: отряд остался на месте"); }
    // место VIP и лучший отряд
    { var w=Squad(5,"lisa","grom","veresk"); w.Lead("lisa"); w.Copies["klyk"]=9; var best=w.BestTeam(1); w.SetTeam(best); Check(!best.Contains("lisa")||w.Team[0]=="lisa","лучший отряд ведущего не меняет, если он в нём остаётся: "+string.Join(",",w.Team)); }
    // сохранение
    { var w=Squad(6,"lisa","grom","veresk"); w.Lead("veresk"); var x=new World(9); Check(x.Load(w.Save(1000),1000)&&x.Team[0]=="veresk"&&string.Join(",",x.Team)==string.Join(",",w.Team)&&Same(x),"после загрузки ведёт тот же"); }
    // случайные смены в бою: порядок цел, никто не пропал, игра не падает
    { var w=Squad(7,"lisa","grom","veresk"); w.Bonus[(int)Stat.Hp]=1e8f; w.Hp=w.MaxHp; var r=new Random(5); int swaps=0; bool good=true; var foe=w.Enemies.First(e=>e.Def.Id=="imp"&&!e.Tower); Put(w,foe.Home+new V2(0,-3)); for(int i=0;i<4000;i++){ if(r.Next(7)==0&&w.Lead(w.Team[r.Next(w.Team.Count)]))swaps++; w.Events.Clear(); w.Tick(1/30f,i%90<20?new V2((float)r.NextDouble()*2-1,(float)r.NextDouble()*2-1):still); good&=Same(w)&&w.Team.Distinct().Count()==4&&w.Party.All(u=>!float.IsNaN(u.Pos.x)); } Check(good&&swaps>200,"смен в бою "+swaps+", отряд цел"); }
    // каждый во главе справляется с обычными зверями и с боссом
    foreach(var h in Content.Heroes){ int won=0; for(int s=0;s<3;s++){ var w=Squad(30+s,h.Id,h.Id=="lisa"?"grom":"lisa"); if(h.Id!="iskra")w.Lead(h.Id); w.Bonus[(int)Stat.Hp]=1e7f; w.Hp=w.MaxHp; for(int i=2;i<5;i++)w.Bonus[i]=60; var foe=w.Enemies.Where(e=>e.Def.Id==(s==0?"wolf":s==1?"imp":"boar")&&!e.Tower).First(); Put(w,foe.Home+new V2(0,-2.5f)); int kills=0; for(int i=0;i<600&&kills==0;i++){ w.Events.Clear(); w.Tick(1/30f,still); kills+=w.Events.Count(e=>e.Type==Ev.EnemyDied); } won+=kills>0?1:0; }
      var b=Squad(40,h.Id); if(h.Id!="iskra")b.Lead(h.Id); if(h.Id!="iskra")b.ToggleHero("iskra"); b.Bonus[(int)Stat.Hp]=1e8f; b.Hp=b.MaxHp; for(int i=2;i<5;i++)b.Bonus[i]=900; var bear=b.Enemies.First(e=>e.Def.Id=="bear"&&!e.Tower); Put(b,bear.Home+new V2(0,-h.Range-.6f)); float at=0; for(;at<60&&bear.Alive;at+=1/30f)b.Tick(1/30f,still); Check(won==3&&!bear.Alive,h.Name+" во главе: звери побеждены "+won+" из 3, Шатун один на один за "+at.ToString("0.0")+" с"); }
    return fails; }
}
