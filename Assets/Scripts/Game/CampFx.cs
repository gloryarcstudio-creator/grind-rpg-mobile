using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Приёмы людей Огненной горы: летящий горшок, пламя на земле и удар раскалённым молотом.</summary>
    public partial class Fx
    {
        readonly List<MeshRenderer> embers = new List<MeshRenderer>();
        Mesh crackMesh;
        MeshRenderer cracks;
        float cracksLeft, lickIn;
        const float CracksLast = 1.6f;
        Color cracksHeat;
        float cracksWide;

        /// <summary>Горшок летит по дуге от руки метателя в круг на земле, крутится и роняет искры.</summary>
        void PotFlight(Peril p, Hazard h, float ready)
        {
            bool flies = ready < 0.98f;
            if (p.Pot == null) p.Pot = Gfx.Make("peril pot", Models.Env("shot_pyro").Mesh, Gfx.Lit, root);
            if (p.Pot.gameObject.activeSelf != flies) p.Pot.gameObject.SetActive(flies);
            if (!flies) return;
            float far = V2.Dist(h.From, h.Pos), high = Mathf.Lerp(1.7f, 0.2f, ready) + Mathf.Sin(ready * Mathf.PI) * (1.6f + far * 0.22f);
            Vector3 at = Gfx.W(h.From + (h.Pos - h.From) * ready, high);
            p.Pot.transform.position = at;
            p.Pot.transform.rotation = Quaternion.Euler(0, Mathf.Atan2(h.Pos.x - h.From.x, h.Pos.y - h.From.y) * Mathf.Rad2Deg, 0) * Quaternion.Euler(ready * 560, 0, 0);
            p.Pot.transform.localScale = Vector3.one * 1.15f;
            if (p.Trail < 0.02f) return;
            p.Trail = 0;
            Bits.Emit(Particles.Flame, Particles.Pose.Camera, at, Around(0.2f, 0.5f), 0.28f + R * 0.12f, 0.55f, 0.12f, new Color(1f, 0.7f, 0.25f, 0.85f), new Color(1f, 0.2f, 0.03f, 0.1f), true, 0, 0, R * 6, R * 3);
            if (R < 0.4f) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, Around(0.6f, 0.6f), 0.4f, 0.13f, 0.03f, new Color(1f, 0.9f, 0.55f, 1f), new Color(1f, 0.35f, 0.08f, 0.5f), true, 5);
        }

        /// <summary>Под занесённым молотом дрожит земля: крошки подпрыгивают тем выше, чем ближе удар.</summary>
        void QuakeMark(Peril p, Hazard h, float ready)
        {
            if (p.Trail < 0.05f) return;
            p.Trail = 0;
            Vector3 at = Gfx.W(h.Pos, 0.1f) + Around(h.Radius * 0.9f * Mathf.Sqrt(R), 0);
            Bits.Emit(Particles.Spark, Particles.Pose.Along, at, Around(0.2f, 0.8f + 2.4f * ready), 0.4f, 0.2f, 0.04f, new Color(1f, 0.8f, 0.4f, 1f), new Color(1f, 0.35f, 0.08f, 0.4f), true, 7);
            Bits.Emit(Particles.Puff, Particles.Pose.Camera, at, Around(0.3f, 0.6f + ready), 0.4f, 0.2f, 0.55f, new Color(0.5f, 0.42f, 0.42f, 0.4f), new Color(0.5f, 0.42f, 0.42f, 0f), false, 0, 0, R * 6);
        }

        /// <summary>Горшок разбился: черепки и вспышка. Пламя на земле рисует Flames.</summary>
        public void Shatter(V2 at, float radius)
        {
            Vector3 p = Gfx.W(at, 0.25f);
            Ring(at, new Color(1f, 0.6f, 0.2f, 1f), radius * 1.15f, 0.3f);
            Burst(p, MeshKit.Hex(0x9A5038), 9, 4.4f, 0.13f);
            Fireball(p, radius * 0.42f, 6, 0.4f, Hot, Ashen);
            for (int i = 8; i > 0; i--)
            {
                Vector3 side = Around(radius * 0.7f * Mathf.Sqrt(R), 0);
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, p + side * 0.4f, side * 2.4f + Vector3.up * (0.8f + 1.6f * R), 0.32f + R * 0.25f, 0.8f + R * 0.5f, 0.2f, new Color(1f, 0.75f, 0.3f, 0.95f), new Color(1f, 0.18f, 0.02f, 0f), true, -2, 0, R * 6, R * 4);
            }
            for (int i = 6; i > 0; i--) Bits.Emit(Particles.Spark, Particles.Pose.Along, p, Around(2f + R * 2, 2f + R * 3), 0.45f + R * 0.3f, 0.22f, 0.04f, new Color(1f, 0.93f, 0.65f, 1f), new Color(1f, 0.35f, 0.08f, 0.6f), true, 12, 0.5f);
            Scar(at, radius);
        }

        /// <summary>Молот ударил: земля трескается, из трещин светит жар.</summary>
        public void Quake(V2 at, float radius) { Quake(at, radius, new Color(1f, 0.62f, 0.25f, 1)); }

        /// <param name="heat">Каким светом горят трещины: у кузнеца жаром, у Грома молнией.</param>
        public void Quake(V2 at, float radius, Color heat)
        {
            Vector3 p = Gfx.W(at, 0.2f);
            Ring(at, heat, radius * 1.2f, 0.4f);
            Dust(p, GameRoot.DustColor(at), 14, 4.2f, 1.5f);
            Burst(p, MeshKit.Shade(GameRoot.DustColor(at), 0.72f), 12, 5f, 0.2f);
            for (int i = 16; i > 0; i--) Bits.Emit(Particles.Spark, Particles.Pose.Along, p, Around(2.5f + R * 3, 2f + R * 4), 0.5f + R * 0.4f, 0.28f, 0.05f, new Color(1f, 0.92f, 0.6f, 1f), new Color(1f, 0.32f, 0.06f, 0.6f), true, 12, 0.5f);
            if (cracks == null)
            {
                crackMesh = Cracked();
                cracks = Gfx.Make("quake cracks", crackMesh, Gfx.Flat, root, false);
            }
            cracks.gameObject.SetActive(true);
            cracks.transform.position = Gfx.W(at, 0.075f);
            cracks.transform.rotation = Quaternion.Euler(0, R * 360, 0);
            cracksHeat = heat;
            cracksWide = radius;
            cracks.transform.localScale = Vector3.one * (radius * 0.3f);
            cracksLeft = CracksLast;
        }

        /// <summary>Звезда ломаных трещин единичного радиуса: они ветвятся и сходят на нет, внутри тонкий жар, по краям темно.</summary>
        static Mesh Cracked()
        {
            var m = new MeshKit();
            for (int i = 0; i < 8; i++) Crackle(m, Vector3.zero, i * 45 + 24 * (MeshKit.Hash(i * 7 + 3) - 0.5f), 0.68f + 0.32f * MeshKit.Hash(i * 5 + 1), 0.052f, i * 31, 2);
            return m.Build("cracks");
        }

        static void Crackle(MeshKit m, Vector3 from, float turn, float far, float wide, int seed, int forks)
        {
            Color hot = new Color(1f, 0.96f, 0.86f, 1f), rim = new Color(0.62f, 0.38f, 0.26f, 0.95f), dark = new Color(0.07f, 0.045f, 0.045f, 0.85f), soft = new Color(0.07f, 0.045f, 0.045f, 0f);
            const int n = 6;
            Vector3 last = from, up = new Vector3(0, 0.003f, 0);
            for (int k = 1; k <= n; k++)
            {
                turn += 58 * (MeshKit.Hash(seed + k * 3) - 0.5f);
                Vector3 way = new Vector3(Mathf.Sin(turn * Mathf.Deg2Rad), 0, Mathf.Cos(turn * Mathf.Deg2Rad)), next = last + way * (far / n), side = new Vector3(way.z, 0, way.x * -1f);
                float was = wide * (1 - (k - 1f) / n), now = wide * (1 - (float)k / n) + 0.002f;
                m.Quad(last - side * (was * 2.2f), last + side * (was * 0.2f), next + side * (now * 0.2f), next - side * (now * 2.2f), soft, soft);
                m.Quad(last - side * (was * 1.3f), last + side * (was * 1.3f), next + side * (now * 1.3f), next - side * (now * 1.3f), dark, dark);
                m.Quad(last - side * (was * 0.75f) + up, last + side * (was * 0.55f) + up, next + side * (now * 0.55f) + up, next - side * (now * 0.75f) + up, rim, rim);
                m.Quad(last - side * (was * 0.34f) + up * 2, last + side * (was * 0.34f) + up * 2, next + side * (now * 0.34f) + up * 2, next - side * (now * 0.34f) + up * 2, hot, hot);
                last = next;
                if (forks > 0 && (k == 2 || k == 4)) Crackle(m, last, turn + (k == 2 ? 48 : -52), far * 0.42f, wide * (1 - (float)k / n) * 0.8f, seed + k * 17, 0);
            }
        }

        /// <summary>Горящая земля под разбитым горшком и остывающие трещины от молота.</summary>
        void CampFires(float dt, float time, List<Venom> list)
        {
            if (cracksLeft > 0)
            {
                cracksLeft -= dt;
                float k = Mathf.Clamp01(cracksLeft / CracksLast);
                // разбегаются за три кадра, потом свет в них гаснет, и видно пустые трещины
                float open = Mathf.Min(1, 0.3f + (CracksLast - cracksLeft) * 6), lit = k * k;
                cracks.transform.localScale = new Vector3(cracksWide * open, 1, cracksWide * open);
                Color c = Color.Lerp(new Color(0.16f, 0.10f, 0.10f, 1), cracksHeat, lit);
                Gfx.Color(cracks, Fade(MeshKit.Shade(c, 1 + 0.5f * lit), Mathf.Clamp01(k * 2.5f)), Color.clear);
                if (cracksLeft <= 0) cracks.gameObject.SetActive(false);
            }
            int used = 0;
            lickIn -= dt;
            bool lick = lickIn <= 0;
            if (lick) lickIn = Quality.Level == Quality.Fast ? 0.07f : 0.035f;
            foreach (var v in list)
            {
                if (!v.Burns) continue;
                if (used == embers.Count) embers.Add(NewPuddle("flames"));
                MeshRenderer look = embers[used++];
                if (!look.gameObject.activeSelf) look.gameObject.SetActive(true);
                float grow = Mathf.Clamp01((v.Life - v.Left) * 6f), left = Mathf.Clamp01(v.Left / 0.7f), r = v.Radius * Mathf.Sqrt(grow) * (0.8f + 0.2f * left);
                Puddle(look, Coals, v.Pos, r, 0.055f + used * 0.004f, (0.86f + 0.14f * Mathf.Sin(time * 13 + used * 2)) * left, Mathf.Clamp01(left * 2));
                if (!lick) continue;
                for (int i = 0; i < 2; i++)
                {
                    float a = R * Mathf.PI * 2, d = Mathf.Sqrt(R) * r * 0.92f;
                    Bits.Emit(Particles.Flame, Particles.Pose.Camera, Gfx.W(v.Pos, 0.12f) + new Vector3(Mathf.Cos(a) * d, 0, Mathf.Sin(a) * d), new Vector3(0, 0.9f + R * 0.9f, 0), 0.38f + R * 0.22f, 0.62f * (0.6f + 0.4f * left) + R * 0.3f, 0.12f, new Color(1f, 0.68f, 0.22f, 0.8f * left), new Color(1f, 0.18f, 0.02f, 0.05f), true, 0, 0, (R - 0.5f), (R - 0.5f) * 2);
                }
                if (R < 0.12f) Bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(v.Pos, 0.9f), new Vector3(0.2f, 1f, 0), 0.9f, 0.4f, 1f, new Color(0.17f, 0.13f, 0.14f, 0.26f), new Color(0.2f, 0.17f, 0.18f, 0f), false, 0, 0, R * 6);
            }
            for (int i = used; i < embers.Count; i++) if (embers[i].gameObject.activeSelf) embers[i].gameObject.SetActive(false);
        }
    }
}
