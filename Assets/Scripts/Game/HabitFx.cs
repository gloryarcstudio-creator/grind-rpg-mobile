using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Повадки обычных зверей поздних кругов: знаки вокруг тела, место прыжка, огонь под павшим и щит из света. Цвета те же, что у облика босса.</summary>
    public partial class Fx
    {
        /// <summary>Знаки одного зверя: осколки вокруг него и купол щита.</summary>
        class Charm { public MeshRenderer Ring, Dome; public MeshFilter RingMesh, DomeMesh; public float Hit; public Enemy Of; public int Shell; }

        /// <summary>Сколько панелей осталось в куполе целого, треснувшего и почти разбитого щита.</summary>
        static readonly float[] DomeKeep = { 1f, 0.62f, 0.3f };
        const float CharmFar = 13;
        readonly List<Charm> charms = new List<Charm>();
        readonly Mesh[] charmMesh = new Mesh[3], domeMesh = new Mesh[3];
        float charmIn;

        static Aspect Look(Habit habit) { return Aspect.Of(Content.Forms[(int)habit - 1]); }
        /// <summary>Окраска тела зверя с повадкой: ярче, чем у босса, потому что зверь мал.</summary>
        public static void Coat(Habit habit, out Color tint, out Color over)
        {
            Aspect look = Look(habit);
            tint = look.Tint;
            over = new Color(look.Over.r, look.Over.g, look.Over.b, habit == Habit.Burst ? 0.22f : habit == Habit.Leap ? 0.17f : 0.09f);
        }
        public static Color HabitColor(Habit habit) { return Look(habit).Main; }

        // ---------- Знаки ----------
        /// <summary>Вокруг зверя кружат три осколка, у щита над ним ещё и купол.</summary>
        public void Charms(float dt, float time, List<Enemy> list, Actor[] bodies, V2 near)
        {
            charmIn -= dt;
            bool puff = charmIn <= 0 && dt > 0;
            if (puff) charmIn = 0.05f;
            int n = 0;
            foreach (var e in list)
            {
                if (e.Habit == Habit.None || !e.Alive) continue;
                Actor a = bodies[e.Index];
                if (a == null || !a.Go.activeSelf || a.Dying || V2.Dist(e.Pos, near) > CharmFar) continue;
                if (n == charms.Count) charms.Add(NewCharm());
                Charm c = charms[n++];
                if (c.Of != e) { c.Of = e; c.Hit = 0; c.Shell = e.Shell; }
                if (e.Shell < c.Shell) c.Hit = 1;
                c.Shell = e.Shell;
                c.Hit = Mathf.MoveTowards(c.Hit, 0, dt * 5);
                Aspect look = Look(e.Habit);
                int kind = (int)e.Habit - 1;
                if (charmMesh[kind] == null) charmMesh[kind] = CharmRing(kind, look);
                Vector3 at = a.Go.transform.position;
                float wide = Mathf.Max(0.5f, a.Width) + 0.32f, beat = 0.5f + 0.5f * Mathf.Sin(time * 3.4f + e.Index);
                bool air = e.Air > 0;
                c.RingMesh.sharedMesh = charmMesh[kind];
                c.Ring.transform.position = at + Vector3.up * (a.Tall * 0.55f + 0.07f * Mathf.Sin(time * 2.3f + e.Index));
                c.Ring.transform.rotation = Quaternion.Euler(0, time * (air ? 520 : 75) + e.Index * 47, 0);
                c.Ring.transform.localScale = Vector3.one * wide;
                Gfx.Color(c.Ring, Color.white, Fade(look.Main, 0.35f + 0.3f * beat));
                bool shell = e.Shell > 0;
                if (c.Dome.gameObject.activeSelf != shell) c.Dome.gameObject.SetActive(shell);
                if (!c.Ring.gameObject.activeSelf) c.Ring.gameObject.SetActive(true);
                if (shell) Dome(c, e, a, at, time, look);
                if (puff) Breath(e, a, at, look, air);
            }
            for (int i = n; i < charms.Count; i++)
            {
                if (!charms[i].Ring.gameObject.activeSelf) continue;
                charms[i].Ring.gameObject.SetActive(false);
                charms[i].Dome.gameObject.SetActive(false);
                charms[i].Of = null;
            }
        }

        Charm NewCharm()
        {
            var c = new Charm { Ring = Gfx.Make("charm", null, Gfx.Lit, root, false), Dome = Gfx.Make("shell", null, Gfx.Shine, root, false) };
            c.RingMesh = c.Ring.GetComponent<MeshFilter>();
            c.DomeMesh = c.Dome.GetComponent<MeshFilter>();
            c.Ring.gameObject.SetActive(false);
            c.Dome.gameObject.SetActive(false);
            return c;
        }

        void Dome(Charm c, Enemy e, Actor a, Vector3 at, float time, Aspect look)
        {
            int state = e.Shell * 3 > Content.ShellHits * 2 ? 0 : e.Shell * 3 > Content.ShellHits ? 1 : 2;
            if (domeMesh[state] == null)
            {
                var m = new MeshKit();
                m.Panes(DomeKeep[state], 11);
                domeMesh[state] = m.Build("shell " + state);
            }
            c.DomeMesh.sharedMesh = domeMesh[state];
            float wide = Mathf.Max(0.5f, a.Width) * 0.95f + 0.2f, high = a.Tall * 0.6f + 0.2f;
            c.Dome.transform.position = at + Vector3.up * (a.Tall * 0.48f);
            c.Dome.transform.rotation = Quaternion.Euler(0, time * 16 + e.Index * 31, 0);
            c.Dome.transform.localScale = new Vector3(wide, high, wide) * (1 + 0.09f * c.Hit);
            Color tint = Color.Lerp(look.Main, Color.white, 0.75f * c.Hit);
            tint.a = (e.Angry ? 0.42f : 0.55f) + 0.08f * Mathf.Sin(time * 2.7f + e.Index) + 0.35f * c.Hit;
            Gfx.Color(c.Dome, tint, Color.clear);
        }

        /// <summary>Искры от тела. У багрового их больше, когда он ранен: вот-вот вспыхнет.</summary>
        void Breath(Enemy e, Actor a, Vector3 at, Aspect look, bool air)
        {
            if (e.Habit == Habit.Burst)
            {
                float hurt = 1 - Mathf.Clamp01(e.Hp / e.MaxHp);
                if (R > 0.3f + 0.7f * hurt) return;
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, at + Vector3.up * (a.Tall * (0.15f + 0.7f * R)) + Around(a.Width * 0.7f * R, 0), new Vector3((R - 0.5f) * 0.4f, 0.9f + R, 0), 0.4f + 0.2f * R, 0.24f + 0.26f * hurt, 0.04f, Fade(look.Main, 0.75f), Fade(look.Deep, 0.05f), true, 0, 0, R * 6, R * 3);
                return;
            }
            if (!air && R < 0.7f) return;
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Vector3.up * (a.Tall * (0.15f + 0.7f * R)) + Around(a.Width * (0.5f + 0.5f * R), 0), new Vector3((R - 0.5f) * 0.3f, air ? -0.4f : 0.6f + R * 0.4f, 0), 0.6f, air ? 0.5f : 0.15f + 0.1f * R, 0.03f, Fade(look.Pale, 0.9f), Fade(look.Main, 0), true);
        }

        /// <summary>Три знака по кругу единичного радиуса: серпы, шипы или кристаллы.</summary>
        static Mesh CharmRing(int kind, Aspect look)
        {
            var m = new MeshKit();
            for (int i = 0; i < 3; i++)
            {
                Quaternion turn = Quaternion.Euler(0, i * 120, 0);
                Vector3 at = turn * new Vector3(0, 0, 1);
                if (kind == 0)
                {
                    const int parts = 7;
                    for (int k = 0; k < parts; k++)
                    {
                        float u = (k + 0.5f) / parts, a = Mathf.Lerp(-115, 115, u) * Mathf.Deg2Rad, fat = Mathf.Sin(u * Mathf.PI);
                        m.Box(at + turn * new Vector3(0, Mathf.Sin(a) * 0.15f, Mathf.Cos(a) * 0.15f), new Vector3(0.03f + 0.04f * fat, 0.1f, 0.02f + 0.085f * fat), MeshKit.Hex(k % 2 == 0 ? 0xE9F1FF : 0xC9DBFF), 1, turn * Quaternion.Euler(a * Mathf.Rad2Deg * -1, 0, 0));
                    }
                    continue;
                }
                Quaternion lean = turn * Quaternion.Euler(kind == 1 ? 58 : 10, 0, 0);
                Color low = kind == 1 ? MeshKit.Hex(0x7A1220) : look.Main, high = kind == 1 ? MeshKit.Hex(0xE2323A) : look.Pale;
                float r = kind == 1 ? 0.085f : 0.08f, down = kind == 1 ? 0.08f : 0.18f, up = kind == 1 ? 0.36f : 0.24f;
                m.Cyl(at + lean * new Vector3(0, down * -1, 0), 0, r, down, 5, low, lean);
                m.Cyl(at, r, 0, up, 5, high, lean);
            }
            return m.Build("charm " + kind);
        }

        // ---------- Отметки и удары ----------
        /// <summary>Круг, куда приземлится зверь, или огонь под павшим.</summary>
        void HabitMark(Peril p, Hazard h, int i, float ready, float time)
        {
            bool flare = h.Look == HazardLook.Flare;
            Aspect look = Look(flare ? Habit.Burst : Habit.Leap);
            float high = 0.08f + i * 0.004f, pulse = 0.5f + 0.5f * Mathf.Sin(time * (10 + 16 * ready));
            Shape(p, flare ? Mark.Brand : Mark.Plain);
            p.Rim.transform.rotation = Quaternion.Euler(0, flare ? time * (60 + 200 * ready) : 0, 0);
            p.Rim.transform.position = Gfx.W(h.Pos, high + 0.012f);
            p.Rim.transform.localScale = Vector3.one * h.Radius;
            Zone(p.Zone, Disc, h.Pos, h.Pos, h.Radius, 0, high, ready, look.Main);
            Gfx.Color(p.Rim, Fade(Color.Lerp(look.Main, look.Pale, 0.35f + pulse * 0.55f), 0.98f), Color.clear);
            if (!flare || p.Trail < 0.03f) return;
            p.Trail = 0;
            // Жар стягивается к середине
            Vector3 from = Around(h.Radius * (0.9f - 0.5f * ready * R), 0.1f);
            Bits.Emit(Particles.Flame, Particles.Pose.Camera, Gfx.W(h.Pos, 0.15f) + from, from * -1.1f + Vector3.up * (0.5f + 1.4f * ready), 0.45f, 0.3f + 0.35f * ready, 0.06f, Fade(look.Main, 0.85f), Fade(look.Deep, 0.05f), true, 0, 0, R * 6, R - 0.5f);
        }

        /// <summary>Зверь приземлился.</summary>
        public void Pounce(V2 at, float radius, Color dust)
        {
            Aspect look = Look(Habit.Leap);
            Vector3 p = Gfx.W(at, 0.2f);
            Ring(at, look.Pale, radius * 1.25f, 0.35f);
            Dust(p, dust, 9, 3.2f, 1f);
            for (int i = 9; i > 0; i--) Bits.Emit(Particles.Star, Particles.Pose.Camera, p, Around(1.6f + R * 2, 1.2f + R * 1.6f), 0.4f + R * 0.2f, 0.3f, 0.04f, Color.white, Fade(look.Main, 0.3f), true, 6, 0, R * 6, 4);
        }

        /// <summary>Огонь под павшим рванул.</summary>
        public void BlowUp(V2 at, float radius)
        {
            Aspect look = Look(Habit.Burst);
            Vector3 p = Gfx.W(at, 0.25f);
            Ring(at, look.Pale, radius * 1.15f, 0.32f);
            Ring(at, look.Main, radius * 1.35f, 0.5f);
            Burst(p, look.Deep, 8, 4.8f, 0.18f);
            Fireball(p, radius * 0.5f, 8, 0.5f, look.Pale, Fade(look.Deep, 0.7f));
            for (int i = 11; i > 0; i--)
            {
                Vector3 side = Around(radius * 0.75f * Mathf.Sqrt(R), 0);
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, p + side * 0.6f, side * 1.4f + Vector3.up * (1.6f + R * 3), 0.38f + R * 0.3f, 0.85f + R * 0.5f, 0.14f, new Color(1f, 0.45f, 0.26f, 0.8f), Fade(look.Main, 0.06f), true, 0, 0.8f, R * 6, R * 3);
                if (R < 0.4f) Bits.Emit(Particles.Spark, Particles.Pose.Along, p, Around(3f, 2.5f + R * 3), 0.45f, 0.26f, 0.05f, look.Pale, Fade(look.Main, 0.5f), true, 10);
            }
            Scar(at, radius * 0.85f);
        }

        /// <summary>Удар в щит: искры в месте удара, а от последнего купол разлетается.</summary>
        public void Shell(Vector3 at, float wide, bool weak, bool broken)
        {
            Aspect look = Look(Habit.Shell);
            for (int i = broken ? 26 : weak ? 7 : 3; i > 0; i--)
            {
                Vector3 way = Around(broken ? 2.6f + R * 2.4f : 1.6f + R, broken ? 1 + R * 3 : 0.8f + R);
                Bits.Emit(Particles.Spark, Particles.Pose.Along, at + way * 0.12f, way, 0.35f + R * 0.25f, broken ? 0.36f : 0.22f, 0.04f, Color.white, Fade(look.Main, 0.6f), true, 9);
            }
            if (!broken) return;
            Burst(at, look.Main, 9, 4.6f, 0.15f);
            Ring(new V2(at.x, at.z), look.Pale, wide * 2.4f + 0.8f, 0.4f);
        }
    }
}
