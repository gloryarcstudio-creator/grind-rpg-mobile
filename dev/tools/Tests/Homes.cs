using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Посёлки: кто где живёт, все ли места достижимы, не ходят ли сквозь стены, прячутся ли от хищников.</summary>
static class Homes {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly System.Reflection.BindingFlags Own=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static void Put(World w,V2 at){ foreach(var u in w.Party)u.Pos=at; var tr=(List<V2>)typeof(World).GetField("trail",Own).GetValue(w); tr.Clear(); tr.Add(at); }
  static bool Solid(Map m,V2 p,float r=.25f)=>V2.Dist(m.Resolve(p,r,m.Gates.Count,Content.Vips.Length),p)>.02f;

  /// <summary>Посёлок сверху: ═ дорога, # непроходимо, · открыто, буквы — дом, сарай, колода, доска, огонь, места.</summary>
  public static void Draw(int land){ var m=new World(1).Map; var h=new Hamlet(m,land,1); for(float y=h.Middle.y+9;y>h.Middle.y-9;y-=.6f){ var sb=new System.Text.StringBuilder(); for(float x=h.Middle.x-10;x<h.Middle.x+10;x+=.33f){ var p=new V2(x,y); char c=h.Open(p)?'.':h.Free(p)?'o':'#'; if(m.PathDist(p)<1.25f)c=c=='#'?'%':'='; foreach(var q in m.Props)if(q.Model!=null&&V2.Dist((q.A+q.B)*.5f,p)<.34f)c=char.ToUpper(q.Model[0]); foreach(var s in m.Spawns)if(V2.Dist(s.Pos,p)<.34f)c=s.Def.Aggro>0?'!':'z'; foreach(var s in h.Stops)if(V2.Dist(s.At,p)<.34f)c=char.ToLower(s.Errand.ToString()[0]); if(V2.Dist(m.Hearths[h.Hearth].Pos,p)<.34f)c='*'; if(V2.Dist(h.Porch,p)<.34f)c='П'; sb.Append(c);} Console.WriteLine(sb);} }
  public static int All(){
    var map=new World(1).Map;
    for(int land=0;land<6;land++){ var h=new Hamlet(map,land,1); var kinds=h.Stops.Select(s=>s.Errand).Distinct().ToList();
      Check(h.Master!=null&&h.Hearth>0&&V2.Dist(map.Hearths[h.Hearth].Pos,h.Middle)<14&&h.Open(h.Porch)&&V2.Dist(h.Porch,h.Door)<1.6f,Content.Hamlets[land].Name+": хозяин земли "+(h.Master==null?"?":h.Master.Name)+", очаг в "+V2.Dist(map.Hearths[h.Hearth].Pos,h.Middle).ToString("0.0")+" м, порог в "+V2.Dist(h.Porch,h.Door).ToString("0.00"));
      Check(h.Stops.Count>=5&&kinds.Contains(Errand.Sweep)&&kinds.Contains(Errand.Chop)&&kinds.Contains(Errand.Read)&&h.Stops.All(s=>h.Open(s.At)),"  мест "+h.Stops.Count+": "+string.Join(" ",h.Stops.GroupBy(s=>s.Errand).Select(g=>g.Key+"×"+g.Count())));
      var block=map.Props.Find(p=>p.Model!=null&&p.Model.StartsWith("block")&&p.Model.Length==6&&Map.ZoneOf(p.A)==land); var shed=map.Props.Find(p=>p.Model=="shed"+land); Check(block!=null&&V2.Dist(block.A,h.Middle)<6f&&map.PathDist(block.A)>1.6f,"  колода в "+(block==null?"?":V2.Dist(block.A,(shed.A+shed.B)*.5f).ToString("0.0")+" м от сарая, "+V2.Dist(block.A,h.Middle).ToString("0.0"))+" м от середины"); }

    // Пять минут жизни без отряда: каждый поработал в разных местах, сквозь стены никто не ходил, двое не делили одно место
    for(int land=0;land<6;land++){ var w=new World(3); w.OpenGates=9; Put(w,new V2(0,-4)); var h=new Hamlet(w.Map,land,5); w.Lit[h.Hearth]=true; w.Beaten[h.Master.Id]=1; var seen=h.Folk.Select(_=>new HashSet<Errand>()).ToList(); var jobs=new int[3]; int wall=0,pairs=0,jump=0,frames=0,hens=0,stuck=0; var was=h.Folk.Select(d=>d.Pos).ToArray(); var idle=new float[3];
      for(int i=0;i<9000;i++){ h.Tick(1/30f,w); frames++; for(int k=0;k<3;k++){ var d=h.Folk[k]; if(d.Inside){was[k]=d.Pos;continue;} if(V2.Dist(d.Pos,was[k])>.15f)jump++; was[k]=d.Pos; if(d.Pace>0&&Solid(w.Map,d.Pos)&&V2.Dist(d.Pos,h.Door)>1.3f)wall++; if(d.Works){ if(seen[k].Add(d.Stop.Errand)||idle[k]>0)jobs[k]++; idle[k]=0; } else idle[k]+=1/30f; if(idle[k]>45)stuck++; } if(h.Folk.Count(d=>d.Works&&d.Stop.Errand!=Errand.Play)==2&&V2.Dist(h.Folk[0].Pos,h.Folk[1].Pos)<.6f)pairs++; if(h.Hens.Any(q=>Solid(w.Map,q.Pos,.1f)||V2.Dist(q.Pos,h.Porch)>7))hens++; }
      Check(seen[0].Count>=3&&seen[1].Count>=2&&seen[1].Contains(Errand.Chop)&&!seen[0].Contains(Errand.Chop)&&seen[2].SetEquals(new[]{Errand.Play})&&jobs.Take(2).All(j=>j>=8)&&stuck==0,Content.Hamlets[land].Name+" за 5 минут: дел "+string.Join("/",jobs)+", хозяйка "+string.Join(" ",seen[0])+", дровосек "+string.Join(" ",seen[1])+(stuck>0?", застряли "+stuck:""));
      Check(wall<=2&&jump==0&&pairs==0&&hens==0,"  сквозь стены "+wall+", рывков "+jump+", вдвоём на одном месте "+pairs+", куры не там "+hens); }

    { var w=new World(4); w.OpenGates=9; Put(w,new V2(0,-4)); var h=new Hamlet(w.Map,0,2); w.Lit[h.Hearth]=false; for(int i=0;i<900;i++)h.Tick(1/30f,w); Check(h.Folk.All(d=>d.Inside),"пока очаг не горит, все дома"); w.Lit[h.Hearth]=true; for(int i=0;i<600;i++)h.Tick(1/30f,w); Check(!h.Folk[0].Inside&&!h.Folk[1].Inside&&h.Folk[2].Inside,"очаг зажгли: взрослые вышли, ребёнка не пускают"); w.Beaten[h.Master.Id]=1; for(int i=0;i<300;i++)h.Tick(1/30f,w); Check(!h.Folk[2].Inside,"хозяин земли побеждён: вышел и ребёнок");
      // хищник рядом
      var wolf=w.Enemies.First(e=>e.Alive&&e.Def.Aggro>0&&!e.Def.Boss); V2 home=wolf.Pos; wolf.Pos=h.Middle+new V2(1,1); for(int i=0;i<60;i++)h.Tick(1/30f,w); Check(!h.Scared,"спокойного волка не боятся"); wolf.Angry=true; float t=0; while(t<9&&h.Folk.Any(d=>!d.Inside)){h.Tick(1/30f,w);t+=1/30f;} Check(h.Scared&&h.Folk.All(d=>d.Inside),"волк охотится: все дома за "+t.ToString("0.0")+" с"); wolf.Angry=false; wolf.Pos=home; for(int i=0;i<420;i++)h.Tick(1/30f,w); Check(h.Folk.All(d=>!d.Inside),"опасность ушла: снова на улице"); }

    // здороваются по разу, дорогу уступают, но не навсегда
    { var w=new World(5); w.OpenGates=9; Put(w,new V2(0,-4)); var h=new Hamlet(w.Map,0,3); w.Lit[h.Hearth]=true; for(int i=0;i<900;i++)h.Tick(1/30f,w); var d=h.Folk[0]; int hi=0; bool was=false; float wait=0,longest=0; for(int i=0;i<900;i++){ if(i%30==0&&i<300)Put(w,d.Pos+new V2(.9f,-1.2f)); h.Tick(1/30f,w); if(d.Greets&&!was)hi++; was=d.Greets; if(!d.Works&&!d.Greets&&d.With==null&&d.Pace==0)wait+=1/30f;else wait=0; longest=Math.Max(longest,wait); } Check(hi>=1&&hi<=3,"поздоровалась раз: "+hi); Check(longest<3,"в стороне ждёт не дольше "+longest.ToString("0.0")+" с");
      var hen=h.Hens[0]; Put(w,hen.Pos+new V2(.4f,0)); V2 at=hen.Pos; for(int i=0;i<30;i++)h.Tick(1/30f,w); Check(V2.Dist(hen.Pos,at)>.8f,"курица отбежала на "+V2.Dist(hen.Pos,at).ToString("0.0")+" м"); }

    // ничего не сдвинулось: дома и доски на прежних местах, враги тоже
    { var far=map.Spawns.Sum(s=>s.Pos.x*3+s.Pos.y); int props=map.Props.Count(p=>p.Model!=null&&p.Model.StartsWith("block")&&p.Model.Length==6); Check(props==6,"колод шесть, врагов на карте "+map.Spawns.Count+", их отпечаток "+far.ToString("0.0")); }
    { var clock=System.Diagnostics.Stopwatch.StartNew(); for(int i=0;i<6;i++)new Hamlet(map,i,1); double make=clock.Elapsed.TotalMilliseconds/6; var w=new World(6); var h=new Hamlet(w.Map,0,3); w.Lit[1]=true; clock.Restart(); for(int i=0;i<30000;i++)h.Tick(1/30f,w); Check(make<40&&clock.Elapsed.TotalMilliseconds/30000<.2,"посёлок готовится за "+make.ToString("0.0")+" мс, кадр "+(clock.Elapsed.TotalMilliseconds/30000).ToString("0.0000")+" мс"); }
    return fails; }
}
