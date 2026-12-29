using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Жители посёлков расходятся на дорожках, болтают при встрече и нигде не застревают.</summary>
static class Meets {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly System.Reflection.BindingFlags Own=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static void Put(World w,V2 at){ foreach(var u in w.Party)u.Pos=at; var tr=(List<V2>)typeof(World).GetField("trail",Own).GetValue(w); tr.Clear(); tr.Add(at); }
  public static int All(){
    for(int land=0;land<6;land++){ int hits=0,inside=0,talks=0,alone=0,stuck=0,wall=0,jump=0; double outside=0,speaking=0; float close=9; var jobs=new int[3]; int twitch=0;
      for(int seed=1;seed<=3;seed++){ var w=new World(seed); w.OpenGates=9; Put(w,new V2(0,-4)); var h=new Hamlet(w.Map,land,seed*7); w.Lit[h.Hearth]=true; w.Beaten[h.Master.Id]=1;
        var on=new bool[3,3]; var still=new float[3]; var was=h.Folk.Select(d=>d.Pos).ToArray(); var home=h.Folk.Select(_=>true).ToArray(); var with=new Dweller[3]; var work=new bool[3]; var face=new V2[3]; var bent=new int[3]; var sign=new float[3];
        for(int i=0;i<18000;i++){ h.Tick(1/30f,w);
          for(int a=0;a<3;a++){ var d=h.Folk[a]; if(d.Inside){home[a]=true;still[a]=0;with[a]=null;continue;} outside+=1/30.0; if(!home[a]&&V2.Dist(d.Pos,was[a])>.16f)jump++; home[a]=false;
            if(d.Pace>0&&V2.Dist(d.Pos,h.Porch)>1.2f&&V2.Dist(w.Map.Resolve(d.Pos,.25f,w.Map.Gates.Count,Content.Vips.Length),d.Pos)>.02f)wall++;
            if(d.Works||d.With!=null||V2.Dist(d.Pos,was[a])>.004f)still[a]=0; else { still[a]+=1/30f; if(still[a]>4){stuck++;still[a]=0; if(Environment.GetEnvironmentVariable("SHOW")!=null)Console.WriteLine($"  стоит {d.Trade} {d.Pos.x-h.Porch.x:0.00},{d.Pos.y-h.Porch.y:0.00} от крыльца, бежит {d.Flees}, здоровается {d.Greets}, рядом "+string.Join(" ",h.Folk.Where(q=>q!=d&&!q.Inside).Select(q=>$"{q.Trade} {q.Pos.x-d.Pos.x:0.00},{q.Pos.y-d.Pos.y:0.00} дело {q.Works} болтает {q.With!=null} стоп {(d.Stop==null?-1:V2.Dist(d.Stop.At,d.Pos)):0.0}"))); } } was[a]=d.Pos;
            { float turn=face[a].x*d.Dir.y-face[a].y*d.Dir.x; if(d.Pace>0&&Math.Abs(turn)>.35f){ if(sign[a]*turn<0&&i-bent[a]<12){ twitch++; if(Environment.GetEnvironmentVariable("TW")!=null&&twitch<25)Console.WriteLine($"  {i} {d.Trade} {d.Pos.x-h.Porch.x:0.00},{d.Pos.y-h.Porch.y:0.00} был {face[a].x:0.00},{face[a].y:0.00} стал {d.Dir.x:0.00},{d.Dir.y:0.00} "+string.Join(" ",h.Folk.Where(q=>q!=d&&!q.Inside).Select(q=>$"{q.Trade} {q.Pos.x-d.Pos.x:0.00},{q.Pos.y-d.Pos.y:0.00}")) + $" цель {(d.Stop==null?-1:V2.Dist(d.Stop.At,d.Pos)):0.00}"); } bent[a]=i; sign[a]=turn; } face[a]=d.Dir; } // резкие повороты туда и обратно меньше чем за полсекунды
            if(d.Works&&!work[a])jobs[a]++; work[a]=d.Works;
            if(d.With!=null){ speaking+=1/30.0; if(with[a]==null)talks++; if(d.With.With!=d)alone++; } with[a]=d.With;
            for(int b=a+1;b<3;b++){ var o=h.Folk[b]; if(o.Inside)continue; float r=V2.Dist(d.Pos,o.Pos); bool door=V2.Dist(d.Pos,h.Door)<.9f||V2.Dist(o.Pos,h.Door)<.9f; if(door)continue; close=Math.Min(close,r); bool hit=r<.3f; if(hit){inside++; if(!on[a,b]){hits++; if(Environment.GetEnvironmentVariable("SHOW")!=null)Console.WriteLine($"  близко {d.Trade}+{o.Trade} {r:0.00} у крыльца {d.Pos.x-h.Porch.x:0.00},{d.Pos.y-h.Porch.y:0.00} / {o.Pos.x-h.Porch.x:0.00},{o.Pos.y-h.Porch.y:0.00} темп {d.Pace} {o.Pace}");}} on[a,b]=hit; } } } }
      Check(hits==0&&wall<=20&&jump==0,Content.Hamlets[land].Name+": прошли сквозь друг друга "+hits+" раз, "+(inside/30.0).ToString("0.0")+" с, ближе всего "+close.ToString("0.00")+" м, в стене "+wall+", рывков "+jump);
      Check(stuck<=1&&alone==0&&twitch<200&&jobs.All(j=>j>25),"  дел "+string.Join(" ",jobs)+", застряли "+stuck+", разговоров "+talks/2+", в разговоре "+(100*speaking/outside).ToString("0")+"% времени, без пары "+alone+", дёрнулись "+twitch); }
    return fails; }
}
