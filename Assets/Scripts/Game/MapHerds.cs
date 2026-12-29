using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Стаи на большой карте. Раньше каждый зверь был точкой, и карту засыпало одинаковым красным горохом.
    /// Теперь одна стая это один кружок: лицо зверя и характеристика, которую даёт победа над ним.
    /// </summary>
    public partial class Hud
    {
        /// <summary>Звери одного вида, что живут рядом.</summary>
        class Herd
        {
            public readonly List<Enemy> All = new List<Enemy>();
            public Pin Pin;
            /// <summary>Где стая живёт на самом деле и где стоит её кружок, в единицах листа.</summary>
            public Vector2 Home, Spot;
            /// <summary>Поперечник кружка: роща, руда и стая, которой сейчас нет, мельче остальных.</summary>
            public float Size;
            public Enemy One { get { return All[0]; } }
        }

        /// <summary>Звери дальше этого друг от друга уже две разные стаи.</summary>
        const float HerdReach = 7;
        /// <summary>Размер кружка и насколько он может отойти от стаи, чтобы не закрыть соседей.</summary>
        const float ChipSize = 42, ChipSmall = 32, ChipDrift = 56;

        /// <summary>Дно кружка: тёмная морда должна читаться.</summary>
        static readonly Color RimRed = MeshKit.Hex(0xA65A4E), RimCream = MeshKit.Hex(0x7F97A8), RimLeaf = MeshKit.Hex(0x4C6B45);

        /// <summary>Характеристика, которую ищут на карте: её стаи крупнее, остальные бледнеют.</summary>
        Stat? sought;

        /// <summary>У лагерей, клеток, хранителей, боссов и VIP-зон свои метки, остальные звери ходят стаями.</summary>
        static bool InHerd(Enemy e) { return !e.Bare && !e.Tower && !e.Raid && !e.Def.Boss && e.Def.Hero == null && e.Def.Gem == 0 && e.Def.Den == 0 && e.Def.Vip == 0; }

        List<Herd> Herds()
        {
            var herds = new List<Herd>();
            foreach (var e in world.Enemies)
            {
                if (!InHerd(e)) continue;
                Herd mine = null;
                foreach (var h in herds)
                {
                    if (h.One.Def != e.Def || h.One.Gives != e.Gives) continue;
                    foreach (var o in h.All) if (V2.Dist(o.Home, e.Home) < HerdReach) { mine = h; break; }
                    if (mine != null) break;
                }
                if (mine == null) herds.Add(mine = new Herd());
                mine.All.Add(e);
            }
            herds.RemoveAll(h => !h.All.Exists(e => Map.Atlas.Seen(e.Home)));
            foreach (var h in herds) h.Size = h.One.Def.Rooted || !h.All.Exists(e => e.Alive) ? ChipSmall : ChipSize;
            return herds;
        }

        /// <summary>Клетки, самоцветы и сундуки, что стоят вплотную, чуть расходятся. Очаги, боссы и ворота остаются точно на месте.</summary>
        void Loosen(int from)
        {
            const float drift = 24;
            int n = pins.Count - from;
            var home = new Vector2[n];
            var spot = new Vector2[n];
            for (int i = 0; i < n; i++) home[i] = spot[i] = new Vector2(pins[from + i].At.x, pins[from + i].At.y) * Metre;
            for (int round = 0; round < 20; round++)
                for (int i = 0; i < n; i++)
                {
                    Pin p = pins[from + i];
                    if (p.Broad > 0 || p.Rooted) continue;
                    Vector2 off = spot[i] - home[i];
                    for (int k = 0; k < n; k++) if (k != i && pins[from + k].Broad <= 0) off += Apart(spot[i] - spot[k] - new Vector2(0, pins[from + k].Lift - p.Lift), p.Half + pins[from + k].Half - 2, i - k) * 0.4f;
                    if (off.magnitude > drift) off *= drift / off.magnitude;
                    spot[i] = home[i] + off;
                }
            for (int i = 0; i < n; i++) pins[from + i].At = new V2(spot[i].x, spot[i].y) * (1 / Metre);
        }

        /// <summary>Ставит кружки стай. Значки и их имена важнее: кружки расходятся с ними и друг с другом. from — с какой метки начинаются значки.</summary>
        void Chips(int from)
        {
            var herds = Herds();
            var fixedPins = pins.GetRange(from, pins.Count - from);
            foreach (var h in herds)
            {
                V2 mid = new V2();
                foreach (var e in h.All) mid += e.Home;
                mid = mid * (1f / h.All.Count);
                h.Home = h.Spot = new Vector2(mid.x, mid.y) * Metre;
            }
            const float edge = SheetWide * 0.5f - 2;
            // Дальше этого кружок не отходит, поэтому соседей хватает найти один раз
            var icons = new List<Vector3>[herds.Count];
            var words = new List<Sign>[herds.Count];
            var mates = new List<int>[herds.Count];
            for (int i = 0; i < herds.Count; i++)
            {
                float half = herds[i].Size * 0.5f;
                icons[i] = new List<Vector3>();
                mates[i] = new List<int>();
                foreach (var p in fixedPins)
                {
                    if (p.Broad > 0) continue;
                    var at = new Vector2(p.At.x * Metre, p.At.y * Metre + p.Lift);
                    float want = half + p.Half + 1;
                    if ((herds[i].Home - at).magnitude < want + ChipDrift) icons[i].Add(new Vector3(at.x, at.y, want));
                }
                words[i] = signs.FindAll(s => Mathf.Abs(s.Spot.x - herds[i].Home.x) < s.Wide + half + ChipDrift && Mathf.Abs(s.Spot.y - herds[i].Home.y) < SignHalf + half + ChipDrift);
                for (int k = 0; k < herds.Count; k++) if (k != i && (herds[i].Home - herds[k].Home).magnitude < half + herds[k].Size * 0.5f + 1 + ChipDrift * 2) mates[i].Add(k);
            }
            for (int round = 0; round < 60; round++)
                for (int i = 0; i < herds.Count; i++)
                {
                    Herd h = herds[i];
                    float half = h.Size * 0.5f;
                    Vector2 push = (h.Home - h.Spot) * 0.08f;
                    foreach (var p in icons[i]) push += Apart(h.Spot - new Vector2(p.x, p.y), p.z, i) * 0.7f;
                    foreach (var s in words[i]) push += Off(h.Spot - s.Spot, s.Wide, half) * 0.6f;
                    foreach (int k in mates[i]) push += Apart(h.Spot - herds[k].Spot, half + herds[k].Size * 0.5f + 1, i - k) * 0.5f;
                    Vector2 off = h.Spot + push - h.Home;
                    if (off.magnitude > ChipDrift) off *= ChipDrift / off.magnitude;
                    h.Spot = h.Home + off;
                    h.Spot.x = Mathf.Clamp(h.Spot.x, half - edge, edge - half);
                }
            foreach (var h in herds) h.Pin = Chip(h);
        }

        /// <summary>Насколько разойтись двум кружкам. turn решает, куда шагнуть, если они легли точно друг на друга.</summary>
        static Vector2 Apart(Vector2 d, float want, int turn)
        {
            float far = d.magnitude;
            if (far >= want) return Vector2.zero;
            if (far < 0.5f) return new Vector2(turn % 2 == 0 ? 1 : -1, 0.6f) * (want * 0.5f);
            return d * ((want - far) / far);
        }

        Pin Chip(Herd h)
        {
            Enemy e = h.One;
            bool here = h.All.Exists(o => o.Alive);
            Pin p = Put(new V2(h.Spot.x, h.Spot.y) * (1 / Metre), h.Size, 0, () => HerdCard(h), sheetDots);
            p.Gives = e.Gives;
            if (e.Def.Rooted) FaceGrove(p.Look, h.Size, e, here);
            else FaceChip(p.Look, h.Size, e, here);
            Enemy odd = h.All.Find(o => o.Alive && o.Habit != Habit.None);
            if (odd != null) Ui.Icn(Content.HabitOf(odd.Habit).Icon, p.Look, C, new Vector2(-0.34f, 0.34f) * h.Size, 22);
            if (h.All.Exists(o => o.Alive && o.Haunted)) Ui.Icn("soul", p.Look, C, new Vector2(0.36f, 0.4f) * h.Size, 28);
            return p;
        }

        /// <summary>Кружок зверя: лицо, ободок и в углу характеристика за победу. На карте он одного размера, на листе новой земли крупнее.</summary>
        static void FaceChip(Transform at, float size, Enemy e, bool here)
        {
            float k = size / ChipSize;
            Color rim = e.Def.Rooted ? Ui.Leaf : e.Def.Damage > 0 ? DotRed : Ui.Cream, back = e.Def.Rooted ? RimLeaf : e.Def.Damage > 0 ? RimRed : RimCream;
            Ui.Pic("circle", at, C, Vector2.zero, Vector2.one * size, Ui.Ink);
            Ui.Pic("circle", at, C, Vector2.zero, Vector2.one * (size - 4 * k), here ? rim : Ui.Grey);
            Ui.Pic("circle", at, C, Vector2.zero, Vector2.one * (size - 9 * k), here ? back : Ui.Panel);
            Ui.Icn(e.Def.Rooted ? "chop" : FoeFace(e.Def), at, C, Vector2.zero, size - (e.Def.Rooted ? 13 : 4) * k).color = here ? Color.white : Dim;
            var corner = new Vector2(0.34f, -0.34f) * size;
            Ui.Pic("circle", at, C, corner, new Vector2(24, 24) * k, Ui.Ink);
            Ui.Icn(Ui.StatIcon(e.Gives), at, C, corner, 20 * k);
        }

        /// <summary>Роща или руда: только то, что она даёт, на зелёном. Топор на каждой лишь пестрил карту.</summary>
        static void FaceGrove(Transform at, float size, Enemy e, bool here)
        {
            Ui.Pic("circle", at, C, Vector2.zero, Vector2.one * size, Ui.Ink);
            Ui.Pic("circle", at, C, Vector2.zero, Vector2.one * (size - 4), here ? Ui.Leaf : Ui.Grey);
            Ui.Pic("circle", at, C, Vector2.zero, Vector2.one * (size - 8), here ? RimLeaf : Ui.Panel);
            Ui.Icn(Ui.StatIcon(e.Gives), at, C, Vector2.zero, size - 9).color = here ? Color.white : Dim;
        }

        Card HerdCard(Herd h)
        {
            Enemy e = h.One, near = null;
            int here = 0, later = 0;
            float next = 1e9f;
            foreach (var o in h.All)
            {
                later += o.RevivesLeft;
                if (!o.Alive) { if (o.RevivesLeft > 0) next = Mathf.Min(next, o.RespawnLeft); continue; }
                here++;
                if (near == null || V2.Dist(o.Pos, world.Pos) < V2.Dist(near.Pos, world.Pos)) near = o;
            }
            var c = new Card { Icon = e.Def.Rooted ? "chop" : FoeFace(e.Def), Title = e.Def.Name + (h.All.Count > 1 ? " ×" + h.All.Count : ""), Goal = near != null ? near.Pos : e.Home };
            c.Say(Ui.StatIcon(e.Gives), Ui.Amount(e.Gives, e.Amount) + (e.Def.Rooted ? Lang.T(", если срубить") : Lang.T(" за победу")), Ui.Gold);
            Fight(c, e.Def);
            c.Say("heart", Lang.T("Здоровье ") + Ui.Num(e.MaxHp));
            if (here > 0) c.Say(e.Def.Rooted ? "check" : "paw", Lang.T("На месте: ") + here, Ui.Green);
            else { c.Tint = Dim; if (later > 0) c.Say("clock", Lang.T("Вернётся через ") + Ui.Clock(next), Ui.Cream); }
            c.Say("moon", later > 0 ? (e.Def.Rooted ? Lang.T("Вырастет ещё: ") : Lang.T("Вернётся сегодня: ")) + later : Lang.T("Вернётся завтра"));
            int souls = 0;
            foreach (var o in h.All) if (o.Alive && o.Haunted) souls++;
            if (souls > 0) c.Say("soul", Lang.T("Одержимых: ") + souls, SoulInk);
            Enemy odd = h.All.Find(o => o.Alive && o.Habit != Habit.None);
            if (odd != null) c.Say(Content.HabitOf(odd.Habit).Icon, World.Called(odd), Fx.HabitColor(odd.Habit));
            return Reachable(c);
        }

        /// <summary>Ряд характеристик под сводкой земли: нажал, и на карте видно, кто её даёт.</summary>
        void Seekers(int zone)
        {
            var stats = new List<Stat>();
            foreach (var p in pins) if (p.Gives.HasValue && Core.Map.ZoneOf(p.At) == zone && !stats.Contains(p.Gives.Value)) stats.Add(p.Gives.Value);
            if (stats.Count == 0) return;
            stats.Sort((a, b) => ((int)a).CompareTo((int)b));
            var low = new Vector2(0, 0);
            Ui.Label(Lang.T("Кто даёт"), cardBox, low, new Vector2(76, 34), new Vector2(110, 30), 18, Ui.Cream, TextAnchor.MiddleLeft, false);
            float step = Mathf.Min(58, (SheetWide - 150) / stats.Count);
            for (int i = 0; i < stats.Count; i++)
            {
                Stat s = stats[i];
                bool on = sought == s;
                var b = Ui.Btn("seek " + s, cardBox, low, new Vector2(150 + step * (i + 0.5f), 34), new Vector2(step - 6, 50), on ? Ui.Blue : Ui.Panel, () => { Click(); sought = on ? (Stat?)null : s; Shine(); ShowLandCard(zone); });
                Ui.Icn(Ui.StatIcon(s), b.targetGraphic.transform, C, Vector2.zero, 36);
            }
        }

        /// <summary>Выделяет стаи с нужной характеристикой.</summary>
        void Shine()
        {
            foreach (var p in pins)
            {
                if (!p.Gives.HasValue) continue;
                p.Zoom = !sought.HasValue ? 1 : p.Gives == sought ? 1.3f : 0.55f;
                if (p.Zoom > 1) p.Look.SetAsLastSibling();
            }
            sheetDrawn = -999;
        }
    }
}
