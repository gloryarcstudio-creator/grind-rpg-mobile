using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Цвета облика, в котором босс возвращается в новом круге.</summary>
    public class Aspect
    {
        /// <summary>Окраска тела: множитель и свет поверх, его сила в альфе.</summary>
        public Color Tint, Over;
        /// <summary>Цвет приёма, его светлый и тёмный оттенки.</summary>
        public Color Main, Pale, Deep;

        static readonly Aspect[] all =
        {
            new Aspect { Tint = new Color(0.74f, 0.86f, 1.12f, 1), Over = new Color(0.34f, 0.56f, 1f, 0.12f), Main = MeshKit.Hex(0x6FA8FF), Pale = MeshKit.Hex(0xDDEBFF), Deep = MeshKit.Hex(0x2C4A9E) },
            new Aspect { Tint = new Color(1.08f, 0.68f, 0.64f, 1), Over = new Color(1f, 0.1f, 0.08f, 0.11f), Main = MeshKit.Hex(0xFF3A3A), Pale = MeshKit.Hex(0xFFDCCB), Deep = MeshKit.Hex(0x9C1626) },
            new Aspect { Tint = new Color(0.8f, 1.04f, 1f, 1), Over = new Color(0.28f, 1f, 0.78f, 0.12f), Main = MeshKit.Hex(0x52F2C4), Pale = MeshKit.Hex(0xE2D2FF), Deep = MeshKit.Hex(0x2A7C78) },
            new Aspect { Tint = new Color(1.1f, 0.96f, 0.66f, 1), Over = new Color(1f, 0.72f, 0.16f, 0.15f), Main = MeshKit.Hex(0xFFC23A), Pale = MeshKit.Hex(0xFFF0B8), Deep = MeshKit.Hex(0x9A6414) }
        };

        public static Aspect Of(FormDef form) { return form == null ? null : all[System.Array.IndexOf(Content.Forms, form)]; }
        /// <summary>Приём всегда своего цвета, даже если его показывает босс в золотом облике.</summary>
        public static Aspect Of(BossMove move) { return Of(Content.FormOf(move)); }
    }

    /// <summary>Облики боссов и их приёмы: осколки вокруг тела, падающая луна, багровая метка и лучи сияния.</summary>
    public partial class Fx
    {
        const int Shards = 5;
        const float CurtainHigh = 1.7f;
        readonly MeshRenderer[] regalia = new MeshRenderer[Shards];
        static readonly string[] signs = { "sign_moon", "sign_thorn", "sign_aurora", "sign_gold" };
        MeshRenderer regaliaRing;
        Mesh regaliaRingMesh, curtain;
        float regaliaIn, regaliaCalm = 1;

        // ---------- Облик ----------
        /// <summary>Вокруг босса кружат осколки его облика, под ним круг со знаками. boss == null — таких рядом нет.</summary>
        public void Regalia(float dt, float time, Enemy boss, FormDef form, float tall)
        {
            bool on = boss != null && form != null;
            if (regaliaRing == null)
            {
                if (!on) return;
                regaliaRing = Gfx.Make("form ring", regaliaRingMesh = SignRing(), Gfx.Flat, root, false);
                for (int i = 0; i < Shards; i++) regalia[i] = Gfx.Make("form shard", regaliaRingMesh, Gfx.Lit, root);
            }
            if (regaliaRing.gameObject.activeSelf != on)
            {
                regaliaRing.gameObject.SetActive(on);
                foreach (var r in regalia) r.gameObject.SetActive(on);
            }
            if (!on) return;
            Aspect look = Aspect.Of(form);
            int kind = System.Array.IndexOf(Content.Forms, form);
            float wide = boss.Def.Radius * boss.Def.Scale, beat = 0.5f + 0.5f * Mathf.Sin(time * 2.6f), fast = boss.Act >= BossMove.Shards ? 2.4f : 1;
            regaliaRing.transform.position = Gfx.W(boss.Pos, 0.06f);
            regaliaRing.transform.rotation = Quaternion.Euler(0, time * 22, 0);
            regaliaRing.transform.localScale = Vector3.one * (wide * 1.25f + 0.75f + 0.05f * beat);
            // В бою круг бледнеет, чтобы его не путали с отметкой удара
            regaliaCalm = Mathf.MoveTowards(regaliaCalm, boss.Angry ? 0.3f : 1, dt * 2);
            Gfx.Color(regaliaRing, Fade(look.Main, (0.5f + 0.25f * beat) * regaliaCalm), Color.clear);
            for (int i = 0; i < Shards; i++)
            {
                float a = time * 0.95f * fast + i * Mathf.PI * 2 / Shards, far = wide * 1.1f + 0.62f, high = tall * 0.62f + 0.18f * Mathf.Sin(time * 1.9f + i * 1.7f);
                regalia[i].GetComponent<MeshFilter>().sharedMesh = Models.Env(signs[kind]).Mesh;
                regalia[i].transform.position = Gfx.W(boss.Pos, high) + new Vector3(Mathf.Cos(a) * far, 0, Mathf.Sin(a) * far);
                regalia[i].transform.rotation = Quaternion.Euler(0, 90 - a * Mathf.Rad2Deg, 0) * Quaternion.Euler(kind == 1 ? 62 : 12, 0, 14 * Mathf.Sin(time * 1.3f + i));
                regalia[i].transform.localScale = Vector3.one * (0.62f + 0.16f * tall);
                Gfx.Color(regalia[i], Color.white, Fade(look.Main, 0.3f + 0.3f * beat));
            }
            regaliaIn -= dt;
            if (regaliaIn > 0) return;
            regaliaIn = 0.07f;
            Vector3 at = Gfx.W(boss.Pos, tall * (0.1f + 0.7f * R)) + Around(wide + 0.4f * R, 0);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.3f, 0.7f + R * 0.6f, 0), 0.8f + R * 0.4f, 0.17f + R * 0.12f, 0.02f, Fade(look.Pale, 0.95f), Fade(look.Main, 0), true, 0, 0.4f);
        }

        /// <summary>Круг со знаками: два обода и шесть зубцов между ними.</summary>
        static Mesh SignRing()
        {
            var m = new MeshKit();
            Color full = Color.white, soft = new Color(1, 1, 1, 0.32f), none = new Color(1, 1, 1, 0);
            m.Ring(0.62f, 0.65f, 48, full, full);
            m.Ring(0.96f, 1f, 60, full, full);
            m.Ring(0.65f, 0.96f, 48, none, soft);
            for (int i = 0; i < 6; i++)
            {
                float a = i * Mathf.PI / 3;
                Vector3 d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)), s = new Vector3(d.z, 0, d.x * -1f);
                m.Tri(d * 0.68f - s * 0.06f, d * 0.9f, d * 0.68f + s * 0.06f, full, full, full);
                float b = a + Mathf.PI / 6;
                Vector3 e = new Vector3(Mathf.Sin(b), 0, Mathf.Cos(b)), q = new Vector3(e.z, 0, e.x * -1f);
                m.Quad(e * 0.76f - q * 0.045f, e * 0.76f + q * 0.045f, e * 0.84f + q * 0.045f, e * 0.84f - q * 0.045f, full, full);
            }
            return m.Build("sign ring");
        }

        // ---------- Отметки ----------
        /// <summary>Отметка под приём облика. ready идёт от нуля до единицы к мигу удара.</summary>
        void FormMark(Peril p, Hazard h, int i, float ready, float time)
        {
            Aspect look = Aspect.Of(h.Of);
            float high = 0.08f + i * 0.004f, pulse = 0.5f + 0.5f * Mathf.Sin(time * (9 + 14 * ready));
            if (h.Of == BossMove.Beams) { BeamMark(p, h, high, time, look); return; }
            bool brand = h.Of == BossMove.Brand, locked = brand && h.Warn <= Content.BrandLock;
            Shape(p, brand ? Mark.Brand : Mark.Plain);
            p.Rim.transform.rotation = Quaternion.Euler(0, brand ? time * (locked ? 260 : 70) : 0, 0);
            p.Rim.transform.position = Gfx.W(h.Pos, high + 0.012f);
            p.Rim.transform.localScale = Vector3.one * (h.Radius * (locked ? 1 + 0.05f * pulse : 1));
            // У метки заливка растёт, только когда она замерла: до этого бить рано
            float full = brand ? 1 - Mathf.Clamp01(h.Warn / Content.BrandLock) : ready;
            Zone(p.Zone, Disc, h.Pos, h.Pos, h.Radius, 0, high, full, look.Main);
            Gfx.Color(p.Rim, Fade(Color.Lerp(look.Main, look.Pale, pulse * (locked || !brand ? 0.75f : 0.3f)), 0.96f), Color.clear);
            if (brand)
            {
                if (p.Trail < 0.03f) return;
                p.Trail = 0;
                Vector3 at = Gfx.W(h.Pos, 0.12f) + Around(h.Radius * (0.85f + 0.15f * R), 0);
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, at, new Vector3(0, 0.7f + 1.6f * full, 0), 0.42f, 0.34f + 0.3f * full, 0.06f, Fade(look.Main, 0.8f), Fade(look.Deep, 0.05f), true, 0, 0, R - 0.5f, R - 0.5f);
                return;
            }
            bool falls = h.Warn < FallTime;
            if (p.Shard == null)
            {
                if (!falls) return;
                p.Shard = Gfx.Make("moon shard", Models.Env("shot_moon").Mesh, Gfx.Solid, root);
            }
            if (p.Shard.gameObject.activeSelf != falls) p.Shard.gameObject.SetActive(falls);
            if (!falls) return;
            float k = h.Warn / FallTime;
            Vector3 fall = new Vector3(-1.9f, 10f, 2.4f), spot = Gfx.W(h.Pos, 0.2f) + fall * k;
            p.Shard.transform.position = spot;
            p.Shard.transform.rotation = Quaternion.Euler(13, 0, 11) * Quaternion.Euler(0, time * 400, 0);
            p.Shard.transform.localScale = Vector3.one * 0.95f;
            Gfx.Color(p.Shard, Color.white, Fade(look.Main, 0.4f));
            if (p.Trail < 0.02f) return;
            p.Trail = 0;
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, spot + fall * 0.05f, fall * 0.2f, 0.34f, 0.75f, 0.1f, Fade(look.Pale, 0.7f), Fade(look.Main, 0), true);
            if (R < 0.5f) Bits.Emit(Particles.Star, Particles.Pose.Camera, spot + Around(0.2f, 0.3f), Around(0.4f, 0.4f), 0.5f, 0.26f, 0.04f, Color.white, Fade(look.Main, 0.2f), true, 0, 0, R * 6, 3);
        }

        /// <summary>Луч: пока идёт замах, на земле полоса со стрелками в сторону, куда он поползёт. Потом над ней встаёт завеса света.</summary>
        void BeamMark(Peril p, Hazard h, float high, float time, Aspect look)
        {
            Shape(p, Mark.Beam);
            float spin = h.Owner.Spin, warned = Mathf.Clamp01((h.Time - h.Warn) / Content.BeamWarn), left = Mathf.Clamp01(h.Warn * 4), far = V2.Dist(h.Pos, h.To);
            bool lit = h.Time - h.Warn >= Content.BeamWarn;
            Quaternion yaw = Yaw((h.To - h.Pos).Norm);
            float wave = 0.5f + 0.5f * Mathf.Sin(time * 11);
            p.Rim.transform.position = Gfx.W(h.Pos, high + 0.012f);
            p.Rim.transform.rotation = yaw;
            p.Rim.transform.localScale = new Vector3(h.Radius * spin, 1, far);
            Zone(p.Zone, Strip, h.Pos, (h.To - h.Pos).Norm, h.Radius, far, high, lit ? 1 : warned * 0.97f, look.Main, left);
            Gfx.Color(p.Rim, Fade(Color.Lerp(look.Main, look.Pale, wave), (lit ? 0.6f : 0.95f) * left), Color.clear);
            if (p.Ray == null)
            {
                if (!lit) return;
                if (curtain == null) curtain = Curtain(look.Main, MeshKit.Hex(0x9A6CFF));
                p.Ray = Gfx.Make("aurora", curtain, Gfx.Shine, root, false);
            }
            if (p.Ray.gameObject.activeSelf != lit) p.Ray.gameObject.SetActive(lit);
            if (!lit) return;
            float grow = Mathf.Clamp01((h.Time - h.Warn - Content.BeamWarn) * 6) * left;
            p.Ray.transform.position = Gfx.W(h.Pos, 0.05f);
            p.Ray.transform.rotation = yaw;
            p.Ray.transform.localScale = new Vector3(h.Radius * (1.05f + 0.35f * Mathf.Sin(time * 5 + h.Pos.x)), CurtainHigh * grow * (0.9f + 0.14f * Mathf.Sin(time * 8.3f)), far);
            Gfx.Color(p.Ray, new Color(1, 1, 1, 0.95f * grow), Color.clear);
            if (p.Trail < 0.016f) return;
            p.Trail = 0;
            Vector3 at = Vector3.Lerp(Gfx.W(h.Pos, 0.1f), Gfx.W(h.To, 0.1f), R);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at + Around(h.Radius * 0.7f * R, 0), new Vector3(0, 1.6f + R * 1.8f, 0), 0.5f + R * 0.3f, 0.24f, 0.03f, Fade(R < 0.5f ? look.Main : look.Pale, 0.9f), Fade(look.Main, 0), true);
        }

        // ---------- Удары ----------
        void FormStrike(BossMove of, V2 at, float radius)
        {
            Aspect look = Aspect.Of(of);
            Vector3 p = Gfx.W(at, 0.25f);
            Ring(at, look.Pale, radius * 1.2f, 0.4f);
            if (of == BossMove.Shards)
            {
                Sprout("big_moon", at, Quaternion.Euler(0, R * 360, 0), 0, 1.05f, 0.6f);
                Burst(p, look.Pale, 5, 4.2f, 0.17f);
                for (int i = 7; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, p + Around(radius * 0.7f * Mathf.Sqrt(R), 0), new Vector3(0, 1.4f + R * 2.4f, 0), 0.4f + R * 0.3f, 0.45f, 0.05f, Fade(look.Pale, 0.8f), Fade(look.Main, 0), true, 2);
                return;
            }
            // Багровая метка вспыхнула столбом
            Ring(at, look.Main, radius * 1.45f, 0.55f);
            Burst(p, look.Deep, 10, 5.4f, 0.22f);
            Dust(p, MeshKit.Hex(0x7A4A4A), 9, 3.6f, 1.4f);
            for (int i = 30; i > 0; i--)
            {
                Vector3 from = p + Around(radius * 0.8f * Mathf.Sqrt(R), 0);
                Bits.Emit(Particles.Flame, Particles.Pose.Camera, from, new Vector3((R - 0.5f) * 0.8f, 2.4f + R * 4.6f, 0), 0.45f + R * 0.35f, 0.95f + R * 0.6f, 0.15f, new Color(1f, 0.42f, 0.24f, 0.8f), Fade(look.Main, 0.06f), true, 0, 0.8f, R * 6, R * 3);
                if (R < 0.4f) Bits.Emit(Particles.Spark, Particles.Pose.Along, from, Around(3f, 3f + R * 4), 0.5f, 0.28f, 0.05f, look.Pale, Fade(look.Main, 0.5f), true, 10);
            }
            Scar(at, radius * 0.9f);
        }

        /// <summary>Лучи зажглись: вспышка вокруг босса.</summary>
        public void Kindle(V2 at)
        {
            Aspect look = Aspect.Of(BossMove.Beams);
            Ring(at, look.Main, 6.5f, 0.6f);
            Ring(at, look.Pale, 3.6f, 0.4f);
            for (int i = 22; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(at, 0.4f) + Around(1.4f * R, 0), Around(1.2f, 2.2f + R * 2.4f), 0.6f + R * 0.4f, 0.5f, 0.05f, Fade(look.Pale, 0.9f), Fade(look.Main, 0), true, 1);
        }

        /// <summary>Метка: обод с шестью шипами наружу, внутри треугольник и три точки. Радиус единичный.</summary>
        static Mesh BrandRim()
        {
            var m = new MeshKit();
            Color full = Color.white, soft = new Color(1, 1, 1, 0.75f);
            m.Ring(0.93f, 1f, 60, full, full);
            m.Ring(0.8f, 0.83f, 48, soft, soft);
            for (int i = 0; i < 6; i++)
            {
                float a = i * Mathf.PI / 3;
                Vector3 d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)), s = new Vector3(d.z, 0, d.x * -1f);
                m.Tri(d * 1f - s * 0.09f, d * 1.17f, d * 1f + s * 0.09f, full, full, full);
                if (i % 2 != 0) continue;
                float b = a + Mathf.PI * 2 / 3;
                Vector3 e = new Vector3(Mathf.Sin(b), 0, Mathf.Cos(b)), way = (e - d).normalized, w = new Vector3(way.z, 0, way.x * -1f) * 0.022f;
                m.Quad(d * 0.8f - w, d * 0.8f + w, e * 0.8f + w, e * 0.8f - w, soft, soft);
                Vector3 dot = d * 0.24f;
                m.Quad(dot + new Vector3(0, 0, -0.07f), dot + new Vector3(0.07f, 0, 0), dot + new Vector3(0, 0, 0.07f), dot + new Vector3(-0.07f, 0, 0), full, full);
            }
            return m.Build("brand");
        }

        /// <summary>Полоса луча: края и стрелки поперёк, в сторону x.</summary>
        static Mesh BeamRim()
        {
            var m = new MeshKit();
            Color full = Color.white, near = new Color(1, 1, 1, 0.85f), far = new Color(1, 1, 1, 0.25f);
            for (int s = -1; s <= 1; s += 2) m.Quad(new Vector3(s, 0, 0), new Vector3(s * 0.86f, 0, 0), new Vector3(s * 0.86f, 0, 1), new Vector3(s, 0, 1), near, far);
            for (int i = 0; i < 5; i++)
            {
                float z = 0.14f + i * 0.18f;
                // Уголок смотрит вбок: туда луч и поползёт
                m.Quad(new Vector3(1.25f, 0, z - 0.034f), new Vector3(1.65f, 0, z - 0.034f), new Vector3(2.5f, 0, z), new Vector3(2.1f, 0, z), full, full);
                m.Quad(new Vector3(2.1f, 0, z), new Vector3(2.5f, 0, z), new Vector3(1.65f, 0, z + 0.034f), new Vector3(1.25f, 0, z + 0.034f), full, full);
            }
            return m.Build("beam mark");
        }

        /// <summary>Завеса сияния: две волнистые стены света, снизу яркие, кверху тают. x от -1 до 1, y и z от 0 до 1.</summary>
        static Mesh Curtain(Color low, Color high)
        {
            var m = new MeshKit();
            const int parts = 14;
            for (int layer = 0; layer < 2; layer++)
                for (int i = 0; i < parts; i++)
                {
                    float z0 = i / (float)parts, z1 = (i + 1) / (float)parts, phase = layer * 2.1f;
                    float x0 = 0.62f * Mathf.Sin(z0 * 9 + phase), x1 = 0.62f * Mathf.Sin(z1 * 9 + phase);
                    float a = (1 - 0.55f * z0) * (layer == 0 ? 0.85f : 0.55f);
                    Color foot = new Color(low.r, low.g, low.b, a), mid = new Color(Mathf.Lerp(low.r, high.r, 0.6f), Mathf.Lerp(low.g, high.g, 0.6f), Mathf.Lerp(low.b, high.b, 0.6f), a * 0.5f), top = new Color(high.r, high.g, high.b, 0);
                    m.Quad(new Vector3(x0, 0, z0), new Vector3(x1, 0, z1), new Vector3(x1, 0.42f, z1), new Vector3(x0, 0.42f, z0), foot, mid);
                    m.Quad(new Vector3(x0, 0.42f, z0), new Vector3(x1, 0.42f, z1), new Vector3(x1, 1, z1), new Vector3(x0, 1, z0), mid, top);
                }
            return m.Build("curtain");
        }
    }
}
