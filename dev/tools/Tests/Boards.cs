using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Доски заказов: что пишут, как считают, платят один раз, переживают сохранение, новый день и круг.</summary>
static class Boards {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly System.Reflection.BindingFlags Own=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static void Slay(World w,Enemy e)=>typeof(World).GetMethod("Kill",Own).Invoke(w,new object[]{e});
  static World At(int seed,int day=20){ var w=new World(seed); w.SetDay(day); w.OpenGates=9; w.Bonus[(int)Stat.Hp]=1e7f; w.Hp=w.MaxHp; return w; }
  static string Write(World w,int land)=>string.Join(" | ",Enumerable.Range(0,3).Select(i=>w.OrderAt(land,i)).Select(o=>$"{o.Prey.Id} {o.Need} {o.Name} {o.Stat} {o.Amount} {o.Crystals}"));
  static List<Enemy> Prey(World w,int land,string id)=>w.Enemies.Where(e=>e.Alive&&!e.Tower&&!e.Bare&&e.Def.Id==id&&Map.ZoneOf(e.Home)==land).ToList();
  /// <summary>Побеждает n зверей этого вида, поднимая их снова.</summary>
  static void Hunt(World w,int land,int slot,int n){ var o=w.OrderAt(land,slot); for(int i=0;i<n;i++){ var e=o.Beast?w.BeastOf(land):Prey(w,land,o.Prey.Id).FirstOrDefault(x=>!x.Wanted); if(e==null){ e=w.Enemies.First(x=>x.Def==o.Prey&&!x.Alive&&!x.Tower&&!x.Bare&&Map.ZoneOf(x.Home)==land); e.Alive=true; } Slay(w,e); } }
  static int Paid(World w,Ev t)=>w.Events.Count(e=>e.Type==t);

