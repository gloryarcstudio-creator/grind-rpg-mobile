using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Местность строится рядами по двенадцать метров: деревья, стены, камни, цветы и мостовая одного ряда собираются в общие куски.
    /// До начала игры готовы только ряды вокруг отряда, остальные достраиваются по дороге, понемногу в каждом кадре и задолго до того,
    /// как попадут на экран. Поэтому игра открывается быстрее, а земли, куда отряд ещё не дошёл, не занимают память.
    /// </summary>
    public partial class Scenery
    {
        /// <summary>Ряд поперёк карты. Items — номера предметов из stock, Lo и Hi — докуда они тянутся с юга на север.</summary>
        class Row { public readonly List<int> Items = new List<int>(); public float Lo, Hi; public bool Done; }

        /// <summary>За столько метров до отряда ряд начинают строить без спешки.</summary>
        const float Ahead = 68;
        /// <summary>Предмет стоит в своём ряду, но крона или стена выходит за край.</summary>
        const float Spill = 5;
        /// <summary>Доля секунды в кадре, которую можно потратить на дальний ряд.</summary>
        const float RowSlice = 0.0025f;

        readonly System.Diagnostics.Stopwatch rowClock = new System.Diagnostics.Stopwatch();
        List<Prop> stock;
        Row[] rows;
        int firstRow, laying;
        IEnumerator<float> work;

        static int RowOf(float y) { return Mathf.FloorToInt((y + 100) / ChunkSize); }
        /// <summary>Стоит ли это место в том ряду, который сейчас собирают.</summary>
        bool Here(V2 at) { return Mathf.Clamp(RowOf(at.y), firstRow, firstRow + rows.Length - 1) == laying; }

        /// <summary>Место, по которому предмет приписан к ряду: у поделок вдоль дороги это середина.</summary>
        static V2 Anchor(Prop p) { return p.Kind == PropKind.Wayside ? (p.A + p.B) * 0.5f : p.A; }

        /// <summary>Решает, что где стоит, и раскладывает по рядам. Сами модели ещё не нужны.</summary>
        void Plan()
        {
            stock = new List<Prop>(world.Map.Props);
            // Лес за границей карты — просто декорация
            for (int i = 0; i < 420; i++)
            {
                float side = i % 2 == 0 ? -1 : 1, y = Map.MinY - 8 + MeshKit.Hash(i * 5) * (Map.MaxY - Map.MinY + 18), wall = Map.SideX(y, side), x = side * (wall + 1.9f + MeshKit.Hash(i * 5 + 1) * (Map.MaxX + 6 - wall));
                int zone = Map.ZoneOf(new V2(x, y));
                var kind = zone == 0 ? (i % 3 == 0 ? PropKind.Pine : PropKind.Tree) : zone == 1 ? (i % 3 == 0 ? PropKind.Pine : PropKind.Rock) : zone == 2 ? PropKind.SnowPine : zone == 5 ? (i % 7 < 3 ? PropKind.DeadTree : i % 7 < 5 ? PropKind.Yew : i % 7 == 5 ? PropKind.Grave : PropKind.Rock) : zone == 4 ? (i % 7 < 3 ? PropKind.Charred : i % 7 < 5 ? PropKind.Basalt : i % 7 == 5 ? PropKind.LavaRock : PropKind.Obsidian) : i % 7 < 3 ? PropKind.Palm : i % 7 < 5 ? PropKind.SandRock : i % 7 == 5 ? PropKind.Cactus : PropKind.Pillar;
                if (zone == 4 && Melt(x, y) > 0.2f) continue; // река течёт и за границей карты
                stock.Add(new Prop { Kind = kind, A = new V2(x, y), B = new V2(x, y), Scale = 1.1f + MeshKit.Hash(i) * 0.6f, Turn = i * 40 });
            }
            for (int row = 0; row < 5; row++)
                for (float x = Map.MinX - 1; x < Map.MaxX + 1; x += 2.5f)
                {
                    int n = row * 100 + (int)(x * 3) + 500;
                    float dice = MeshKit.Hash(n * 5 + 3), at = x + row % 2 * 1.2f + MeshKit.Hash(n * 5 + 1) * 1.6f, off = MeshKit.Hash(n * 5 + 2) * 1.4f;
                    bool south = row < 3;
                    float y = south ? Map.LineY(0, at) - 2.1f - row * 2.1f - off : Map.LineY(6, at) + 2.6f + (row - 3) * 2.6f + off;
                    var kind = south ? (dice < 0.62f ? PropKind.Tree : dice < 0.85f ? PropKind.Pine : PropKind.Bush) : dice < 0.4f ? PropKind.DeadTree : dice < 0.85f ? PropKind.Yew : PropKind.Grave;
                    stock.Add(new Prop { Kind = kind, A = new V2(at, y), B = new V2(at, y), Scale = 0.95f + MeshKit.Hash(n) * 0.5f, Turn = n * 47 });
                }

            firstRow = RowOf(Map.LineY(0, 0) - 14);
            rows = new Row[RowOf(Map.LineY(6, 0) + 14) - firstRow + 1];
            for (int i = 0; i < rows.Length; i++) rows[i] = new Row { Lo = (firstRow + i) * ChunkSize - 100, Hi = (firstRow + i + 1) * ChunkSize - 100 };
            for (int i = 0; i < stock.Count; i++)
            {
                Prop p = stock[i];
                Row row = rows[Mathf.Clamp(RowOf(Anchor(p).y) - firstRow, 0, rows.Length - 1)];
                row.Items.Add(i);
                row.Lo = Mathf.Min(row.Lo, Mathf.Min(p.A.y, p.B.y));
                row.Hi = Mathf.Max(row.Hi, Mathf.Max(p.A.y, p.B.y));
            }
        }

        /// <summary>Сколько рядов между этими местами ещё не построено.</summary>
        int Bare(float from, float to)
        {
            int n = 0;
            foreach (Row r in rows) if (!r.Done && r.Hi + Spill > from && r.Lo - Spill < to) n++;
            return n;
        }

        /// <summary>Ближний к отряду ряд, который ещё не построен, или -1.</summary>
        int Next(float from, float to, float near)
        {
            int best = -1;
            float least = 1e9f;
            for (int i = 0; i < rows.Length; i++)
            {
                Row r = rows[i];
                if (r.Done || r.Hi + Spill <= from || r.Lo - Spill >= to) continue;
                float far = Mathf.Abs((r.Lo + r.Hi) * 0.5f - near);
                if (far < least) { least = far; best = i; }
            }
            return best;
        }

        /// <summary>Делает ещё кусочек работы. false — между этими местами всё готово.</summary>
        bool Step(float from, float to, float near)
        {
            if (work == null)
            {
                int next = Next(from, to, near);
                if (next < 0) return false;
                laying = firstRow + next;
                work = Raise(rows[next]);
            }
            if (!work.MoveNext()) work = null;
            return true;
        }

        /// <summary>Всё, что видно между этими местами, должно стоять уже в этом кадре: после переноса отряда или когда камера смотрит вдаль.</summary>
        public void Reveal(float from, float to)
        {
            while (Bare(from, to) > 0) Step(from, to, (from + to) * 0.5f);
        }

        /// <summary>Понемногу достраивает то, к чему отряд подходит.</summary>
        void Approach(float y)
        {
            if (Models.Coming) return;
            rowClock.Reset();
            rowClock.Start();
            while (Step(y - Ahead, y + Ahead, y) && rowClock.Elapsed.TotalSeconds < RowSlice) { }
        }

        /// <summary>Собирает один ряд. Останавливается часто, чтобы в игре хватало долей кадра.</summary>
        IEnumerator<float> Raise(Row row)
        {
            var chunks = new Dictionary<int, MeshKit>();
            var hot = new Dictionary<int, MeshKit>();
            var dark = new Dictionary<int, MeshKit>();
            var casters = new Dictionary<int, MeshKit>();
            for (int i = 0; i < row.Items.Count; i++)
            {
                if (i % 2 == 1) yield return 0;
                Stand(stock[row.Items[i]], row.Items[i] + 2, chunks, hot, casters, dark);
            }
            yield return 0;
            for (var part = Landmarks(chunks, hot, casters, dark); part.MoveNext();) yield return 0;
            foreach (var m in dark.Values)
            {
                yield return 0;
                GameObject s = Gfx.Make("spots", m.Build("spots"), Gfx.Flat, root, false).gameObject;
                s.SetActive(Quality.Spots);
                spots.Add(s);
            }
            foreach (var m in casters.Values)
            {
                yield return 0;
                MeshRenderer s = Gfx.Make("shades", m.Build("shades"), Gfx.Leaves, root, false);
                s.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly;
                s.gameObject.isStatic = true;
            }
            foreach (var m in chunks.Values) { yield return 0; Mesh whole = m.Build("walls"); yield return 0; Still(Gfx.Make("walls", whole, Gfx.Firm, root)); }
            foreach (var m in hot.Values) { yield return 0; Mesh whole = m.Build("walls"); yield return 0; Still(Gfx.Make("walls", whole, Gfx.Solid, root)); }
            var plain = new Dictionary<int, MeshKit>();
            var glow = new Dictionary<int, MeshKit>();
            for (var part = Decor(plain, glow); part.MoveNext();) yield return 0;
            foreach (var m in plain.Values) { yield return 0; Mesh whole = m.Build("decor"); yield return 0; Still(Gfx.Make("decor", whole, Gfx.Firm, root)); }
            foreach (var m in glow.Values) { yield return 0; Mesh whole = m.Build("crystals"); yield return 0; Still(Gfx.Make("crystals", whole, Gfx.Solid, root)); }
            row.Done = true;
        }

        /// <summary>Ставит один предмет: деревья отдельно, остальное вливается в куски своего ряда.</summary>
        void Stand(Prop p, int seed, Dictionary<int, MeshKit> chunks, Dictionary<int, MeshKit> hot, Dictionary<int, MeshKit> casters, Dictionary<int, MeshKit> dark)
        {
            if (p.Kind == PropKind.Portal || p.Kind == PropKind.Oasis || p.Kind == PropKind.Hoard || p.Kind == PropKind.Altar || p.Kind == PropKind.Folk || p.Kind == PropKind.Lava || p.Kind == PropKind.Bridge || p.Kind == PropKind.Standard || p.Kind == PropKind.Brazier || p.Kind == PropKind.SoulTree || p.Kind == PropKind.Spire || p.Kind == PropKind.Pond || p.Kind == PropKind.Relic) return; // их строят классы Portal, Hoards, Altar, Villagers, Grove, Spire и методы Water(), Ground(), Heat(), Landmarks()
            if (p.Kind == PropKind.Fence || p.Kind == PropKind.Wall || p.Kind == PropKind.IceWall || p.Kind == PropKind.SandWall || p.Kind == PropKind.BasaltWall || p.Kind == PropKind.GraveWall) { LongWall(Chunk(p.Kind == PropKind.BasaltWall || p.Kind == PropKind.GraveWall ? hot : chunks, p.A), Chunk(casters, p.A), p, seed); return; }
            if (p.Kind == PropKind.Palisade) { int land = Map.ZoneOf(p.A); Palisade(Chunk(land >= 4 ? hot : chunks, p.A), Chunk(casters, p.A), p, seed, Yards[land]); return; }
            if (p.Kind == PropKind.Wayside)
            {
                V2 mid = (p.A + p.B) * 0.5f;
                StaticModel thing = Models.Env(p.Model);
                // Фонари, угли и огоньки светятся только в этом материале
                bool lit = System.Array.IndexOf(shining, p.Model) >= 0 || p.Model.StartsWith("house") || p.Model.StartsWith("board");
                Merge(lit ? hot : chunks, casters, mid, Quaternion.Euler(0, p.Turn, 0), 1, thing);
                Spots.Still(Chunk(dark, mid), mid, Mathf.Min(p.Model.StartsWith("house") ? 2 : 1.5f, thing.Radius) * 1.1f);
                return;
            }
            string file = File(p, seed);
            if (p.Kind == PropKind.Tree) Chunk(chunks, p.A).At(Gfx.W(p.A), Quaternion.Euler(0, p.Turn, 0), p.Scale).Add(Coat("leafbed" + file.Substring(4), seed, true));
            float size = p.Scale * (p.Kind == PropKind.Pine || p.Kind == PropKind.SnowPine ? 0.95f : 1f);
            StaticModel model = Models.Env(file), shade = Models.Shade(file);
            if (shade != null && (p.Kind <= PropKind.Bush || p.Kind == PropKind.Palm || p.Kind == PropKind.Yew)) model = Coat(file, seed, p.Kind == PropKind.Yew);
            bool fiery = p.Kind >= PropKind.Basalt && p.Kind < PropKind.Palisade || p.Kind == PropKind.Kiln || p.Kind == PropKind.Grave || p.Kind == PropKind.DeadTree || p.Kind == PropKind.Crypt || p.Kind == PropKind.Tower || p.Kind == PropKind.Shack || p.Kind == PropKind.Booty && Map.ZoneOf(p.A) % 4 == 1 || p.Kind == PropKind.Booty && Map.ZoneOf(p.A) == 4;
            if (shade == null)
            {
                // Камни, шатры и обломки вливаются в общий кусок местности: сотня вызовов превращается в десяток
                Merge(fiery ? hot : chunks, casters, p.A, Quaternion.Euler(0, p.Turn, 0), size, model);
                Spots.Still(Chunk(dark, p.A), p.A, model.Radius * size * 1.25f);
                if (p.Kind == PropKind.Forge || p.Kind == PropKind.Kiln) Kindle(p.Kind == PropKind.Forge ? "fire_forge" : "fire_kiln", root, Gfx.W(p.A), Quaternion.Euler(0, p.Turn, 0), size);
                return;
            }
            // Тают только кроны: у скалы с дырой видно, что внутри она пустая
            bool tree = p.Kind == PropKind.Tree || p.Kind == PropKind.Pine || p.Kind == PropKind.SnowPine || p.Kind == PropKind.Palm || p.Kind == PropKind.Yew || p.Kind == PropKind.DeadTree || p.Kind == PropKind.Charred;
            MeshRenderer r = Gfx.Make("prop", model.Mesh, fiery ? tree ? Gfx.Embers : Gfx.Solid : tree ? Gfx.Leaves : Gfx.Firm, root);
            r.transform.position = Gfx.W(p.A);
            r.transform.rotation = Quaternion.Euler(0, p.Turn, 0);
            r.transform.localScale = Vector3.one * size;
            r.gameObject.isStatic = true;
            if (shade != null)
            {
                // Тень отбрасывает лёгкий двойник: в ней не видно, сколько на дереве листьев.
                // Двойники соседних деревьев склеены, поэтому тени целого леса рисуются за несколько вызовов
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                Chunk(casters, p.A).At(r.transform.position, r.transform.rotation, size).Add(shade);
            }
            Spots.Still(Chunk(dark, p.A), p.A, model.Radius * size * 1.25f);
        }

        /// <summary>Живой огонь в горне, плавильне, чашах моста и на шесте знамени: такие же рисованные листы, как у костра (Flame.cs).</summary>
        public static void Kindle(string fire, Transform parent, Vector3 at, Quaternion turn, float size)
        {
            Transform t = new GameObject(fire).transform;
            t.SetParent(parent, false);
            t.localPosition = at;
            t.localRotation = turn;
            t.localScale = Vector3.one * size;
            float phase = MeshKit.Hash(Mathf.RoundToInt(at.x * 7 + at.z * 31)) * 0.5f;
            if (fire == "fire_bridge") for (int i = 0; i < 4; i++) Flame.Bowl(t, new Vector3(i % 2 == 0 ? -1.76f : 1.76f, 0.96f, i < 2 ? -2.72f : 2.72f), 0.32f, 0.95f, Flame.Warm, phase + i * 0.27f);
            else if (fire == "fire_pole") Flame.Bowl(t, new Vector3(0, 3.0f, 0), 0.30f, 0.90f, Flame.Warm, phase);
            else if (fire == "fire_forge") Flame.Bowl(t, new Vector3(-0.04f, 0.58f, 0.10f), 0.36f, 0.52f, Flame.Warm, phase);
            else Flame.Bowl(t, new Vector3(-0.01f, 0.14f, 1.04f), 0.36f, 0.66f, Flame.Warm, phase);
        }
    }
}
