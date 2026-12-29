#if PILOT || TESTS
// Игрок-автомат для проверочной сборки (PILOT=1 ./build.sh): ведёт отряд, как человек пальцем, а окна открывает и закрывает tools/play.js.
using System; using System.Collections.Generic; using System.Linq; using Ember.Core;
#if PILOT
using System.Runtime.InteropServices.JavaScript;
#endif

namespace Preview {
  class Pilot {
    readonly World w; readonly Route way; readonly V2[] steps = new V2[40];
    Enemy target; float retarget, stuck, side = 1, sideT; V2 last; bool resting; public string Doing = "";
    /// <summary>Новичок: идёт только туда, куда ведёт жёлтая стрелка задания, и бьёт ближайшего зверя у цели. NEWBIE=1 node play.js …</summary>
    public static bool Newbie;
    public Pilot(World world) { w = world; way = new Route(w.Map); }
    float Dps(Enemy e) => w.Party.Sum(u => w.HeroDamage(u.Hero) * e.Def.Versus(u.Hero.Type) / u.Hero.Cooldown) * 1.07f;
    float TimeTo(Enemy e) => e.MaxHp / Dps(e);
    float Pain(Enemy e) => Math.Max(e.Damage * Content.MinHit, e.Damage - w.Armor(e.Def.Hits)) / (e.Def.Cooldown + .35f);
    bool Safe(Enemy e) {
      if (e.Def.Boss && !e.Tower) return w.ReadyFor(e) >= 1;
      if (e.Def.Damage <= 0) return !w.Enemies.Any(g => g != e && g.Alive && g.Def.Damage > 0 && V2.Dist(g.Pos, e.Pos) < g.Def.Aggro + 1 && !Safe(g));
      if (e.Def.Den > 0) { var men = w.Map.Dens.First(d => d.Men.Contains(e.Index)).Men.Select(i => w.Enemies[i]).Where(x => x.Alive).ToList(); return (men.Sum(Pain) * .62f - w.Regen) * men.Sum(TimeTo) < w.MaxHp * .8f; }
      return (Pain(e) * (e.Def.Boss ? 1.05f : 1.5f) - w.Regen) * TimeTo(e) < w.MaxHp * .72f; }
    float Worth(Enemy e) {
      if (e.Def.Hero != null) { string who = w.HeroOf(e); return w.CopiesOf(who) == 0 ? 400 : w.Team.Contains(who) ? Content.Hero(who).Damage * 5 * Content.CircleReward(w.Circle) : 0; }
      float gem = e.Def.Gem > 0 && !w.Gems[e.Def.Gem - 1] ? 250 * (Map.ZoneOf(e.Home) + 1) : 0;
      switch (e.Gives) { case Stat.Hp: return gem + e.Amount; case Stat.Regen: return gem + e.Amount * 14; case Stat.Speed: return gem + (w.Speed < 7 ? 4 : 0); case Stat.Armor: case Stat.Cover: case Stat.Ward: return gem + 7 * e.Amount; case Stat.Crit: case Stat.Edge: return gem + 40; default: return gem + (w.Party.Any(u => (int)u.Hero.Type == (int)e.Gives - 2) ? e.Amount * 5 : 0); } }
    public V2 Think(float dt) {
      if (w.Dead) { target = null; return new V2(0, 0); }
      if (w.Hp < w.MaxHp * .4f) resting = true; if (w.Hp > w.MaxHp * .95f) resting = false;
      V2 goal = w.Pos; float stop = .2f; var q = w.CurrentQuest; retarget -= dt;
      var slam = w.Enemies.FirstOrDefault(e => e.SlamWarn > 0 && V2.Dist(e.SlamAt, w.Pos) < World.SlamRadius + .3f);
      var hot = w.Hazards.Where(h => h.Covers(w.Pos)).OrderBy(h => h.Warn).FirstOrDefault();
      if (slam != null) { Doing = "slam"; goal = w.Pos + (w.Pos - slam.SlamAt).Norm * 3 + new V2(.3f, 0); }
      else if (hot != null) { Doing = "hot"; V2 r = w.Pos - hot.Pos; goal = w.Pos + (r.Len < .1f ? new V2(1, 0) : r.Norm) * 3; }
      else if (resting && (target == null || !target.Def.Boss || w.Hp < w.MaxHp * .3f)) { Doing = "rest"; goal = w.Map.Hearths[Enumerable.Range(0, w.Lit.Length).Where(i => w.Lit[i]).OrderBy(i => V2.Dist(w.Map.Hearths[i].Pos, w.Pos)).First()].Pos; stop = 2; }
      else if (w.GemsReady) { Doing = "altar"; goal = w.Map.Altar; stop = 1; }
      else if (w.Waiting != null && (Newbie || !w.InCombat)) { Doing = "talk"; goal = w.Map.FolkAt(w.Waiting.Folk); stop = 1.4f; }
      else if (q != null && q.Kind == QuestKind.LightHearth) { Doing = "light"; goal = w.Map.Hearths[int.Parse(q.Target)].Pos; stop = 1.5f; }
      else if (w.Errand != null && w.Errand.Kind == StepKind.Shrine && w.QuestGoal(out var holy)) { Doing = "shrine"; goal = holy; }
      else if (w.RaidLand >= 0 && w.RaidStage != RaidStage.Leave && w.Enemies.Where(e => e.Raid && e.Alive).OrderBy(e => V2.Dist(e.Pos, w.Pos)).FirstOrDefault() is Enemy thug) { Doing = "raid"; target = thug; goal = thug.Pos; stop = thug.Def.Radius + 1.2f; }
      else {
        if (target == null || !target.Alive || retarget < 0) { retarget = 3; target = null; float best = 0;
          if (Newbie && w.QuestGoal(out var lead)) target = w.Enemies.Where(e => e.Alive && !w.Closed(e) && V2.Dist(e.Pos, lead) < 2.5f).OrderBy(e => V2.Dist(e.Pos, lead)).FirstOrDefault();
          if (target == null) foreach (var e in w.Enemies) { if (!e.Alive || w.Closed(e) || Map.ZoneOf(e.Home) > w.OpenGates || !Safe(e)) continue; float v = (q != null && q.Kind == QuestKind.KillId && (q.Target == e.Def.Id || w.Wanted(e)) ? 3000 : Worth(e)) / (TimeTo(e) + V2.Dist(e.Pos, w.Pos) / w.Speed + 1); if (v > best) { best = v; target = e; } } }
        Doing = target == null ? "idle" : target.Def.Id;
        if (target != null) { goal = target.Pos; stop = target.Def.Radius + 1.2f; } }
      V2 dir = new V2(0, 0);
      if (V2.Dist(goal, w.Pos) > stop) { dir = (goal - w.Pos).Norm; if (slam == null && hot == null) { w.Aim(way, goal); if (way.Trace(w.Pos, steps, 1f) > 0) dir = (steps[0] - w.Pos).Norm; } }
      stuck += dt; if (stuck > .5f) { if (dir.Len > 0 && V2.Dist(last, w.Pos) < .4f) { sideT = .7f; side = -side; } last = w.Pos; stuck = 0; }
      if (sideT > 0 && dir.Len > 0) { sideT -= dt; dir = (dir * .35f + new V2(-dir.y, dir.x) * side).Norm; }
      return dir; }
  }
}
#if PILOT
namespace UnityEngine {
  /// <summary>Как ходят бойцы в кадре: сколько раз в минуту они разворачиваются и туда-сюда меняют шаг на стойку и насколько ноги бегут не с той скоростью, с какой движется тело.</summary>
  static class Legs {
    static readonly SortedDictionary<string, int> pairs = new SortedDictionary<string, int>(); static readonly SortedDictionary<string, string> feet = new SortedDictionary<string, string>();
    class One { public float Face, Phase, Turned = 9, Swapped = 9; public object Gait; public Ember.Core.V2 At; public float Base; public string Last; }
    static readonly Dictionary<object, One> all = new Dictionary<object, One>(); static readonly float[] time = new float[4], slip = new float[4], walked = new float[4]; static readonly int[] turns = new int[4], swaps = new int[4];
    const System.Reflection.BindingFlags F = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public;
    static object Get(object o, string n) { for (var t = o.GetType(); t != null; t = t.BaseType) { var f = t.GetField(n, F); if (f != null) return f.GetValue(o); } return null; }
    static void Actor(int kind, object a, Ember.Core.V2 at, float dt) {
      if (a == null) return; float face = (float)Get(a, "facing"), phase = (float)Get(a, "gaitTime"); var gait = (Ember.Game.Clip)Get(a, "gait"); One o;
      if (!all.TryGetValue(a, out o)) { var m = Get(a, "model"); float k = (float)Get(a, "size") * (float)Get(m, "RootScale"); feet[kind + " " + ((Ember.Game.Actor)a).Go.name] = $"шаг {((Ember.Game.Clip)Get(a, "walk")).Stride * k:0.00} бег {((Ember.Game.Clip)Get(a, "run")).Stride * k:0.00}"; all[a] = new One { Base = face, Face = face, Phase = phase, Gait = gait, At = at }; return; }
      float moved = Ember.Core.V2.Dist(at, o.At); if (moved > 1.5f) { o.Face = face; o.Phase = phase; o.Gait = gait; o.At = at; return; }
      time[kind] += dt; o.Turned += dt; o.Swapped += dt; 
      float big = Mathf.DeltaAngle(o.Base, face);
      if (Mathf.Abs(big) > 80) { if (o.Turned < .8f) turns[kind]++; o.Turned = 0; o.Base = face; }
      if (gait != (Ember.Game.Clip)o.Gait) { if (o.Swapped < .35f) { swaps[kind]++; string k = kind + " " + o.Last + ">" + gait.Name; int n; pairs.TryGetValue(k, out n); pairs[k] = n + 1; } o.Last = ((Ember.Game.Clip)o.Gait).Name + ">" + gait.Name; o.Swapped = 0; }
      float legs = 0; if (gait.Stride > .05f && gait == (Ember.Game.Clip)o.Gait) { float d = phase - o.Phase; if (d < 0) d += gait.Time; var model = Get(a, "model"); legs = d * gait.Stride * (float)Get(a, "size") * (float)Get(model, "RootScale"); }
      if (moved > .2f * dt || legs > .2f * dt) { slip[kind] += Mathf.Abs(legs - moved); walked[kind] += Mathf.Max(moved, legs); }
      o.Face = face; o.Phase = phase; o.Gait = gait; o.At = at; }
    public static void See(float dt) { var g = Engine.GameOf; var w = Engine.Field; if (g == null || w.Dead) return; var heroes = (System.Collections.IDictionary)Get(g, "heroes"); var foes = (System.Collections.IList)Get(g, "enemies");
      for (int i = 0; i < w.Party.Count; i++) if (!(i == 0 && w.IsTitan)) Actor(i == 0 ? 0 : 1, heroes[w.Party[i]], w.Party[i].Pos, dt); if (w.Buddy != null) Actor(2, Get(g, "pet"), w.Buddy.Pos, dt);
      foreach (var e in w.Enemies) if (e.Alive && e.Angry && !e.Def.Static && !e.Def.Rooted && foes[e.Index] != null) Actor(3, foes[e.Index], e.Pos, dt); }
    public static string Say() { var n = new[] { "ведущий", "бойцы", "питомец", "враги" }; var s = ""; for (int k = 0; k < 4; k++) s += $"{n[k]}: {time[k]:0} с, вертится {turns[k] / Math.Max(1, time[k]) * 60:0.0}, семенит {swaps[k] / Math.Max(1, time[k]) * 60:0.0} в минуту, ноги мимо {slip[k] / Math.Max(1, walked[k]) * 100:0}%\n"; foreach (var p in pairs) if (p.Value > 1) s += p.Key + "=" + p.Value + "; "; s += "\n"; foreach (var p in feet) s += p.Key + " " + p.Value + "; "; return s; }
  }
  /// <summary>Видно ли того, кто бьёт отряд: где на экране враг в миг удара и сколько времени в кадре весь бой.</summary>
  static class Seen {
    static readonly Dictionary<Ember.Core.Enemy, float> wind = new Dictionary<Ember.Core.Enemy, float>(); static readonly int[,] blows = new int[2, 5]; static readonly float[] heap = new float[20], full = new float[30]; static string Part(float[] a) { float n = 0, sum = 0; for (int i = 0; i < a.Length; i++) { n += a[i]; sum += i * a[i]; } float left = n * .1f; int top = a.Length - 1; while (top > 0 && (left -= a[top]) > 0) top--; return $"{sum / Mathf.Max(n, .1f):0.0}, в худшую десятую часть времени от {top}"; } static float fight, whole, lastX = -1, swim, fast, turnAt; static int turns, going; static readonly SortedDictionary<string, int> who = new SortedDictionary<string, int>();
    static int Where(Ember.Core.Enemy e) { var v = Preview_Cam.WorldToViewportPoint(Ember.Game.Gfx.W(e.Pos, .6f)); return v.x < .02f || v.x > .98f ? 1 : v.y < .02f || v.y > .98f ? 2 : v.y > .86f ? 3 : v.y < .1f ? 4 : 0; }
    static Camera Preview_Cam => Engine.Cam;
    public static void See(float dt) { var w = Engine.Field; if (w.Dead) return; bool any = false, all = true; int many = 0, bars = 0;
      foreach (var e in w.Enemies) { if (!e.Alive || !e.Angry || e.Damage <= 0 || Ember.Core.V2.Dist(e.Pos, w.Pos) > 9) { wind.Remove(e); continue; }
        any = true; many++; int at = Where(e); if (at != 0) all = false; float was; wind.TryGetValue(e, out was); wind[e] = e.Windup;
        if (was > 0 && e.Windup <= 0) { int far = e.Def.Range > 2.5f ? 1 : 0; blows[far, at]++; if (at != 0) { int n; who.TryGetValue(e.Def.Id, out n); who[e.Def.Id] = n + 1; } } }
      float x = Preview_Cam.WorldToViewportPoint(Ember.Game.Gfx.W(w.Pos, .6f)).x; if (lastX < 0 || Mathf.Abs(x - lastX) > .2f) { lastX = turnAt = x; }
      swim += Mathf.Abs(x - lastX); fast = Mathf.Max(fast, Mathf.Abs(x - lastX) / dt); int go = x > turnAt + .05f ? 1 : x < turnAt - .05f ? -1 : 0; if (go != 0) { if (going != 0 && go != going) turns++; going = go; turnAt = x; } else if (going > 0 && x > turnAt || going < 0 && x < turnAt) turnAt = x; lastX = x;
      if (any) { foreach (var e in w.Enemies) if (e.Alive && !e.Under && Where(e) != 1 && Where(e) != 2) bars++; heap[Mathf.Min(many, 19)] += dt; full[Mathf.Min(bars, 29)] += dt; fight += dt; if (all) whole += dt; } }
    public static string Say() { var s = ""; for (int f = 0; f < 2; f++) { int n = 0; for (int i = 0; i < 5; i++) n += blows[f, i]; s += (f == 0 ? "ближние" : "\nдальние") + $": ударов {n}, видно {blows[f, 0]}, за краем сбоку {blows[f, 1]}, за верхом или низом {blows[f, 2]}, под верхними табличками {blows[f, 3]}, под нижними кнопками {blows[f, 4]}"; }
      s += $"\nдерётся сразу врагов в среднем {Part(heap)}; всего зверей на экране {Part(full)}"; s += $"\nбой {fight:0} с, все враги на виду {100 * whole / Mathf.Max(1, fight):0} %; ведущий на экране ездит вбок: туда-сюда {60 * turns / Mathf.Max(1, fight):0.0} раз в минуту боя, быстрее всего {100 * fast:0} % ширины в секунду\n"; foreach (var k in who) s += k.Key + " " + k.Value + "; "; return s; }
  }
  public static partial class Engine {
    static Preview.Pilot pilot; static World piloted;
    /// <summary>Играет сам столько секунд, но останавливается, когда на экране открылось окно, разговор или праздник.</summary>
    [JSExport] public static void Newbie(bool on) { Preview.Pilot.Newbie = on; }
    [JSExport] public static string LegsSay() => Legs.Say();
    [JSExport] public static string SightSay() => Seen.Say();
    /// <summary>Кто где стоит: свои, питомец, враги рядом. Для tools/c180.js.</summary>
    [JSExport] public static string Spots() { var w = W; var o = new System.Text.StringBuilder(); System.Action<string, Ember.Core.V2> add = (k, at) => { var v = Ember.Game.Gfx.W(at, 0); o.Append(k + "," + v.x.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture) + "," + v.z.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture) + " "); };
      for (int i = 0; i < w.Party.Count; i++) add(i == 0 ? "lead" : "mate", w.Party[i].Pos); if (w.Buddy != null) add("pet", w.Buddy.Pos); int n = 0; foreach (var e in w.Enemies) if (e.Alive && Ember.Core.V2.Dist(e.Pos, w.Pos) < 9) { add(e.Angry ? "foe" : "beast", e.Pos); if (e.Angry && Ember.Core.V2.Dist(e.Pos, w.Pos) < 5) n++; } return n + "|" + o; }
    internal static object GameOf => Updates.Count > 0 ? Updates[0] : null; internal static World Field => W;
    [JSExport] public static string Play(float seconds) {
      if (piloted != W) { piloted = W; pilot = new Preview.Pilot(W); }
      const float dt = 1 / 30f; float t = 0; var h = HudOf;
      while (t < seconds) { t += dt; V2 d = pilot.Think(dt); Axis(d.x, d.y); Step(dt); Legs.See(dt); Seen.See(dt); if (h.WindowOpen || h.TalkFolk >= 0) break; }
      Axis(0, 0); return t.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture) + " " + pilot.Doing; }
  }
}
#endif
#endif
