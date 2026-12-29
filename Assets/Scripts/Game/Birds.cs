using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Дикие птицы у дороги: садятся впереди отряда за краем экрана, клюют и прыгают, а когда кто-то подходит, вся стайка срывается с места.
    /// Только для глаз: с них ничего не падает, и бить их нельзя.
    /// </summary>
    public class Birds
    {
        class Kind
        {
            public Color Back, Belly, Wing, Beak;
            public float Size;
            public int Least, Most;
            public string Voice;
            public Mesh[] Poses;
        }

        class Bird
        {
            public MeshRenderer Look;
            public Vector3 At;
            public float Yaw, Phase, Wait, Hop, Speed, Beat;
            public Vector3 Off;
            public bool Flies;
        }

        class Flock
        {
            public Kind Of;
            public readonly List<Bird> Flying = new List<Bird>();
            public V2 Middle;
            public float Gone;
            public bool Up, On;
        }

        /// <summary>По земле: лес, каменоломня, перевал, пески, гора (там никого), погост.</summary>
        static readonly Kind[] kinds =
        {
            new Kind { Back = Hex(0x5C8FD0), Belly = Hex(0xF2C24A), Wing = Hex(0x3E5878), Beak = Hex(0x2E2A2E), Size = 1.25f, Least = 4, Most = 6 },
            new Kind { Back = Hex(0x8D97A8), Belly = Hex(0xC9CED8), Wing = Hex(0x5E6880), Beak = Hex(0xE0A24A), Size = 1.52f, Least = 3, Most = 5 },
            new Kind { Back = Hex(0x4E5568), Belly = Hex(0xE2574A), Wing = Hex(0x2C3040), Beak = Hex(0x2A2628), Size = 1.25f, Least = 4, Most = 6 },
            new Kind { Back = Hex(0xB4854E), Belly = Hex(0xF0DDB4), Wing = Hex(0x7A5632), Beak = Hex(0x4A3A2C), Size = 1.3f, Least = 3, Most = 5 },
            null,
            new Kind { Back = Hex(0x2C2F3E), Belly = Hex(0x3A3E50), Wing = Hex(0x1E2130), Beak = Hex(0x6E6A72), Size = 1.96f, Least = 3, Most = 5, Voice = "caw" }
        };

        const float Fear = 3.6f, Ahead = 13.5f, Apart = 17, Away = 3.6f;
        const int Most = 6;

        readonly World world;
        readonly Transform stage;
        readonly Sfx sfx;
        readonly Flock[] flocks = { new Flock(), new Flock() };
        V2 last;
        float walked;

        public Birds(World world, Transform stage, Sfx sfx) { this.world = world; this.stage = stage; this.sfx = sfx; last = world.Pos; walked = Apart * 0.5f; }

        static Color Hex(int rgb) { return MeshKit.Hex(rgb); }
        static float R { get { return Random.value; } }

        public void Tick(float dt, V2 eye)
        {
            V2 step = world.Pos - last;
            last = world.Pos;
            float far = step.Len;
            if (far > 4) walked = Apart * 0.6f; // отряд перенёсся к другому костру
            else walked += far;
            if (walked > Apart && far > 0.001f && !world.InTower) { walked = Apart * 0.7f; if (Settle(step.Norm)) walked = -R * 8; }
            foreach (var f in flocks) if (f.On) Live(f, dt, eye);
            Vigil(dt, eye);
        }

        // ---------- Вороны у клетки ----------
        /// <summary>Ворона из клетки ждут его птицы: две кружат над крышей, третья сидит на ней. По ним клетку видно издалека. Когда замок сбит, они улетают.</summary>
        readonly Bird[] guards = new Bird[3];
        int cage = -2;
        float freed;

        void Vigil(float dt, V2 eye)
        {
            if (cage == -2)
            {
                cage = -1;
                for (int i = 0; i < world.Map.Spawns.Count; i++) if (world.Map.Spawns[i].Def.Body == Body.Cage && world.Map.Spawns[i].Def.Hero == "voron") cage = i;
            }
            if (cage < 0) return;
            Enemy e = world.Enemies[cage];
            bool near = !world.InTower && V2.Dist(e.Pos, eye) < 22;
            freed = e.Alive ? 0 : near ? freed + dt : Away;
            bool on = near && freed < Away;
            float roof = Models.Enemy(e.Def).Height * e.Def.Scale;
            for (int i = 0; i < guards.Length; i++)
            {
                Bird b = guards[i];
                if (b == null)
                {
                    if (!on) continue;
                    guards[i] = b = new Bird { Look = Gfx.Make("bird", Crow(0), Gfx.Lit, stage), Phase = i * 2.6f };
                    b.Look.transform.localScale = Vector3.one * (1.7f + 0.15f * i);
                }
                if (b.Look.gameObject.activeSelf != on) b.Look.gameObject.SetActive(on);
                if (!on) continue;
                b.Phase += dt;
                Transform t = b.Look.transform;
                float away = freed * freed;
                if (i == 2 && freed <= 0)
                {
                    b.At = Gfx.W(e.Pos, roof - 0.02f);
                    b.Yaw = 180 + 70 * Mathf.Sin(b.Phase * 0.37f);
                    b.Hop = 0; b.Wait = 0;
                    b.Look.GetComponent<MeshFilter>().sharedMesh = Crow(0);
                    t.position = b.At;
                    t.rotation = Quaternion.Euler(Mathf.Sin(b.Phase * 2.1f) > 0.5f ? Mathf.Max(0, Mathf.Sin(b.Phase * 11)) * 30 : 0, b.Yaw, 0);
                    continue;
                }
                float a = b.Phase * (i == 1 ? 1.25f : 1.05f) + i * 2.4f, r = (i == 2 ? 0.2f : 1.5f + 0.35f * i) + away * 1.6f, high = roof + (i == 2 ? 0 : 0.75f + 0.45f * i + 0.15f * Mathf.Sin(b.Phase * 1.7f)) + away * 0.9f;
                t.position = Gfx.W(e.Pos, high) + new Vector3(Mathf.Sin(a) * r, 0, Mathf.Cos(a) * r);
                t.rotation = Quaternion.Euler(-10, a * Mathf.Rad2Deg + 90, -20);
                // В кругу больше парит, чем машет
                int beat = freed > 0 || Mathf.Sin(b.Phase * 1.3f) > 0.1f ? (int)(b.Phase * 10) & 3 : 1;
                b.Look.GetComponent<MeshFilter>().sharedMesh = Crow(beat == 0 ? 1 : beat == 2 ? 3 : 2);
            }
        }

        /// <summary>Сажает стайку впереди, где её пока не видно. Возвращает false, если место занято.</summary>
        bool Settle(V2 dir)
        {
            Flock f = !flocks[0].On ? flocks[0] : !flocks[1].On ? flocks[1] : null;
            if (f == null) return false;
            for (int go = 0; go < 6; go++)
            {
                V2 at = world.Pos + dir * (Ahead + R * 2) + new V2(-dir.y, dir.x) * ((R - 0.5f) * 5);
                Kind k = kinds[Map.ZoneOf(at)];
                if (k == null || !Free(at, 0.8f)) continue;
                bool busy = false;
                foreach (var e in world.Enemies) if (e.Alive && V2.Dist(e.Pos, at) < 4) { busy = true; break; }
                if (busy) continue;
                f.Of = k; f.Middle = at; f.Up = false; f.On = true; f.Gone = 0;
                int n = k.Least + (int)(R * (k.Most - k.Least + 1));
                for (int i = 0; i < Most; i++)
                {
                    if (i >= f.Flying.Count) f.Flying.Add(new Bird());
                    Bird b = f.Flying[i];
                    if (b.Look == null) b.Look = Gfx.Make("bird", Poses(k)[0], Gfx.Lit, stage);
                    V2 spot = at + new V2((R - 0.5f) * 3.4f, (R - 0.5f) * 2.8f);
                    bool here = i < n && Free(spot, 0.3f);
                    b.Look.gameObject.SetActive(here);
                    if (!here) continue;
                    b.At = Gfx.W(spot); b.Yaw = R * 360; b.Phase = R * 9; b.Wait = 0; b.Hop = 0; b.Flies = false; b.Speed = 0; b.Beat = 0;
                    b.Look.GetComponent<MeshFilter>().sharedMesh = Poses(k)[0];
                    b.Look.transform.localScale = Vector3.one * (k.Size * (0.92f + R * 0.16f));
                }
                return true;
            }
            return false;
        }

        bool Free(V2 p, float r) { return V2.Dist(world.Map.Resolve(p, r, world.OpenGates, world.Vip), p) < 0.02f; }

        void Live(Flock f, float dt, V2 eye)
        {
            if (!f.Up)
            {
                if (V2.Dist(f.Middle, eye) > 24) { Hide(f); return; }
                bool scared = false;
                V2 from = world.Pos;
                foreach (var b in f.Flying) if (b.Look.gameObject.activeSelf && Threat(new V2(b.At.x, b.At.z), ref from)) { scared = true; break; }
                if (scared) Startle(f, from);
            }
            else if ((f.Gone += dt) > Away) { Hide(f); return; }
            foreach (var b in f.Flying)
            {
                if (!b.Look.gameObject.activeSelf) continue;
                Transform t = b.Look.transform;
                if (f.Up && !b.Flies && (b.Wait -= dt) <= 0) b.Flies = true;
                if (!b.Flies) { Peck(b, dt); continue; }
                b.Speed = Mathf.MoveTowards(b.Speed, 1, dt * 2.2f);
                b.At += b.Off * (dt * (0.35f + 0.65f * b.Speed));
                b.Beat += dt * (13 - 4 * b.Speed);
                // Мах: вверх, прямо, вниз, прямо
                int beat = (int)b.Beat & 3;
                b.Look.GetComponent<MeshFilter>().sharedMesh = f.Of.Poses[beat == 0 ? 1 : beat == 2 ? 3 : 2];
                t.position = b.At + new Vector3(0, Mathf.Sin(b.Beat * 1.57f) * 0.05f, 0);
                float yaw = Mathf.Atan2(b.Off.x, b.Off.z) * Mathf.Rad2Deg;
                b.Yaw = Mathf.LerpAngle(b.Yaw, yaw, 1 - Mathf.Exp(-dt * 12));
                t.rotation = Quaternion.Euler(-24 * (1 - b.Speed * 0.5f), b.Yaw, 0);
            }
        }

        /// <summary>Клюёт, оглядывается и изредка перепрыгивает.</summary>
        void Peck(Bird b, float dt)
        {
            b.Phase += dt;
            float nod = Mathf.Sin(b.Phase * 2.1f) > 0.2f ? Mathf.Max(0, Mathf.Sin(b.Phase * 13)) : 0;
            if (b.Hop > 0)
            {
                b.Hop -= dt * 4;
                float a = b.Yaw * Mathf.Deg2Rad;
                b.At += new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)) * (dt * 0.9f);
            }
            else if (R < dt * 0.7f) { b.Hop = 1; b.Yaw += (R - 0.5f) * 150; }
            b.Look.transform.position = b.At + new Vector3(0, b.Hop > 0 ? Mathf.Sin(b.Hop * Mathf.PI) * 0.12f : 0, 0);
            b.Look.transform.rotation = Quaternion.Euler(b.Hop > 0 ? 0 : nod * 38, b.Yaw, 0);
        }

        bool Threat(V2 at, ref V2 from)
        {
            foreach (var u in world.Party) if (V2.Dist(u.Pos, at) < Fear) { from = u.Pos; return true; }
            foreach (var e in world.Enemies) if (e.Alive && e.Moving && V2.Dist(e.Pos, at) < 1.9f) { from = e.Pos; return true; }
            return false;
        }

        void Startle(Flock f, V2 from)
        {
            f.Up = true;
            V2 away = (f.Middle - from).Norm;
            foreach (var b in f.Flying)
            {
                V2 d = (away + new V2((R - 0.5f) * 1.1f, (R - 0.5f) * 0.8f)).Norm;
                b.Off = new Vector3(d.x * (5 + R * 1.6f), 2.5f + R * 1.3f, d.y * (5 + R * 1.6f));
                b.Wait = R * 0.28f;
                b.Beat = R * 4;
            }
            sfx.Play("flutter", f.Middle, 0.95f + R * 0.15f);
            if (f.Of.Voice != null) sfx.Play(f.Of.Voice, f.Middle, 0.92f + R * 0.16f, 0.8f);
        }

        static void Hide(Flock f) { f.On = false; foreach (var b in f.Flying) if (b.Look != null) b.Look.gameObject.SetActive(false); }

        // ---------- Тело: сидит, крылья вверх, прямо, вниз ----------
        /// <summary>Чёрная птица погоста: 0 сидит, 1 подняла крылья, 2 ровно, 3 опустила. Из таких стая Ворона.</summary>
        public static Mesh Crow(int pose) { return Poses(kinds[5])[pose]; }

        static Mesh[] Poses(Kind k)
        {
            if (k.Poses != null) return k.Poses;
            k.Poses = new Mesh[4];
            float[] lift = { 0, 0.2f, 0.02f, -0.16f };
            for (int i = 0; i < 4; i++)
            {
                var m = new MeshKit();
                float up = i == 0 ? 0.15f : 0;
                m.Blob(new Vector3(0, up + 0.02f, 0), new Vector3(0.09f, 0.095f, 0.15f), k.Back, 0, 1, 0.9f);
                m.Blob(new Vector3(0, up - 0.018f, 0.035f), new Vector3(0.078f, 0.08f, 0.12f), k.Belly, 0, 1, 0.85f);
                m.Blob(new Vector3(0, up + 0.115f, 0.125f), new Vector3(0.068f, 0.066f, 0.07f), k.Back, 0, 1, 0.95f);
                Color tip = MeshKit.Shade(k.Beak, 1.15f);
                Vector3 nose = new Vector3(0, up + 0.1f, 0.25f), l = new Vector3(-0.025f, up + 0.112f, 0.18f), r = new Vector3(0.025f, up + 0.112f, 0.18f), low = new Vector3(0, up + 0.082f, 0.18f);
                m.Tri(l, nose, r, k.Beak, tip, k.Beak); m.Tri(r, nose, l, k.Beak, tip, k.Beak); m.Tri(l, low, nose, k.Beak, k.Beak, tip); m.Tri(low, r, nose, k.Beak, k.Beak, tip);
                // Хвост веером
                Vector3 root = new Vector3(0, up + 0.045f, -0.11f), a = new Vector3(-0.065f, up + 0.06f, -0.3f), b = new Vector3(0.065f, up + 0.06f, -0.3f);
                Both(m, root, a, b, k.Wing);
                for (int s = -1; s <= 1; s += 2)
                {
                    if (i == 0)
                    {
                        Vector3 p = new Vector3(0.088f * s, up + 0.07f, 0.09f), q = new Vector3(0.105f * s, up + 0.005f, 0.0f), e = new Vector3(0.05f * s, up + 0.05f, -0.23f);
                        Both(m, p, q, e, k.Wing);
                        Both(m, p, new Vector3(0.045f * s, up + 0.108f, 0.02f), e, MeshKit.Shade(k.Wing, 1.15f));
                        Both(m, new Vector3(0.03f * s, up - 0.06f, 0.02f), new Vector3(0.045f * s, 0, 0.03f), new Vector3(0.02f * s, 0, 0.05f), k.Beak);
                        continue;
                    }
                    Vector3 front = new Vector3(0.06f * s, 0.055f, 0.09f), back = new Vector3(0.06f * s, 0.045f, -0.08f);
                    Vector3 elbow = new Vector3(0.23f * s, 0.055f + lift[i] * 0.8f, 0.1f), hind = new Vector3(0.21f * s, 0.045f + lift[i] * 0.75f, -0.1f), end = new Vector3(0.44f * s, 0.05f + lift[i] * 1.5f, -0.03f);
                    Both(m, front, elbow, back, k.Wing);
                    Both(m, back, elbow, hind, k.Wing);
                    Both(m, elbow, end, hind, MeshKit.Shade(k.Wing, 0.8f));
                }
                k.Poses[i] = m.Build("bird" + i);
            }
            return k.Poses;
        }

        static void Both(MeshKit m, Vector3 a, Vector3 b, Vector3 c, Color tone) { m.Tri(a, b, c, tone, tone, tone); m.Tri(a, c, b, tone, tone, tone); }
    }
}
