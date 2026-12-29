using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Свита некроманта. Вокруг него кружат черепа, и каждый выстрел забирает по одному прямо из круга: он подлетает к цели,
    /// вспыхивает и срывается вперёд, а на его месте из дыма появляется новый. Под подолом стелется туман, потому что хозяин висит
    /// над землёй, руки и посох светятся, пока он колдует. Движения лежат в art/brutes.py, здесь только то, что вокруг.
    /// </summary>
    public partial class Fx
    {
        const int Skulls = 5;
        /// <summary>На каком расстоянии от хозяина череп срывается с места. Ближе снаряд не рисуем: его ещё держит свита.</summary>
        const float SendFar = 1.9f, SendHigh = 2.3f, SendFall = 3.4f, ShotSpeed = 7;
        class Skull { public MeshRenderer Look; public Vector3 At, To; public float In, Away, Grown; }
        readonly Skull[] court = new Skull[Skulls];
        float courtTurn, courtPace = 1.1f, mistIn, sparkIn, sealIn;

        /// <summary>Снаряд некроманта: пока он у самого хозяина, его не видно, потом он снижается к отряду.</summary>
        static bool Sent(Shot s, ref Vector3 at)
        {
            if (!s.Hostile || s.Owner == null || s.Owner.Def.Body != Body.Necro) return false;
            float far = V2.Dist(s.Pos, s.Owner.Pos);
            if (far < SendFar) return true;
            float u = Mathf.Clamp01((far - SendFar) / SendFall);
            at.y = Mathf.Lerp(SendHigh, at.y, u * u * (3 - 2 * u));
            return false;
        }

        /// <summary>Хозяин замахнулся: через toHit секунд из круга уйдут столько черепов, сколько в залпе.</summary>
        void Call(Enemy lord, V2 dir, float toHit)
        {
            for (int i = 0; i < lord.Def.Volley; i++)
            {
                float turn = (i - (lord.Def.Volley - 1) * 0.5f) * 0.28f, c = Mathf.Cos(turn), s = Mathf.Sin(turn);
                Vector3 to = Gfx.W(lord.Pos + new V2(dir.x * c - dir.y * s, dir.x * s + dir.y * c) * SendFar, SendHigh);
                Skull near = null;
                foreach (Skull k in court)
                    if (k != null && k.In <= 0 && k.Away <= 0 && (near == null || (k.At - to).sqrMagnitude < (near.At - to).sqrMagnitude)) near = k;
                if (near == null) return;
                near.To = to;
                near.In = toHit + (SendFar - 0.5f) / ShotSpeed;
            }
        }

        /// <param name="lord">Некромант на сцене или null: тогда свита исчезает.</param>
        public void Court(float dt, float time, Enemy lord, Actor body)
        {
            bool on = lord != null && body != null;
            if (!on)
            {
                foreach (Skull k in court) if (k != null) { k.Look.gameObject.SetActive(false); k.Grown = 0; k.In = k.Away = 0; }
                return;
            }
            float big = lord.Def.Scale * body.Grown;
            courtPace = Mathf.Lerp(courtPace, lord.Enraged ? 2.4f : 1.1f, 1 - Mathf.Exp(-dt * 2));
            courtTurn += dt * courtPace;
            for (int i = 0; i < Skulls; i++) Fly(i, dt, time, lord, body, big);
            Mist(dt, lord, body, big);
            Spells(dt, lord, body);
        }

        void Fly(int i, float dt, float time, Enemy lord, Actor body, float big)
        {
            Skull k = court[i];
            if (k == null) k = court[i] = new Skull { Look = Gfx.Make("court skull", Models.Shot("necro"), Gfx.Lit, root) };
            float a = courtTurn + i * Mathf.PI * 2 / Skulls, high = body.Tall * 0.40f + 0.22f * Mathf.Sin(time * 1.9f + i * 2.1f);
            Vector3 home = Gfx.W(lord.Pos, high) + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * (0.98f * big), way = new Vector3(-Mathf.Sin(a), 0, Mathf.Cos(a));
            if (k.Away > 0)
            {
                k.Away -= dt;
                k.Look.gameObject.SetActive(false);
                if (k.Away > 0) return;
                k.Grown = 0;
                k.At = home;
                for (int n = 5; n > 0; n--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, home, Around(0.8f, 0.7f), 0.4f, 0.5f, 0.05f, Fade(SoulGreen, 0.7f), Fade(SoulGreen, 0), true);
            }
            if (k.In > 0)
            {
                k.In -= dt;
                Vector3 step = k.To - k.At;
                way = new Vector3(lord.Dir.x, 0, lord.Dir.y);
                k.At = k.At + step * (1 - Mathf.Exp(-dt * (k.In < 0.2f ? 22 : 7)));
                if (k.In <= 0)
                {
                    k.Away = 0.9f + 0.25f * i;
                    k.Look.gameObject.SetActive(false);
                    Cast(lord.Pos + new V2(k.To.x - lord.Pos.x, k.To.z - lord.Pos.y), lord.Dir, SoulGreen, SendHigh);
                    return;
                }
            }
            else k.At = k.Grown < 0.05f ? home : Vector3.Lerp(k.At, home, 1 - Mathf.Exp(-dt * 9));
            k.Grown = Mathf.MoveTowards(k.Grown, 1, dt * 2.4f);
            k.Look.gameObject.SetActive(true);
            Transform t = k.Look.transform;
            t.position = k.At;
            t.rotation = Quaternion.Euler(8 * Mathf.Sin(time * 2.3f + i), Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg, 0);
            t.localScale = Vector3.one * (k.Grown * (k.In > 0 ? 1 : 0.82f));
            if (R < dt * 26) Bits.Emit(Particles.Glow, Particles.Pose.Camera, k.At - way * 0.25f, new Vector3(0, 0.35f, 0) - way * 0.6f, 0.45f, 0.34f, 0.04f, Fade(SoulGreen, 0.6f), Fade(SoulGreen, 0), true);
        }

        /// <summary>Холодный туман стелется из-под подола, на земле лежит отсвет.</summary>
        void Mist(float dt, Enemy lord, Actor body, float big)
        {
            mistIn -= dt;
            sealIn -= dt;
            if (sealIn <= 0)
            {
                sealIn = 0.3f;
                Pool(lord.Pos, 0.62f * big, Fade(SoulGreen, 0.2f), 0.9f, true);
            }
            if (mistIn > 0) return;
            mistIn = Quality.Level == Quality.Fast ? 0.16f : 0.08f;
            float a = R * Mathf.PI * 2;
            Vector3 side = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), at = Gfx.W(lord.Pos, 0.18f + R * 0.2f) + side * (0.42f * big);
            Bits.Emit(Particles.Puff, Particles.Pose.Camera, at, side * (0.5f + R * 0.6f) + new Vector3(-side.z, 0, side.x) * 0.5f, 1f + R * 0.5f, 0.5f, 1.5f, new Color(0.20f, 0.42f, 0.32f, 0.34f), new Color(0.10f, 0.22f, 0.18f, 0), false, 0, 0.8f, R * 6, 0.5f);
            if (R < 0.6f) Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3(0, 0.9f + R, 0), 0.7f + R * 0.4f, 0.22f, 0.03f, Fade(SoulGreen, 0.8f), Fade(SoulPale, 0), true, 0, 0.5f);
        }

        /// <summary>Навершие тянет за собой свет, а руки светятся, пока он тянет мёртвых из земли.</summary>
        void Spells(float dt, Enemy lord, Actor body)
        {
            sparkIn -= dt;
            if (sparkIn > 0) return;
            sparkIn = 0.03f;
            Vector3 root, tip, palm = body.Palm(1);
            bool staff = body.Blade(0, out root, out tip);
            Vector3 fire = Vector3.Lerp(root, tip, 0.78f);
            switch (body.Doing)
            {
                case "Bestow":
                case "Toll":
                    if (staff) Bits.Emit(Particles.Glow, Particles.Pose.Camera, fire, Vector3.zero, 0.34f, 1.05f, 0.15f, Fade(SoulGreen, 0.5f), Fade(SoulGreen, 0), true);
                    break;
                case "Beckon":
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, palm, Vector3.zero, 0.3f, 0.8f, 0.1f, Fade(SoulGreen, 0.55f), Fade(SoulGreen, 0), true);
                    break;
                case "Exhume":
                    // Свет поднимается из земли к ладони
                    Vector3 low = new Vector3(palm.x, 0.1f, palm.z) + Around(0.9f * R, 0);
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, low, (palm - low) * 2.2f, 0.42f, 0.4f, 0.1f, Fade(SoulGreen, 0.8f), Fade(SoulPale, 0.1f), true);
                    if (R < 0.4f) Bits.Emit(Particles.Chip, Particles.Pose.Camera, low, Around(0.5f, 2f + 2 * R), 0.5f, 0.12f + R * 0.1f, 0.04f, soil, soil, false, 8, 0, R * 6, R * 6);
                    break;
                case "Muster":
                case "Wail":
                    float a = R * Mathf.PI * 2, r = 1.2f + 1.6f * R;
                    Vector3 side = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(lord.Pos, 0.1f) + side * r, new Vector3(-side.z, 0, side.x) * 2.4f - side * 0.8f + Vector3.up * (2.2f + 2 * R), 0.8f, 0.42f, 0.05f, Fade(SoulGreen, 0.75f), Fade(SoulPale, 0), true, 0, 0.6f);
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, palm, Around(0.3f, 0.5f), 0.3f, 0.6f, 0.08f, Fade(SoulGreen, 0.5f), Fade(SoulGreen, 0), true);
                    break;
                default:
                    if (staff && R < 0.25f) Bits.Emit(Particles.Glow, Particles.Pose.Camera, fire, new Vector3(0, 0.7f, 0) + Around(0.2f, 0), 0.6f, 0.3f, 0.04f, Fade(SoulGreen, 0.6f), Fade(SoulGreen, 0), true);
                    break;
            }
        }

        /// <summary>Посох вошёл в печать: земля встаёт плитами, из разлома бьёт зелёный огонь и вылетают старые кости.</summary>
        void Knell(V2 at, float radius)
        {
            Upheave(at, radius, false);
            Ring(at, Fade(SoulGreen, 0.9f), radius * 1.3f, 0.5f);
            Pool(at, radius * 0.95f, Fade(SoulGreen, 0.55f), 1.1f, true);
            int many = Quality.Level == Quality.Fast ? 6 : 12;
            for (int i = 0; i < many; i++)
            {
                float s = 0.10f + R * 0.07f;
                Heap.Add(Gfx.W(at, 0.3f) + Around(radius * 0.6f * R, 0), Around(1.6f + R * 2.4f, 5 + R * 4), new Vector3(s * 1.9f, s * 0.36f, s * 0.36f), Color.Lerp(Ivory, SoulPale, 0.3f * R), 2.2f + R, 1, 0, 15, Crumb.Bone);
            }
            for (int i = many * 2; i > 0; i--)
            {
                float a = R * Mathf.PI * 2, r = radius * (0.35f + 0.6f * R);
                Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.1f) + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * r, new Vector3(0, 2.6f + R * 4, 0), 0.5f + R * 0.4f, 0.75f, 0.05f, Fade(SoulGreen, 0.8f), Fade(SoulGreen, 0), true, 0, 0.9f);
            }
        }
    }
}
