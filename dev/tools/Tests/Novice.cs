using System; using System.Collections.Generic; using System.Linq; using System.Threading.Tasks; using Ember.Core;

/// <summary>Новичок: идёт только за стрелкой задания. Сколько длится каждое задание, как низко падает здоровье и кто бьёт. novice [заданий] [игроков]</summary>
static class Novice {
  static readonly System.Reflection.MethodInfo MildM=typeof(World).GetMethod("Mild",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);
  public static List<(int dead,float low)> Run(int quests,int players,bool log){ var sum=new List<(int,float)>(); const float dt=1/30f; Preview.Pilot.Newbie=true; new World(0); var rows=new List<(int q,float time,float low,int dead,Dictionary<string,float> who)>[players];
    Parallel.For(0,players,new ParallelOptions{MaxDegreeOfParallelism=4},k=>{ var w=new World(k+1); w.SetDay(20+k); var p=new Preview.Pilot(w); var list=rows[k]=new List<(int,float,float,int,Dictionary<string,float>)>();
      float t=0,start=0,low=1; int dead=0,q=0; var who=new Dictionary<string,float>(); bool was=false; float hurtIn=0; var last5=new Dictionary<string,float>();
      while(q<quests&&t<3600){ t+=dt; w.Events.Clear(); if(w.Waiting!=null&&V2.Dist(w.Pos,w.Map.FolkAt(w.Waiting.Folk))<1.8f)w.EndTalk(w.Waiting.Folk);
        w.Tick(dt,p.Think(dt)); foreach(var e in w.Events) if(e.Type==Ev.PlayerHit&&e.Enemy!=null){ string id=e.Enemy.Def.Id; last5[id]=last5.GetValueOrDefault(id)+e.Value/w.MaxHp; who[id]=who.TryGetValue(id,out var x)?x+e.Value/w.MaxHp:e.Value/w.MaxHp; }
        foreach(var key in last5.Keys.ToList()) last5[key]*=1-dt/12; if(log&&k<6&&w.Hp/w.MaxHp<.45f&&hurtIn<=0){ hurtIn=15; w.QuestGoal(out var gg); lock(rows) Console.WriteLine($"    игрок {k+1} ранен {t/60:0.0}м задание {q} у {w.Pos.x:0.0},{w.Pos.y:0.0} шёл к {gg.x:0.0},{gg.y:0.0} ({p.Doing}) урон {w.HeroDamage(w.Party[0].Hero):0} {(w.Errand==null?"":w.Errand.Target+" "+w.ErrandCount+"/"+w.Errand.Count+" мирятся "+string.Join(" ",w.Enemies.Where(e=>e.Alive&&e.Def.Id==w.Errand.Target).Select(e=>$"{e.Home.x:0},{e.Home.y:0}:{((bool)MildM.Invoke(w,new object[]{e})?1:0)}")))} злые: {string.Join(" ",w.Enemies.Where(e=>e.Alive&&e.Angry).Select(e=>$"{e.Def.Id}@{e.Home.x:0},{e.Home.y:0}"))}"); } hurtIn-=dt; low=Math.Min(low,w.Hp/w.MaxHp); if(w.Dead&&!was){ dead++; if(log) lock(rows){ var boss=w.Enemies.First(e=>e.Def.Id=="bear"); Console.WriteLine($"  игрок {k+1} пал {t/60:0.0}м задание {q} у {w.Pos.x:0},{w.Pos.y:0} ({p.Doing}) hp {w.MaxHp:0} урон {w.HeroDamage(w.Party[0].Hero):0} шаг {(w.Errand==null?"-":w.Errand.Kind+" "+w.Errand.Target)} готовность {(w.CurrentQuest.Target=="bear"?w.ReadyFor(boss):0):0.00} били {string.Join(" ",last5.OrderByDescending(x=>x.Value).Take(3).Select(x=>x.Key+" "+(x.Value*100).ToString("0")))}"); } } was=w.Dead;
        if(w.Quest!=q){ list.Add((q,t-start,low,dead,who)); if(log&&k==0) Console.WriteLine($"{t/60:0.0}м задание {q} hp {w.MaxHp:0} урон {w.HeroDamage(w.Party[0].Hero):0}"); q=w.Quest; start=t; low=1; dead=0; who=new Dictionary<string,float>(); } } });
    for(int i=0;i<quests;i++){ var r=rows.SelectMany(l=>l.Where(x=>x.q==i)).ToList(); if(r.Count==0){ sum.Add((0,1)); continue; } sum.Add((r.Sum(x=>x.dead),r.Average(x=>x.low))); if(!log) continue; var who=new Dictionary<string,float>(); foreach(var x in r) foreach(var h in x.who) who[h.Key]=who.GetValueOrDefault(h.Key)+h.Value/r.Count;
      Console.WriteLine($"{i,2} {Content.Quests[i].Title,-20} {r.Average(x=>x.time),5:0} с (до {r.Max(x=>x.time):0})  здоровье падает до {r.Average(x=>x.low)*100,3:0}% (худшее {r.Min(x=>x.low)*100:0}%)  гибелей {r.Sum(x=>x.dead)}/{r.Count}  бьют: {string.Join(", ",who.OrderByDescending(x=>x.Value).Take(4).Select(x=>$"{x.Key} {x.Value*100:0}%"))}"); } return sum; }

  /// <summary>Набор first: первые шесть заданий по силам тому, кто просто идёт за стрелкой.</summary>
  public static int Check(){ int bad=0; void C(bool ok,string what){ if(!ok) bad++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
    var w=new World(1); var fire=w.Map.Hearths[1].Pos;
    var worse=w.Enemies.Where(e=>e.Def.Aggro>0&&e.Def.Damage>0&&e.Def.Id!="boar"&&!e.Def.Boss&&!e.Bare&&!e.Tower&&!e.Raid&&V2.Dist(e.Home,fire)<9).Select(e=>e.Def.Id).ToList();
    C(worse.Count==0,"by the second hearth lives nobody worse than a boar "+string.Join(" ",worse));
    var r=Run(6,24,false);
    C(r.Take(5).Sum(x=>x.dead)<=1,"the first five quests kill nobody: "+string.Join(" ",r.Select(x=>x.dead)));
    C(r[5].dead<=3,"the bear beats no more than one of eight: "+r[5].dead);
    C(r[1].low>.7f,"the way to the first cage is quiet: "+r[1].low.ToString("0.00"));
    C(r[4].low<.8f,"and the wolves still bite: "+r[4].low.ToString("0.00")); return bad; }
}
