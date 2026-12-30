using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Титан на экране: столб огня при рождении, угли над гривой, горящие следы, вздыбленная от ударов земля (TitanFx.cs) и каменная шкура, которая в конце опадает.
    /// Ходит и бьёт он своими движениями (art/titans.py): кулак сверху, боковой размашистый и прыжок с двух рук.
    /// </summary>
    public class Giant
    {
        static readonly Color hot = new Color(1f, 0.5f, 0.12f, 1f), sun = new Color(1f, 0.82f, 0.4f, 1f);

        readonly Transform stage;
        readonly Fx fx;
        Actor body;
        float birth, emberIn, grown, chipIn, pulseIn;
        /// <summary>Каменная шкура рассыпается: силы вышли, внутри уже никого.</summary>
        bool falling;
        V2 fallenAt, fallenDir, dir = new V2(0, -1);
        string blow = "";

        /// <summary>Насколько Титан вырос, от 0 до 1. По этому числу отъезжает камера и поднимается полоска здоровья.</summary>
        public float Grown { get { return grown; } }
        public bool Shown { get { return body != null && body.Go.activeSelf && !falling; } }
        const float Size = 1.2f;
        public static float Height { get { return Models.Titan.Height * Size; } }

        public Giant(Transform stage, Fx fx)
        {
            this.stage = stage;
            this.fx = fx;
        }

        /// <summary>Фигура Титана. Первый раз модель читается с диска, поэтому её готовят заранее.</summary>
        public Actor Body
        {
            get
            {
                if (body != null) return body;
                body = new Actor(Models.Titan, Size, stage, "Titan");
                body.Veil(Gfx.Ours);
                body.Ink(Gfx.InkOurs);
                body.Go.SetActive(false);
                return body;
            }
        }

        /// <summary>Заряд полон: собираем фигуру заранее, чтобы превращение не дёрнуло игру.</summary>
        public void Prepare() { if (body != null) return; Body.Go.SetActive(false); Models.Env("big_dent"); Models.Env("big_quake"); }

        // ---------- Сцена превращения ----------
        class Stone { public MeshRenderer Look; public Vector3 From, To, Turn; public float Start, Fly; }
        Stone[] stones;
        float gather = 9;
        V2 gatherAt;

        /// <summary>Камни вылетают из земли кругом и слетаются туда, где встанет исполин. seconds — когда на месте последний.</summary>
        public void Gather(V2 at, float seconds)
        {
            if (stones == null)
            {
                stones = new Stone[22];
                for (int i = 0; i < stones.Length; i++)
                {
                    stones[i] = new Stone { Look = Gfx.Make("titan stone", Lump(i), Gfx.Solid, stage, true) };
                    stones[i].Look.gameObject.SetActive(false);
                }
            }
            gather = 0;
            gatherAt = at;
            for (int i = 0; i < stones.Length; i++)
            {
                Stone s = stones[i];
                float a = (i + Random.value * 0.7f) * Mathf.PI * 2 / stones.Length * 3, r = 2.2f + Random.value * 2.6f, up = i / (stones.Length - 1f);
                s.From = new Vector3(Mathf.Cos(a) * r, -0.35f, Mathf.Sin(a) * r);
                s.To = new Vector3(Mathf.Cos(a) * 0.45f, 0.3f + up * (Height - 1.1f), Mathf.Sin(a) * 0.35f);
                s.Turn = new Vector3(Random.value * 720 - 360, Random.value * 720 - 360, Random.value * 360);
                s.Fly = seconds * (0.5f + 0.14f * Random.value);
                s.Start = (seconds - s.Fly) * Mathf.Clamp01(up * 0.75f + Random.value * 0.25f); // ноги складываются первыми, голова последней
            }
            birth = seconds;
            fx.Molten(at, 1.5f, 1.6f + seconds);
        }

        /// <summary>Обломок: неровный камень с раскалённой изнанкой.</summary>
        static Mesh Lump(int seed)
        {
            var k = new MeshKit();
            Color dark = MeshKit.Hex(seed % 3 == 0 ? 0x4A4450 : seed % 3 == 1 ? 0x3C3742 : 0x302B36), fire = MeshKit.Hex(0xFF7A22);
            fire.a = 0.1f; // светится сама
            const int n = 6;
            float big = 0.2f + MeshKit.Hash(seed * 17 + 5) * 0.2f;
            var ring = new Vector3[n];
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2 / n, r = big * (0.8f + MeshKit.Hash(seed * 31 + i) * 0.45f);
                ring[i] = new Vector3(Mathf.Cos(a) * r, (MeshKit.Hash(seed * 13 + i * 3) - 0.5f) * big * 0.7f, Mathf.Sin(a) * r);
            }
            Vector3 top = new Vector3(0, big * 0.85f, 0), low = new Vector3(0, -big * 0.75f, 0);
            for (int i = 0; i < n; i++)
            {
                Vector3 p = ring[i], q = ring[(i + 1) % n];
                Color lit = MeshKit.Shade(dark, 0.86f + 0.24f * MeshKit.Hash(seed * 7 + i));
                k.Tri(p, top, q, lit, lit, lit);
                k.Tri(p, q, low, i % 2 == 0 ? fire : lit, i % 2 == 0 ? fire : lit, i % 2 == 0 ? fire : lit);
            }
            return k.Build("titan stone");
        }

        void Fly(float dt)
        {
            if (gather > 3) return;
            gather += dt;
            bool any = false;
            for (int i = 0; i < stones.Length; i++)
            {
                Stone s = stones[i];
                float u = Mathf.Clamp01((gather - s.Start) / s.Fly);
                bool show = gather >= s.Start && u < 1;
                any |= show || gather < s.Start;
                if (s.Look.gameObject.activeSelf != show) s.Look.gameObject.SetActive(show);
                if (!show) continue;
                // Сначала камень выскакивает из земли, потом его затягивает по дуге к середине
                float pull = u * u * (3 - 2 * u), turn = pull * 1.5f;
                Vector3 flat = new Vector3(Mathf.Lerp(s.From.x, s.To.x, pull), 0, Mathf.Lerp(s.From.z, s.To.z, pull));
                flat = new Vector3(flat.x * Mathf.Cos(turn) - flat.z * Mathf.Sin(turn), 0, flat.x * Mathf.Sin(turn) + flat.z * Mathf.Cos(turn));
                float high = Mathf.Lerp(s.From.y, s.To.y, pull) + Mathf.Sin(Mathf.Min(1, u * 1.15f) * Mathf.PI) * 0.8f;
                var t = s.Look.transform;
                t.position = Gfx.W(gatherAt, high) + flat;
                t.localRotation = Quaternion.Euler(s.Turn.x * u, s.Turn.y * u, s.Turn.z * u);
                if (Random.value < dt * 26) fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, t.position, Vector3.zero, 0.35f, 0.34f, 0.05f, hot, new Color(1f, 0.2f, 0.05f, 0f), true);
            }
            if (!any) gather = 9;
        }

        /// <summary>Исполин встал на землю: трещины и волна.</summary>
        public void Land(V2 at)
        {
            fx.Ring(at, sun, 9f, 0.7f);
            fx.Ring(at, hot, 6f, 0.5f);
            fx.Burst(Gfx.W(at, 0.4f), MeshKit.Hex(0x3C3742), 22, 6f, 0.3f);
            fx.Upheave(at, 3f);
        }

        /// <summary>Жар из пасти вперёд: угли летят прямо на игрока.</summary>
        public void Fume(V2 at, V2 way)
        {
            Vector3 dir = new Vector3(way.x, 0, way.y), mouth = Body.Mouth;
            for (int i = 0; i < 26; i++)
            {
                Vector3 off = new Vector3((Random.value - 0.5f) * 2.2f, -0.3f - Random.value * 1.4f, (Random.value - 0.5f) * 1.2f); // из пасти вперёд и вниз: морда остаётся видна
                fx.Bits.Emit(i % 3 == 0 ? Particles.Flame : Particles.Glow, Particles.Pose.Camera, mouth, dir * (3.2f + Random.value * 3.4f) + off, 0.35f + Random.value * 0.4f, i % 3 == 0 ? 0.3f : 0.16f, i % 3 == 0 ? 0.75f : 0.05f, i % 2 == 0 ? sun : hot, new Color(1f, 0.25f, 0.05f, 0f), i % 3 != 0, -0.2f, 1.6f);
            }
        }

        /// <summary>quick — без сцены: исполин встаёт сразу, радуется и бьёт волной.</summary>
        public void Rise(V2 at, V2 dir, bool quick)
        {
            falling = false;
            Body.Go.SetActive(true);
            Body.Reborn(true);
            Body.Face(dir);
            birth = Mathf.Max(birth, quick ? 0.75f : 0.55f);
            if (!quick) { fx.Rise(Gfx.W(at, 0.2f), hot, 40, 1.4f); return; }
            Body.Cheer();
            fx.Ring(at, sun, 9f, 0.7f);
            fx.Ring(at, hot, 6f, 0.5f);
            fx.Ring(at, hot, 3.5f, 0.35f);
            fx.Burst(Gfx.W(at, 0.4f), MeshKit.Hex(0x3C3742), 26, 6f, 0.34f);
            fx.Rise(Gfx.W(at, 0.2f), hot, 60, 1.6f);
            fx.Upheave(at, 3f);
        }

        /// <summary>Сила вышла: каменная шкура трескается и опадает.</summary>
        public void Leave(V2 at)
        {
            if (!Shown) return;
            falling = true;
            fallenAt = at;
            fallenDir = dir;
            Body.Target = null;
            Body.Die(new V2(0, 0));
            fx.Molten(at, 1.2f, 1.6f);
            fx.Ring(at, hot, 4f, 0.5f);
            fx.Rise(Gfx.W(at, 0.4f), hot, 30, 1f);
        }

        // ---------- Удары ----------
        /// <summary>Удар дошёл. from — где стоит исполин, way — куда бьёт. Что именно он делал, видно по его движению.</summary>
        public void Strike(V2 from, V2 way, float radius, bool both)
        {
            blow = both ? "Quake" : Body.Doing;
            dir = way;
            V2 at = from + way * (both ? 1.75f : 1.9f); // сюда приходятся кулаки в клипах, см. art/titans.py
            if (blow == "Swat") { fx.Swept(at, way, Sweep); return; }
            fx.Ring(at, both ? sun : hot, radius * (both ? 1.35f : 1.1f), both ? 0.42f : 0.3f);
            fx.Rise(Gfx.W(at, 0.1f), hot, both ? 26 : 12, radius * 0.6f);
            if (both) fx.Upheave(at, radius); else fx.Dent(at);
        }

        /// <summary>Куда летит левая рука в боковом ударе.</summary>
        V2 Sweep { get { return new V2(dir.y, -dir.x) * -Body.LeftSide; } }
        public Knock Manner { get { return blow == "Swat" ? Knock.Cut : Knock.Smash; } }

        /// <summary>Как враг отлетает от этого удара: боковой уносит вбок, с двух рук подбрасывает всех, кто рядом. Чем больше тело, тем ниже.</summary>
        public V2 Throw(EnemyDef def, Actor a, V2 push)
        {
            if (def.Static || a == null) return push;
            float light = def.Boss ? 0.1f : Mathf.Clamp01(1.7f / Mathf.Max(0.8f, a.Tall));
            if (blow == "Swat") { a.Hop(0.2f + 0.14f * light, 0.45f * light); return (Sweep + push * 0.5f).Norm * 1.6f; }
            if (blow == "Quake") a.Hop(0.24f + 0.24f * light, 1.25f * light); else a.Hop(0.18f + 0.1f * light, 0.32f * light);
            return push * 1.3f;
        }

        /// <summary>Куда летят куски того, кого он прибил.</summary>
        public V2 Fling(V2 push) { return blow == "Swat" ? (Sweep * 1.6f + push).Norm * 2.4f : push * (blow == "Quake" ? 2f : 1.4f); }

        /// <summary>Ступня: земля под ней накаляется и гаснет.</summary>
        public void Step(V2 at, Color dust)
        {
            fx.Dust(Gfx.W(at, 0.05f), dust, 6, 1.7f, 0.95f);
            fx.Molten(at, 0.36f, 1.1f);
        }

        const float Fading = 1.6f;
        /// <summary>Сила на исходе: шкура мигает жаром и крошится всё чаще.</summary>
        void Fade(float dt, V2 at, float left)
        {
            float near = 1 - Mathf.Clamp01(left / Fading);
            pulseIn -= dt;
            if (pulseIn <= 0) { pulseIn = Mathf.Lerp(0.42f, 0.16f, near); Body.Glint(hot, 0.35f + 0.35f * near); }
            chipIn -= dt;
            if (chipIn > 0) return;
            chipIn = Mathf.Lerp(0.2f, 0.06f, near);
            float a = Random.value * Mathf.PI * 2;
            V2 off = new V2(Mathf.Cos(a), Mathf.Sin(a));
            fx.Chips(Gfx.W(at + off * 0.55f, Height * (0.35f + 0.45f * Random.value)), off * 0.5f, MeshKit.Hex(0x3C3742), Crumb.Rock, 1);
        }

        /// <summary>left — сколько секунд силы осталось.</summary>
        public void Tick(float dt, bool on, V2 at, float left, float time)
        {
            grown = Mathf.MoveTowards(grown, on ? 1 : 0, dt * 2.6f);
            Fly(dt);
            if (falling)
            {
                if (Body.Tick(dt, fallenAt, fallenDir, false, 0, time, false)) fx.Crumble(Body, dt);
                else { falling = false; Body.Go.SetActive(false); }
            }
            if (birth > 0)
            {
                // Столб пламени, внутри которого растёт исполин
                birth -= dt;
                for (int i = 0; i < 7; i++)
                {
                    float a = Random.value * Mathf.PI * 2, r = 0.5f + Random.value * 0.9f, tall = Mathf.Sin(a) < 0.15f ? 0.4f : 1.15f; // перед ним огонь низкий, иначе закроет лицо, а за спиной встаёт стеной
                    fx.Bits.Emit(Particles.Flame, Particles.Pose.Camera, Gfx.W(at, Random.value * 0.6f) + new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r), new Vector3(-Mathf.Sin(a) * 1.6f, (3.4f + Random.value * 3.6f) * tall, Mathf.Cos(a) * 1.6f), 0.4f + Random.value * 0.3f, 0.9f + Random.value * 0.7f, 0.2f, i % 2 == 0 ? new Color(1f, 0.72f, 0.3f, 0.9f) : new Color(1f, 0.5f, 0.1f, 0.95f), new Color(1f, 0.25f, 0.05f, 0f), i % 2 == 0, 0, 0.8f, Random.value - 0.5f, 0); // половина языков плотная: на фоне неба прибавленный свет белый
                }
            }
            if (!on) return;
            if (left < Fading) Fade(dt, at, left);
            emberIn -= dt;
            for (int guard = 0; emberIn <= 0 && guard < 5; guard++)
            {
                emberIn += 0.022f;
                float high = Random.value;
                bool mane = high > 0.5f; // языки пламени растут из гривы и клонятся за головой, лицо остаётся открытым
                Vector3 from = mane ? Body.HeadAt + Body.Go.transform.rotation * new Vector3((Random.value - 0.5f) * 0.9f, 0.45f + Random.value * 0.25f, -0.2f - Random.value * 0.35f) : Gfx.W(at, Height * (0.25f + high)) + new Vector3((Random.value - 0.5f) * 2f, 0, (Random.value - 0.5f) * 0.8f);
                fx.Bits.Emit(mane ? Particles.Flame : Particles.Glow, Particles.Pose.Camera, from, new Vector3((Random.value - 0.5f) * 0.6f, 1f + Random.value * 1.5f, 0.2f), 0.4f + Random.value * 0.45f, mane ? 0.55f : 0.13f, 0.04f, mane ? new Color(1f, 0.62f, 0.14f, 0.95f) : new Color(1f, 0.7f, 0.25f, 0.9f), new Color(1f, 0.25f, 0.05f, 0f), !mane, 0, 0.5f, 0, 0, 0.6f);
            }
        }
    }
}
