using System; using System.Collections.Generic; using System.Linq; using System.Reflection; using Ember.Core;

/// <summary>Как враги гонятся за отрядом и сколько отряд идёт без дела. Печатает бот в конце круга.</summary>
static class Chase {
  static float angry,stuck,time,busy,idle,longest; static V2 idleAt; static int episodes,lost,met; static readonly HashSet<Enemy> on=new HashSet<Enemy>(); static readonly Dictionary<int,int> where=new Dictionary<int,int>(); static readonly List<float> gaps=new List<float>();
  static readonly BindingFlags F=BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public; static readonly FieldInfo L=typeof(Enemy).GetField("Lost",F),D=typeof(Enemy).GetField("Deaf",F);
  public static void See(World w,float dt){ if(w.Dead) return; time+=dt; bool any=false;
    foreach(var e in w.Enemies){ if(e.Def.Static||e.Def.Boss||e.Tower) continue; bool now=e.Alive&&e.Angry; if(now){ angry+=dt; if((float)L.GetValue(e)>.4f&&V2.Dist(e.Pos,w.Pos)>e.Def.Radius+e.Def.Range+1){ stuck+=dt; int k=(int)Math.Round(e.Pos.y/4)*4; where[k]=(where.ContainsKey(k)?where[k]:0)+1; } if(on.Add(e)) episodes++; any=true; } else if(on.Remove(e)&&e.Alive&&(float)D.GetValue(e)>11) lost++; }
    any|=w.Enemies.Any(e=>e.Alive&&e.Def.Boss&&e.Angry)||w.Events.Any(v=>v.Type==Ev.EnemyHit); if(any){ busy+=dt; if(idle>0)gaps.Add(idle); if(idle>longest){ longest=idle; idleAt=w.Pos; } idle=0; } else idle+=dt; }
  public static string Say()=>$"погонь {episodes}, бросили у стены {lost}, топтались {stuck/Math.Max(1,angry)*100:0.0}% погони (где: {string.Join(" ",where.OrderByDescending(s=>s.Value).Take(6).Select(s=>s.Key+"×"+s.Value))}); в деле {busy/Math.Max(1,time)*100:0}% времени, пауз дольше 10 с {gaps.Count(g=>g>10)}, дольше 20 с {gaps.Count(g=>g>20)}, самая долгая {longest:0} с у ({idleAt.x:0},{idleAt.y:0})";
}
