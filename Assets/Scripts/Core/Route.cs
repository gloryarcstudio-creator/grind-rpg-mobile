using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>
    /// Дорога к цели в обход стен, воды и деревьев. Поле расстояний считается от цели один раз,
    /// а сама дорожка потом берётся из него каждый кадр почти даром.
    /// </summary>
    public class Route
    {
        const float Cell = 0.8f, Body = 0.42f;
        const int Far = int.MaxValue;
        /// <summary>Западный край сетки: стены местами отходят наружу.</summary>
        const float West = Map.MinX - 3.2f;
        static readonly int W = (int)(-West * 2 / Cell) + 1, H = (int)((Map.MaxY - Map.MinY) / Cell) + 1;

        readonly Map map;
        /// <summary>Готовое поле и то, что считается сейчас.</summary>
        int[] cost = new int[W * H], work = new int[W * H];
        readonly sbyte[] open; // 0 ещё не смотрели, 1 пройти можно, -1 нельзя
        readonly Queue<int> queue = new Queue<int>();
        readonly V2[] close = new V2[40];
        V2 goal, next, stuckAt;
        int gates = -1, vip = -1, reach, start;
        bool ready, busy, blocked, stale;

        /// <summary>like — другая дорога по этой же карте: проверенные клетки у них общие, второй раз их никто не смотрит.</summary>
        public Route(Map map, Route like = null) { this.map = map; open = like == null ? new sbyte[W * H] : like.open; }

        /// <summary>Сколько новых клеток можно проверить за один вызов, если считаем частями: проверка в сто раз дольше шага по уже знакомым.</summary>
        const int Looks = 300;
        int looked;

        /// <summary>Клетки, на которых отряд заметят, и кого сейчас обходим: по биту на босса или лагерь.</summary>
        readonly bool[] wary = new bool[W * H];
        long shunned;
        /// <summary>Во сколько раз дороже шаг у них под носом: десять метров обхода лучше метра по их кругу, но если другой дороги нет, поведёт и там.</summary>
        const int WaryCost = 6;

        /// <summary>Каких боссов, какие лагеря и каких одиночек дорога обходит стороной, см. World.Aim.</summary>
        internal void Shun(List<Enemy[]> perils, long mask)
        {
            if (mask == shunned) return;
            shunned = mask;
            busy = blocked = walled = false;
            stale = true; // пока считается новое поле, дорожка идёт по прежнему
            Array.Clear(wary, 0, wary.Length);
            for (int k = 0; k < perils.Count; k++)
            {
                if ((mask & 1L << k) == 0) continue;
                foreach (var e in perils[k])
                {
                    float r = e.Def.Aggro + World.LordSpace;
                    // Перебираем только квадрат вокруг врага: лагерей двенадцать, и вся карта на каждого — это уже заметная пауза
                    int x0 = Clamp((int)((e.Home.x - r - West) / Cell), W), x1 = Clamp((int)((e.Home.x + r - West) / Cell) + 1, W);
                    int y0 = Clamp((int)((e.Home.y - r - Map.MinY) / Cell), H), y1 = Clamp((int)((e.Home.y + r - Map.MinY) / Cell) + 1, H);
                    for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) if (V2.Dist(Mid(x + y * W), e.Home) < r) wary[x + y * W] = true;
                }
            }
        }

        static int At(V2 p) { return Clamp((int)Math.Round((p.x - West) / Cell), W) + Clamp((int)Math.Round((p.y - Map.MinY) / Cell), H) * W; }
        static int Clamp(int v, int n) { return v < 0 ? 0 : v >= n ? n - 1 : v; }
        static V2 Mid(int i) { return new V2(West + i % W * Cell, Map.MinY + i / W * Cell); }

        bool Free(int i)
        {
            if (open[i] == 0) { looked++; V2 p = Mid(i); open[i] = (sbyte)(V2.Dist(map.Resolve(p, Body, gates, vip), p) < 0.05f ? 1 : -1); }
            return open[i] > 0;
        }

        /// <summary>
        /// Готовит поле до точки to. Повторный вызов с той же целью ничего не стоит.
        /// budget — сколько клеток обойти за один вызов: дорожка на земле считает поле за несколько кадров и до конца счёта
        /// ведёт по прежнему, чтобы картинка не дёргалась. Возвращает true, когда поле готово.
        /// </summary>
        public bool Aim(V2 from, V2 to, int openGates, int vipLevel, int budget = int.MaxValue)
        {
            if (openGates != gates || vipLevel != vip) { gates = openGates; vip = vipLevel; Array.Clear(open, 0, open.Length); ready = busy = blocked = walled = false; }
            int here = At(from);
            if (!busy)
            {
                if (ready && !stale && V2.Dist(to, goal) < 0.7f)
                {
                    if (cost[here] < Far || !Free(here)) return true; // отряд прижался к стене — поле тут ни при чём
                    if (blocked && V2.Dist(from, stuckAt) < 3) return true; // отсюда пути нет, это уже выяснили
                }
                Begin(here, to);
            }
            else if (V2.Dist(to, next) >= 0.7f) Begin(here, to);
            if (!Spread(budget)) return false;
            busy = false;
            int[] old = cost;
            cost = work;
            work = old;
            if (V2.Dist(goal, next) >= 0.7f) walled = false;
            goal = next;
            ready = true;
            exit.Clear();
            noExit = new V2(1e6f, 1e6f);
            blocked = cost[start] == Far;
            if (blocked) stuckAt = from;
            return true;
        }

        void Begin(int from, V2 to)
        {
            busy = true;
            stale = false;
            start = from;
            next = to;
            reach = Far;
            for (int i = 0; i < work.Length; i++) work[i] = Far;
            queue.Clear();
            int end = At(to);
            work[end] = 0;
            queue.Enqueue(end);
        }

        bool Spread(int budget)
        {
            bool whole = budget == int.MaxValue;
            looked = 0;
            while (queue.Count > 0)
            {
                if (budget-- <= 0 || !whole && looked > Looks) return false;
                int c = queue.Dequeue(), d = work[c];
                if (d > reach) continue;
                int x = c % W, y = c / W;
                for (int k = 0; k < 8; k++)
                {
                    int dx = k < 3 ? k - 1 : k < 5 ? (k - 3) * 2 - 1 : k - 6, dy = k < 3 ? -1 : k < 5 ? 0 : 1;
                    int nx = x + dx, ny = y + dy;
                    if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
                    int n = nx + ny * W, sum = d + (dx != 0 && dy != 0 ? 7 : 5) * (wary[n] ? WaryCost : 1);
                    if (sum >= work[n]) continue;
                    // У самой цели стенки не мешают: очаг и клетка сами стоят на клетках поля
                    bool near = V2.Dist(Mid(n), next) < 1.6f;
                    if (!near && !Free(n)) continue;
                    if (!near && dx != 0 && dy != 0 && (!Free(nx + y * W) || !Free(x + ny * W))) continue; // угол не срезаем
                    work[n] = sum;
                    queue.Enqueue(n);
                    if (n == start && sum < reach) reach = sum + 60 * (shunned != 0 ? 3 : 1); // чуть дальше отряда, чтобы не считать заново на каждом шагу
                }
            }
            return true;
        }

        /// <summary>
        /// Складывает в points точки дороги через каждые gap метров. Возвращает их число, 0 значит, что пути нет.
        /// steps — сколько клеток поля пройти: дорожке у ног хватает сорока, карте нужен весь путь.
        /// </summary>
        public int Trace(V2 from, V2[] points, float gap, int steps = 40)
        {
            if (!ready) return 0;
            V2[] cells = steps > close.Length ? new V2[steps] : close;
            int c = Nearest(from), n = 0;
            cells[n++] = from;
            if (c < 0)
            {
                // Отряд протиснулся в карман между камнями, куда поле не заходит: сначала выводим оттуда
                int at = Squeeze(from);
                if (at < 0) return 0;
                while (++at < exit.Count && n < cells.Length - 2) cells[n++] = exit[at];
                c = Nearest(cells[n - 1]);
                if (c < 0) return 0;
            }
            int fixedTo = n; // выход из кармана узкий, его не сглаживаем
            bool arrived = cost[c] == 0;
            while (n < cells.Length - 1 && !arrived)
            {
                int best = c, x = c % W, y = c / W;
                for (int dy = -1; dy <= 1; dy++)
                    for (int dx = -1; dx <= 1; dx++)
                    {
                        int nx = x + dx, ny = y + dy;
                        if (nx >= 0 && ny >= 0 && nx < W && ny < H && cost[nx + ny * W] < cost[best]) best = nx + ny * W;
                    }
                if (best == c) break;
                c = best;
                arrived = cost[c] == 0;
                cells[n++] = arrived ? goal : Mid(c);
            }
            // Сглаживаем ступеньки и снова отодвигаемся от препятствий
            for (int pass = 0; pass < 4; pass++)
            {
                V2 before = cells[fixedTo - 1];
                for (int i = fixedTo; i < n - 1; i++)
                {
                    V2 was = cells[i];
                    cells[i] = map.Resolve((before + was * 2 + cells[i + 1]) * 0.25f, Body, gates, vip);
                    before = was;
                }
            }
            int count = 0;
            float left = gap;
            for (int i = 1; i < n && count < points.Length; i++)
            {
                V2 a = cells[i - 1], d = cells[i] - a;
                float len = d.Len, at = left;
                while (at <= len && count < points.Length) { points[count++] = a + d * (at / len); at += gap; }
                left = at - len;
            }
            return count;
        }

        /// <summary>Выход из кармана шаг за шагом и точка, у которой его не нашлось.</summary>
        readonly List<V2> exit = new List<V2>();
        V2 noExit = new V2(1e6f, 1e6f);
        /// <summary>Отряд на просторе, а дороги нет: заперта сама цель. Искать выход на каждом шагу незачем.</summary>
        bool walled;
        const float Pace = 0.3f, Pocket = 6;

        /// <summary>
        /// Ищет, как выйти из кармана: пробует шагать во все стороны так же, как ходит отряд, пока не окажется у клетки,
        /// от которой дорога уже есть. Возвращает место отряда на найденном выходе, -1 — выхода нет.
        /// </summary>
        int Squeeze(V2 from)
        {
            int at = -1;
            float least = 0.5f;
            for (int i = 0; i < exit.Count; i++) { float d = V2.Dist(exit[i], from); if (d < least) { least = d; at = i; } }
            if (at >= 0) return at;
            if (walled || V2.Dist(from, noExit) < 0.5f) return -1;
            exit.Clear();
            int side = (int)(Pocket / Pace) * 2 + 1;
            bool wide = false;
            var seen = new bool[side * side];
            var spots = new List<V2> { from };
            var back = new List<int> { -1 };
            for (int k = 0; k < spots.Count; k++)
            {
                if (k > 0 && Nearest(spots[k]) >= 0)
                {
                    for (int i = k; i >= 0; i = back[i]) exit.Insert(0, spots[i]);
                    return 0;
                }
                for (int turn = 0; turn < 8; turn++)
                {
                    double a = turn * Math.PI / 4;
                    V2 q = map.Resolve(spots[k] + new V2((float)Math.Cos(a), (float)Math.Sin(a)) * Pace, World.PlayerRadius, gates, vip), off = q - from;
                    int x = (int)Math.Round(off.x / Pace) + side / 2, y = (int)Math.Round(off.y / Pace) + side / 2;
                    if (x < 0 || y < 0 || x >= side || y >= side) { wide = true; continue; }
                    if (seen[x + y * side]) continue;
                    seen[x + y * side] = true;
                    spots.Add(q);
                    back.Add(k);
                }
            }
            noExit = from;
            walled = wide;
            return -1;
        }

        /// <summary>Клетка под отрядом, а если она занята, то ближайшая, до которой можно дойти напрямик: тонкий частокол не повод вести сквозь него.</summary>
        int Nearest(V2 p)
        {
            int c = At(p), best = -1, x = c % W, y = c / W;
            float least = 1e9f;
            for (int dy = -2; dy <= 2; dy++)
                for (int dx = -2; dx <= 2; dx++)
                {
                    int nx = x + dx, ny = y + dy;
                    if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
                    int n = nx + ny * W;
                    if (cost[n] == Far) continue;
                    float far = V2.Dist(Mid(n), p);
                    if (far >= least || !Clear(p, Mid(n))) continue;
                    least = far;
                    best = n;
                }
            return best >= 0 ? best : cost[c] < Far ? c : -1;
        }

        bool Clear(V2 a, V2 b)
        {
            int n = (int)(V2.Dist(a, b) / 0.2f) + 1;
            for (int i = 1; i < n; i++)
            {
                V2 p = a + (b - a) * (i / (float)n);
                if (V2.Dist(map.Resolve(p, 0.2f, gates, vip), p) > 0.02f) return false;
            }
            return true;
        }
    }
}
