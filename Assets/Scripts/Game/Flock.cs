using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Выстрелы Ворона: вспышка и дым мушкета, веер картечи и его стая.</summary>
    public partial class Fx
    {
        /// <summary>Сколько птиц в стае. Каждая успевает клюнуть и вернуться, пока падают остальные.</summary>
        const int FlockSize = 6;
        /// <summary>Где у стрелка дуло, когда он целится: высота и вынос вперёд.</summary>
        /// <summary>Где у стрелка дуло: стоя от плеча, с колена, от бедра.</summary>
        public const float MuzzleHigh = 1.46f, MuzzleKneel = 1.18f, MuzzleHip = 1.12f;
        const float MuzzleFar = 1.15f;

        static readonly Color flash = new Color(1f, 0.94f, 0.72f, 1f), powder = new Color(1f, 0.6f, 0.16f, 1f), smoke = new Color(0.86f, 0.84f, 0.8f, 0.5f), feather = MeshKit.Hex(0x4E68A8);
        readonly List<MeshRenderer> ravens = new List<MeshRenderer>();
        MeshRenderer volley;
        Mesh volleyMesh;
        float volleyLeft;
        const float VolleyTime = 0.3f;

        /// <summary>Выстрел из мушкета: вспышка у дула, искры вперёд и облако дыма, которое остаётся висеть.</summary>
        public void Muzzle(V2 from, V2 dir, float power, float high = MuzzleHigh)
        {
            Vector3 way = new Vector3(dir.x, 0, dir.y), side = new Vector3(dir.y, 0, -dir.x), tip = Gfx.W(from, high) + way * MuzzleFar;
            Bits.Emit(Particles.Star, Particles.Pose.Camera, tip + way * 0.15f, way * 2, 0.09f, 0.9f * power, 1.9f * power, flash, Fade(powder, 0.2f), true, 0, 0, R * 6);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, tip, Vector3.zero, 0.14f, 2.6f * power, 1f, Fade(powder, 0.75f), Fade(powder, 0), true);
            int n = (int)((Quality.Level == Quality.Fast ? 3 : 6) * power);
            for (int i = 0; i < n; i++)
            {
                Vector3 v = way * (6 + R * 9) + side * ((R - 0.5f) * 5) + Vector3.up * ((R - 0.3f) * 3);
                Bits.Emit(Particles.Spark, Particles.Pose.Along, tip, v, 0.16f + R * 0.14f, 0.34f, 0.05f, flash, Fade(powder, 0.4f), true, 6);
            }
            for (int i = 0; i < n; i++)
            {
                Vector3 v = way * (0.8f + R * 2.6f) + Around(0.35f, 0.25f + R * 0.4f);
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, tip + way * (R * 0.5f), v, 0.6f + R * 0.5f, 0.35f, (0.95f + R * 0.5f) * power, smoke, Fade(smoke, 0), false, -0.3f, 2.2f, R * 6, (R - 0.5f) * 2);
            }
        }

        /// <summary>Картечь: светлый веер по земле, дробинки до его края и пыль там, где они легли.</summary>
        public void Volley(V2 from, V2 to)
        {
            V2 run = to - from;
            V2 dir = run.Norm;
            float yaw = Mathf.Atan2(dir.x, dir.y), half = Mathf.Acos(Content.ScatterCos);
            Muzzle(from, dir, 1.7f, MuzzleHip);
            if (volley == null)
            {
                volleyMesh = Spread(half);
                volley = Gfx.Make("volley", volleyMesh, Gfx.Flat, root, false);
            }
            volley.gameObject.SetActive(true);
            volley.transform.position = Gfx.W(from, 0.09f);
            volley.transform.rotation = Quaternion.Euler(0, yaw * Mathf.Rad2Deg, 0);
            volley.transform.localScale = Vector3.one * run.Len;
            volleyLeft = VolleyTime;
            int n = Quality.Level == Quality.Fast ? 11 : 21;
            for (int i = 0; i < n; i++)
            {
                float a = yaw + half * ((i + 0.5f) / n * 2 - 1), far = run.Len * (0.72f + 0.28f * R), time = 0.17f + R * 0.04f;
                Vector3 way = On(a, 1, 0), start = Gfx.W(from, 1.1f) + way * MuzzleFar, end = Gfx.W(from, 0.15f) + way * far;
                Bits.Emit(Particles.Spark, Particles.Pose.Along, start, (end - start) * (1 / time), time, 0.85f, 0.3f, flash, Fade(powder, 0.8f), true);
                if (i % 2 == 0) Bits.Emit(Particles.Puff, Particles.Pose.Camera, end, way * 1.2f + Vector3.up * (0.6f + R), 0.5f, 0.25f, 0.8f, new Color(0.86f, 0.78f, 0.64f, 0.5f), new Color(0.86f, 0.78f, 0.64f, 0f), false, 0, 2, R * 6);
            }
        }

        /// <summary>Веер картечи единичной длины: у стрелка прозрачный, к краю светлее.</summary>
        static Mesh Spread(float half)
        {
            var m = new MeshKit();
            const int n = 12;
            Color near = new Color(1, 1, 1, 0.1f), mid = new Color(1, 1, 1, 0.95f), far = new Color(1, 1, 1, 0);
            for (int i = 0; i < n; i++)
            {
                Vector3 a = On(Mathf.Lerp(-half, half, i / (float)n), 1, 0), b = On(Mathf.Lerp(-half, half, (i + 1f) / n), 1, 0);
                m.Tri(a * 0.12f, a * 0.7f, b * 0.7f, near, mid, mid); m.Tri(a * 0.12f, b * 0.7f, b * 0.12f, near, mid, near);
                m.Tri(a * 0.7f, a, b, mid, far, far); m.Tri(a * 0.7f, b, b * 0.7f, mid, far, mid);
            }
            return m.Build("volley");
        }

        /// <summary>Через сколько секунд Ворон выстрелит в небо и откуда: так он зовёт стаю.</summary>
        float skyShot;
        V2 skyFrom, skyWay;

        void TickVolley(float dt)
        {
            if (skyShot > 0 && (skyShot -= dt) <= 0)
            {
                Vector3 tip = Gfx.W(skyFrom, 2.8f) + new Vector3(skyWay.y, 0, -skyWay.x) * 0.36f;
                Bits.Emit(Particles.Star, Particles.Pose.Camera, tip, Vector3.up * 2, 0.12f, 1.1f, 2.4f, flash, Fade(powder, 0.2f), true, 0, 0, R * 6);
                Bits.Emit(Particles.Glow, Particles.Pose.Camera, tip, Vector3.zero, 0.2f, 3.2f, 1.2f, Fade(powder, 0.8f), Fade(powder, 0), true);
                for (int i = 0; i < 8; i++) Bits.Emit(Particles.Spark, Particles.Pose.Along, tip, Around(1.4f, 8 + R * 6), 0.3f, 0.36f, 0.05f, flash, Fade(powder, 0.4f), true, 6);
                for (int i = 0; i < 5; i++) Bits.Emit(Particles.Puff, Particles.Pose.Camera, tip, Around(0.5f, 1 + R * 1.6f), 0.8f + R * 0.4f, 0.4f, 1.3f, smoke, Fade(smoke, 0), false, 0, 2, R * 6);
            }
            if (volleyLeft <= 0) return;
            volleyLeft -= dt;
            if (volleyLeft <= 0) { volley.gameObject.SetActive(false); return; }
            float k = volleyLeft / VolleyTime;
            Gfx.Color(volley, new Color(1f, 0.72f, 0.3f, 0.6f * k * k), Color.clear);
        }

        // ---------- Воронья стая ----------
        /// <summary>Стая слетается, кружит над героем, и птицы по очереди падают на врагов. Место каждой считается от времени приёма, поэтому удар на экране совпадает с уроном.</summary>
        void Murder(Show s, Feat f, CrownDef d, float dt)
        {
            bool fresh = s.Parts == null;
            if (fresh)
            {
                s.Parts = new MeshRenderer[FlockSize];
                for (int i = 0; i < FlockSize; i++)
                {
                    if (ravens.Count > 0) { s.Parts[i] = ravens[ravens.Count - 1]; ravens.RemoveAt(ravens.Count - 1); s.Parts[i].gameObject.SetActive(true); }
                    else s.Parts[i] = Gfx.Make("raven", Birds.Crow(1), Gfx.Lit, root);
                    Gfx.Color(s.Parts[i], new Color(0.62f, 0.64f, 0.74f, 1f), new Color(0.2f, 0.32f, 0.8f, 0.05f));
                }
                s.Turn = R * 6;
                s.Was = new Vector3[FlockSize];
            }
            float age = f.Age + s.Past, come = Mathf.Clamp01(age / d.Delay), leave = Mathf.Clamp01((age - d.Time) / FlockAway), open = 1 - (1 - come) * (1 - come);
            s.Turn += dt * 3.2f;
            // На помосте камера близко: стая меньше и держится за спиной героя, а не между ним и камерой
            bool stage = f.By == null;
            float wide = stage ? 0.62f : 1;
            Vector3 mid = Gfx.W(f.At) + new Vector3(0, stage ? 0.35f : 0, stage ? 1.7f : 0);
            Floor(s, f.At, 2.3f, new Color(0.16f, 0.2f, 0.42f, 0.3f * open * (1 - leave)));
            bool trail = s.In <= 0;
            if (trail) s.In = 0.022f * Thin;
            for (int i = 0; i < FlockSize; i++)
            {
                float a = s.Turn + i * Mathf.PI * 2 / FlockSize, r = Mathf.Lerp(stage ? 5f : 8.5f, 1.75f + 0.25f * Mathf.Sin(s.Turn * 1.7f + i * 2), open) + leave * leave * 9;
                Vector3 air = mid + On(a, r, Mathf.Lerp(6.5f, (stage ? 2.4f : 3.35f) + 0.22f * Mathf.Sin(s.Turn * 2.3f + i * 1.7f), open) + leave * leave * 5), at = air;
                float dive = 0;
                // Какой удар у этой птицы сейчас: первый, от которого она ещё не вернулась
                for (int hit = i; hit < d.Hits; hit += FlockSize)
                {
                    float k = age - d.Delay - d.Step * hit;
                    if (k < -Content.FlockDive || k > FlockBack) continue;
                    dive = k < 0 ? Mathf.Pow(1 + k / Content.FlockDive, 1.7f) : 1 - Mathf.SmoothStep(0, 1, k / FlockBack);
                    at = Vector3.Lerp(air, Quarry(f, hit), dive);
                    if (k > 0) at.y += Mathf.Sin(k / FlockBack * Mathf.PI) * 0.5f;
                    break;
                }
                Transform t = s.Parts[i].transform;
                Vector3 go = fresh ? On(a + Mathf.PI * 0.5f, 1, 0) : at - s.Was[i];
                s.Was[i] = at;
                float flat = Mathf.Sqrt(go.x * go.x + go.z * go.z), pitch = Mathf.Clamp(Mathf.Atan2(-go.y, Mathf.Max(0.001f, flat)) * Mathf.Rad2Deg, -50, 62);
                t.position = at;
                if (flat > 0.001f) t.rotation = Quaternion.Euler(pitch, Mathf.Atan2(go.x, go.z) * Mathf.Rad2Deg, dive > 0.05f ? 0 : -24);
                t.localScale = Vector3.one * ((1.35f + 0.35f * dive) * wide);
                // Падает, сложив крылья, а в кругу машет
                int beat = (int)(age * 13 + i * 1.3f) % 4;
                s.Parts[i].GetComponent<MeshFilter>().sharedMesh = Birds.Crow(dive > 0.3f && go.y < 0 ? 1 : beat == 0 ? 1 : beat == 2 ? 3 : 2);
                if (!trail || dive < 0.1f) continue;
                Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, Vector3.zero, 0.24f, 0.62f, 0.08f, new Color(0.3f, 0.45f, 1f, 0.55f), new Color(0.2f, 0.25f, 0.8f, 0f), true);
            }
        }

        /// <summary>За сколько секунд птица возвращается в круг и за сколько стая улетает.</summary>
        const float FlockBack = 0.6f, FlockAway = 0.7f;

        /// <summary>Куда падает птица. На помосте врагов нет, там стая бьёт в землю по сторонам от героя.</summary>
        static Vector3 Quarry(Feat f, int hit)
        {
            Enemy e = hit < f.Prey.Count ? f.Prey[hit] : null;
            if (e != null) return Gfx.W(e.Pos, Mathf.Min(1.5f, Models.Enemy(e.Def).Height * e.Def.Scale * 0.6f));
            float a = hit * 2.4f;
            return Gfx.W(f.At, 0.5f) + new Vector3((hit % 2 == 0 ? 1 : -1) * (1.05f + 0.3f * Mathf.Sin(a)), 0, 0.7f + 0.5f * Mathf.Cos(a));
        }

        /// <summary>Птица клюнула: перья в стороны и синяя вспышка.</summary>
        void Pecked(V2 at, float high)
        {
            Vector3 p = Gfx.W(at, high);
            Bits.Emit(Particles.Star, Particles.Pose.Camera, p - cam.transform.forward * 0.4f, Vector3.zero, 0.14f, 0.7f, 1.5f, new Color(0.8f, 0.88f, 1f, 1f), new Color(0.3f, 0.45f, 1f, 0.2f), true, 0, 0, R * 6);
            for (int i = Quality.Level == Quality.Fast ? 3 : 6; i > 0; i--)
                Bits.Emit(Particles.Leaf, Particles.Pose.Camera, p, Around(1.6f, 1.4f + R * 1.8f), 0.7f + R * 0.3f, 0.3f, 0.2f, i % 2 == 0 ? feather : MeshKit.Hex(0x232A40), Fade(feather, 0), false, 4.5f, 1.4f, R * 6, (R - 0.5f) * 9);
        }
    }
}
