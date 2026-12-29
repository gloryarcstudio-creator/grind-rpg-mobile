using System; using System.Linq; using Ember.Core;

/// <summary>Закрывают ли бойцы друг друга в кадре. Камера смотрит сверху и чуть с юга, поэтому бок о бок двое помещаются в метре, а друг за другом нужно два. Печатает бот в конце круга.</summary>
static class Heap {
  static readonly float[] time=new float[3],hid=new float[3]; static float lead,leadTime; static readonly float[] gaps=new float[3];
  /// <summary>Какая доля второго закрыта первым.</summary>
  static float Over(V2 a,V2 b){ float x=Math.Max(0,1-Math.Abs(a.x-b.x)/.95f),y=Math.Max(0,1-Math.Abs(a.y-b.y)/2f); return x*y; }
  public static void See(World w,float dt){ if(w.Dead||w.IsTitan||w.Party.Count<3) return; bool ranks=(bool)typeof(World).GetField("inRanks",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(w); int k=ranks?0:w.Party[0].Moving?1:2;
    for(int i=0;i<w.Party.Count;i++){ float most=0,near=9; for(int j=0;j<w.Party.Count;j++) if(j!=i){ most=Math.Max(most,Over(w.Party[j].Pos,w.Party[i].Pos)); near=Math.Min(near,V2.Dist(w.Party[j].Pos,w.Party[i].Pos)); } time[k]+=dt; gaps[k]+=near*dt; if(most>.3f) hid[k]+=dt; if(i==0&&k==0){ leadTime+=dt; if(most>.3f) lead+=dt; } } }
  public static string Say(){ var n=new[]{"в бою","на ходу","стоя"}; return "закрыты своими: "+string.Join(", ",Enumerable.Range(0,3).Select(k=>$"{n[k]} {hid[k]/Math.Max(1,time[k])*100:0}% (до соседа {gaps[k]/Math.Max(1,time[k]):0.00} м)"))+$", ведущий в бою {lead/Math.Max(1,leadTime)*100:0}%"; }
}