  public static int All(){ int lands=Content.Hamlets.Length; var still=new V2(0,0);
    // листки
    { var a=At(1); var b=At(77); Check(Enumerable.Range(0,lands).All(l=>Write(a,l)==Write(b,l)),"листки зависят от дня, а не от случая");
      var days=Enumerable.Range(20,30).Select(d=>{ a.SetDay(d); return Write(a,0); }).ToList(); Check(days.Distinct().Count()>20,"за 30 дней в лесу разных досок "+days.Distinct().Count());
      int bad=0,most=0; string worst=""; foreach(int circle in new[]{0,1,4}) { var w=At(3); w.Circle=circle; for(int d=20;d<80;d++){ w.SetDay(d); var names=new HashSet<string>(); for(int l=0;l<lands;l++){ var o=Enumerable.Range(0,3).Select(i=>w.OrderAt(l,i)).ToArray(); names.Add(o[2].Name);
          if(o.Select(x=>x.Prey).Distinct().Count()<3){ bad++; worst="повтор зверя"; } foreach(var x in o){ int stock=w.Map.Spawns.Where(s=>s.Def==x.Prey&&Map.ZoneOf(s.Pos)==l).Sum(s=>s.Def.PerDay+1); if(x.Need*2>stock&&!x.Beast||x.Amount<=0||x.Crystals<1){ bad++; worst=$"земля {l}, {x.Prey.Id}: нужно {x.Need} из {stock}, награда {x.Amount}"; } most=Math.Max(most,x.Need); if(x.Prey.Boss||x.Prey.Hero!=null||x.Prey.Vip>0||x.Prey.Den>0||x.Prey.Gem>0){ bad++; worst=x.Prey.Id; } } if(o[2].Prey.Damage<=0){ bad++; worst="безобидный разыскиваемый"; } } if(names.Count<lands){ bad++; worst="повтор клички"; } } }
      Check(bad==0,"180 дней подряд заказы выполнимы и разные, самый большой "+most+(bad>0?", ОШИБОК "+bad+": "+worst:"")); }
    // доска на месте
    foreach(var b in new World(1).Map.Boards){ var w=At(5); foreach(var u in w.Party)u.Pos=b.Front; foreach(var e in w.Enemies)if(V2.Dist(e.Pos,b.Front)<14&&!e.Def.Rooted){ e.Alive=false; e.RespawnLeft=1e6f; } w.Tick(1/30f,still); bool legal=V2.Dist(w.Map.Resolve(b.Front,.35f,9,0),b.Front)<.02f; Check(w.AtBoard==b.Land&&legal&&Map.ZoneOf(b.Front)==b.Land&&V2.Dist(w.Pos,b.At)<3.2f,"доска "+b.Land+" «"+Content.Hamlets[b.Land].Name+"»: отряд помещается и читает"); }
    { var w=At(6); var r=new Route(w.Map); var way=new V2[200]; string lost=""; foreach(var b in w.Map.Boards){ r.Aim(new V2(0,-6),b.Front,9,0); int n=r.Trace(new V2(0,-6),way,1.7f,400); if(n==0||V2.Dist(way[n-1],b.Front)>2.6f) lost+=" "+b.Land; } Check(lost=="","до каждой доски есть дорога от лагеря"+lost); }
    // счёт и плата
    for(int l=0;l<lands;l++){ var w=At(7); w.Events.Clear(); var o=w.OrderAt(l,0); int gems=w.Crystals; float had=w.Bonus[(int)o.Stat]; float pay=o.Amount;
      Hunt(w,l,0,o.Need-1); Check(w.OrderWon(l,0)==o.Need-1&&!w.OrderPaid(l,0),"земля "+l+": победы считаются и до доски, "+w.OrderWon(l,0)+" из "+o.Need); Hunt(w,l,0,2); Check(!w.OrderPaid(l,0)&&Paid(w,Ev.OrderDone)==0&&w.OrderWon(l,0)==o.Need,"без доски не платят, счёт не больше нужного");
      had=w.Bonus[(int)o.Stat]; gems=w.Crystals; w.Events.Clear(); w.ReadBoard(l); pay=w.OrderAt(l,0).Amount; Check(w.OrderPaid(l,0)&&Paid(w,Ev.OrderDone)==1&&w.Crystals==gems+3&&Math.Abs(w.Bonus[(int)o.Stat]-had-pay)<=pay*.02f+.01f,"прочитали: сразу заплатили +"+pay+" и 3 кристалла");
      gems=w.Crystals; Hunt(w,l,0,1); w.ReadBoard(l); Check(Paid(w,Ev.OrderDone)==1,"второй раз за то же не платят");
      var beast=w.BeastOf(l); float usual=w.Enemies.First(e=>e.Def==beast.Def&&!e.Wanted&&!e.Haunted&&!e.Tower&&!e.Bare).MaxHp; Check(beast.Wanted&&beast.Alive&&beast.Hp==beast.MaxHp&&beast.MaxHp>usual*2.4f&&beast.Damage>0,"разыскиваемый "+w.OrderAt(l,2).Name+" вышел, здоровья в "+(beast.MaxHp/usual).ToString("0.0")+" раза больше");
      int rest=w.Rested; Hunt(w,l,2,1); Check(w.OrderPaid(l,2)&&!beast.Wanted&&w.BeastOf(l)==null&&w.OrdersLeft(l)==1,"победили разыскиваемого, осталась одна"); beast.Alive=false; beast.RespawnLeft=.01f; if(beast.RevivesLeft>0){ w.Tick(1/30f,still); w.Tick(1/30f,still); Check(!beast.Wanted&&beast.MaxHp<usual*2,"вернулся уже обычным"); }
      Hunt(w,l,1,w.OrderAt(l,1).Need); Check(w.OrdersLeft(l)==0&&Paid(w,Ev.BoardDone)==1&&w.Rested>=Math.Min(Content.RestMost,rest)&&w.Rested>0,"вся доска: "+w.Rested+" двойных побед, событие одно"); }
    // чужая земля, башня, тот же вид в другой земле
    { var w=At(8); w.ReadBoard(0); var o=w.OrderAt(0,0); var alien=w.Enemies.FirstOrDefault(e=>e.Alive&&!e.Tower&&!e.Bare&&Map.ZoneOf(e.Home)==1&&!e.Def.Boss); int before=w.OrderWon(0,0)+w.OrderWon(0,1)+w.OrderWon(0,2); Slay(w,alien); Check(w.OrderWon(0,0)+w.OrderWon(0,1)+w.OrderWon(0,2)==before,"зверь другой земли в счёт не идёт"); }
    // дорожка
    { var w=At(9); Check(w.OrderPoint(2,0,out var to)&&V2.Dist(to,w.Map.Boards[2].Front)<.01f,"до чтения дорожка ведёт к доске"); w.ReadBoard(2); var e=w.OrderPrey(2,0); Check(e!=null&&e.Alive&&e.Def.Id==w.OrderAt(2,0).Prey.Id&&Map.ZoneOf(e.Home)==2,"потом к ближайшему зверю"); Check(w.OrderPrey(2,2)==w.BeastOf(2),"третий листок ведёт к разыскиваемому"); foreach(var x in w.Enemies)if((x.Def.Kin??x.Def.Id)==w.OrderAt(2,0).Prey.Id){ x.Alive=false; x.RespawnLeft=50; x.Revived=x.Def.PerDay; } Check(w.OrderPrey(2,0)==null,"зверей на сегодня нет, вести некуда"); }
    // сохранение
    { var w=At(10); w.ReadBoard(1); Hunt(w,1,0,2); Hunt(w,0,1,3); Hunt(w,1,1,w.OrderAt(1,1).Need); string save=w.Save(1000); var x=new World(4); Check(x.Load(save,1000),"сохранение читается"); x.SetDay(20);
      Check(Enumerable.Range(0,lands).All(l=>x.BoardRead(l)==w.BoardRead(l)&&Enumerable.Range(0,3).All(i=>x.OrderWon(l,i)==w.OrderWon(l,i)&&x.OrderPaid(l,i)==w.OrderPaid(l,i))),"счёт и плата на месте"); var b=x.BeastOf(1); Check(b!=null&&b.Index==w.BeastOf(1).Index&&b.Wanted&&Math.Abs(b.MaxHp-w.BeastOf(1).MaxHp)<b.MaxHp*.01f,"разыскиваемый тот же и такой же крепкий"); int g=x.Crystals; x.ReadBoard(1); Check(x.Crystals==g,"после загрузки не платят заново");
      string old=string.Join(";",save.Split(';').Where(p=>!p.StartsWith("orders="))); var y=new World(4); Check(y.Load(old,1000)&&!y.BoardRead(1)&&y.OrderWon(1,0)==0,"сохранение версии 46 читается, доски с начала"); foreach(string broken in new[]{"","1","9:9999:5:5:5,,","x"}){ var z=new World(4); bool ok; try{ ok=z.Load(old+";orders="+broken,1000)||true; z.Tick(1/30f,still); }catch(Exception q){ ok=false; Console.WriteLine(q.GetType().Name+" «"+broken+"»"); } Check(ok,"испорченная запись «"+broken+"» игру не роняет"); }
      x.SetDay(21); Check(!x.BoardRead(1)&&x.OrdersLeft(1)==3&&x.BeastOf(1)==null&&x.Enemies.All(e=>!e.Wanted),"новый день: чистая доска, разыскиваемых нет"); }
    { var w=At(11); w.ReadBoard(0); w.ReadBoard(3); w.Won=true; Check(w.EnterCircle(),"вошли в новый круг"); Check(!w.BoardRead(0)&&!w.BoardRead(3)&&w.Enemies.All(e=>!e.Wanted),"новый круг: доски чистые"); w.ReadBoard(0); Check(w.BeastOf(0)!=null&&w.BeastOf(0).Wanted,"и работают снова"); }
    // разыскиваемый в бою и мёртвый
    { var w=At(12); var def=w.OrderAt(0,2).Prey; foreach(var e in w.Enemies)if(e.Def==def&&!e.Tower){ e.Alive=false; e.RespawnLeft=1; e.Revived=0; } w.ReadBoard(0); var b=w.BeastOf(0); Check(b!=null&&!b.Alive&&!b.Wanted,"все убиты: разыскиваемый ещё вернётся"); for(int i=0;i<90;i++)w.Tick(1/30f,still); Check(b.Alive&&b.Wanted,"вернулся разыскиваемым");
      w=At(12); foreach(var e in w.Enemies)if(e.Def==def&&!e.Tower){ e.Alive=false; e.RespawnLeft=9; e.Revived=e.Def.PerDay; } w.ReadBoard(0); Check(w.BeastOf(0)==null&&w.OrderPrey(0,2)==null,"возрождений на сегодня нет: зверь будет завтра"); }
    { var w=At(13); int extra=0; for(int l=0;l<lands;l++)w.ReadBoard(l); foreach(var e in w.Enemies)if(e.Wanted)extra+=e.RevivesLeft>e.Def.PerDay?1:0; Check(extra==0&&w.Enemies.Count(e=>e.Wanted)==lands,"у разыскиваемых возрождений столько же, их ровно "+lands); }
    return fails; }
}
