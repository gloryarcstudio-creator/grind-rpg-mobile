using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Приёмы боссов на сцене: полосы и кольцо на земле, каменные и ледяные шипы, холм над тем, кто ползёт под песком, звёзды над оглушённым.</summary>
    public partial class Fx
    {
        /// <summary>Что лежит поверх горящей земли: ничего, могила, багровый знак или стрелы луча.</summary>
        enum Mark { Plain, Pit, Brand, Beam }

        const float ThornStand = 0.55f, MoundSize = 1.1f;
        Mesh brandRim, beamRim;
        Mesh starMesh;
        MeshRenderer safeDisc, mound;
        readonly MeshRenderer[] stars = new MeshRenderer[3];
        float digIn, rageIn, moundUp, frostIn;
        V2 moundWay;

        // ---------- Отметки на земле ----------
        void Shape(Peril p, Mark mark)
        {
            if (p.Mark == mark) return;
            p.Mark = mark;
            p.Rim.gameObject.SetActive(mark >= Mark.Brand);
            p.Fill.gameObject.SetActive(mark == Mark.Pit);
            if (mark == Mark.Brand) p.Rim.GetComponent<MeshFilter>().sharedMesh = brandRim != null ? brandRim : brandRim = BrandRim();
            if (mark == Mark.Beam) p.Rim.GetComponent<MeshFilter>().sharedMesh = beamRim != null ? beamRim : beamRim = BeamRim();
        }

        /// <summary>Рисунок, который пока не нужен: форму и видимость ему даёт Shape.</summary>
        MeshRenderer Dormant(string name)
        {
            MeshRenderer r = Gfx.Make(name, fillMesh, Gfx.Flat, root, false);
            r.gameObject.SetActive(false);
            return r;
        }

        /// <summary>Насколько полоса видна: на площадке башни она кончается у борта, иначе висела бы в воздухе.</summary>
        static float Till(V2 from, V2 way, float far)
        {
            if (!Map.OnArena(from)) return far;
            V2 d = from - Map.Arena(Map.ZoneOf(from));
            float along = d.x * way.x + d.y * way.y, rest = Map.ArenaRadius * Map.ArenaRadius - d.x * d.x - d.y * d.y;
            return Mathf.Min(far, Mathf.Max(0.5f, Mathf.Sqrt(Mathf.Max(0, along * along + rest)) - along));
        }

        static Quaternion Yaw(V2 way) { return Quaternion.Euler(0, Mathf.Atan2(way.x, way.y) * Mathf.Rad2Deg, 0); }

        /// <summary>Отметка под приём босса. ready идёт от нуля до единицы к мигу удара.</summary>
        void MoveMark(Peril p, Hazard h, int i, float ready, float time, float dt)
        {
            float high = 0.08f + i * 0.004f;
            if (h.Shape == HazardShape.Lane)
            {
                Shape(p, Mark.Plain);
                V2 way = (h.To - h.Pos).Norm;
                float long_ = Till(h.Pos, way, V2.Dist(h.Pos, h.To) + h.Radius * (h.Mark ? 0.7f : 0.3f));
                Zone(p.Zone, h.Mark ? Dash : Strip, h.Pos, way, h.Radius, long_, high, ready, StoneHeart);
                if (h.Mark || p.Trail < 0.05f) return;
                // Земля дрожит: по будущей трещине подпрыгивают крошки
                p.Trail = 0;
                Vector3 at = Vector3.Lerp(Gfx.W(h.Pos, 0.1f), Gfx.W(h.To, 0.1f), R);
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, at, Around(0.3f, 0.8f + ready), 0.4f, 0.25f, 0.6f, new Color(0.72f, 0.65f, 0.57f, 0.4f), new Color(0.72f, 0.65f, 0.57f, 0f), false, 0, 0, R * 6);
                return;
            }
            bool ring = h.Shape == HazardShape.Ring;
            Zone(p.Zone, ring ? Hoop : Disc, h.Pos, h.Pos, h.Radius, h.Inner, high, ready, h.Look == HazardLook.Grave ? GraveHeart : h.Of == BossMove.Burrow ? SandHeart : h.Of == BossMove.Ring ? IceHeart : FireHeart);
            if (h.Look == HazardLook.Grave) { PitMark(p, h, high, ready); return; }
            Shape(p, Mark.Plain);
            if (p.Trail < 0.02f) return;
            p.Trail = 0;
            if (h.Of == BossMove.Burrow) { Sand(Gfx.W(h.Pos, 0.1f) + Around(h.Radius * Mathf.Sqrt(R) * 0.8f, 0), 1 + 2 * ready, 0.5f + ready * 0.5f); return; }
            // Иней оседает там, где вырастет лёд
            float a = ring ? Mathf.Lerp(h.Inner, h.Radius, Mathf.Sqrt(R)) : h.Radius * Mathf.Sqrt(R);
            Bits.Emit(Particles.Snow, Particles.Pose.Camera, Gfx.W(h.Pos, 1.2f - ready * 0.6f) + Around(a, R * 0.6f), new Vector3(0, -0.9f, 0), 0.6f, 0.2f, 0.12f, new Color(0.85f, 0.97f, 1f, 0.9f), new Color(0.6f, 0.9f, 1f, 0f), true, 0, 0, R * 6, 3);
        }

        /// <summary>Пока вокруг растёт кольцо, голубой круг в середине показывает, куда бежать.</summary>
        void Safe(List<Hazard> list, float time)
        {
            Hazard ring = null;
            foreach (var h in list) if (h.Shape == HazardShape.Ring) ring = h;
            bool on = ring != null;
            if (safeDisc == null)
            {
                if (!on) return;
                safeDisc = NewZone("safe");
            }
            if (safeDisc.gameObject.activeSelf != on) safeDisc.gameObject.SetActive(on);
            if (!on) return;
            Zone(safeDisc, Disc, ring.Pos, ring.Pos, ring.Inner * 0.96f, 0, 0.07f, -1, new Color(0.4f, 1f, 0.7f), 0.8f + 0.2f * Mathf.Sin(time * 9));
        }

        // ---------- Удары ----------
        /// <summary>Приём сработал. from и to — концы полосы, у круга и кольца from — середина.</summary>
        public void Strike(BossMove of, HazardShape shape, V2 from, V2 to, float radius)
        {
            if (of >= BossMove.Shards) { FormStrike(of, from, radius); return; }
            if (of == BossMove.Cracks)
            {
                V2 way = (to - from).Norm;
                float far = Till(from, way, V2.Dist(from, to)), step = Mathf.Max(1, Mathf.Round((far - 0.5f) / 1.45f));
                for (int i = 0; i < step; i++) Sprout("big_crag", from + way * (0.5f + (i + 0.5f) * (far - 0.5f) / step), Yaw(i % 2 == 0 ? way : way * -1), i * 0.03f, 1, ThornStand);
                to = from + way * far;
                for (int i = 0; i < 5; i++)
                {
                    V2 at = from + (to - from) * ((i + 0.6f) / 5f);
                    Burst(Gfx.W(at, 0.3f), MeshKit.Hex(0x8D8073), 1, 3.6f, 0.22f);
                    Dust(Gfx.W(at, 0.15f), MeshKit.Hex(0xBBAA94), 2, 1.7f, 1.1f);
                }
                return;
            }
            if (of == BossMove.Ring)
            {
                bool ring = shape == HazardShape.Ring;
                Sprout(ring ? "big_ring" : "big_frost", from, Quaternion.Euler(0, R * 360, 0), 0, ring ? 1 : Content.RingInner / 3f, 0.7f);
                Ring(from, new Color(0.6f, 0.92f, 1f, 1f), radius * 1.12f, 0.45f);
                for (int i = ring ? 34 : 18; i > 0; i--)
                {
                    float a = ring ? Mathf.Lerp(Content.RingInner, radius, Mathf.Sqrt(R)) : radius * Mathf.Sqrt(R);
                    Vector3 at = Gfx.W(from, 0.3f) + Around(a, 0);
                    Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3(0, 1.5f + R * 3, 0), 0.45f + R * 0.3f, 0.5f + R * 0.4f, 0.05f, new Color(0.75f, 0.95f, 1f, 0.75f), new Color(0.4f, 0.8f, 1f, 0f), true, 3);
                    if (R < 0.5f) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, Around(1.5f, 2.5f + R * 3), 0.45f, 0.24f, 0.05f, Color.white, new Color(0.5f, 0.9f, 1f, 0.6f), true, 11);
                }
                return;
            }
            if (of == BossMove.Raise) return; // мертвецов рисует Unearth
            // Снизу вырвался Царь-скорпион
            Ring(from, new Color(1f, 0.82f, 0.45f, 1f), radius * 1.3f, 0.45f);
            Burst(Gfx.W(from, 0.3f), MeshKit.Hex(0xD9B06C), 18, 6f, 0.24f);
            for (int i = 0; i < 40; i++) Sand(Gfx.W(from, 0.2f) + Around(radius * 0.6f * R, 0), 3f + R * 5f, 1.1f + R * 0.9f);
            Dust(Gfx.W(from, 0.2f), MeshKit.Hex(0xE3BF85), 16, 5f, 1.8f);
            Scar(from, radius * 1.05f);
            moundUp = 0;
        }

        void Sand(Vector3 at, float up, float size)
        {
            Bits.Emit(Particles.Puff, Particles.Pose.Camera, at, Around(0.4f + R * up * 0.3f, up * (0.6f + R * 0.5f)), 0.5f + R * 0.4f, size * 0.45f, size * 1.2f, new Color(0.93f, 0.78f, 0.52f, 0.6f), new Color(0.9f, 0.76f, 0.52f, 0f), false, 7, 0.8f, R * 6, (R - 0.5f) * 3);
        }

        /// <summary>Большое, что вырастает из земли кусок за куском: ледяное поле, корни, каменная гряда. Растёт и вянет так же, как заклинания в Strikes.cs.</summary>
        class Growth { public MeshRenderer Look; public MeshFilter Filter; public float Age, Late, Stand; public bool Bones; public Quaternion Turn; public Color Tone, Edge; }
        readonly List<Growth> growths = new List<Growth>();
        const float GrowthRise = 0.26f, GrowthFade = 0.4f;

        /// <param name="late">Через сколько секунд начать.</param>
        /// <param name="stand">Сколько стоять, пока не начнёт вянуть.</param>
        void Sprout(string model, V2 at, Quaternion turn, float late, float size, float stand)
        {
            Growth g = growths.Find(x => !x.Look.gameObject.activeSelf);
            if (g == null)
            {
                g = new Growth { Look = Gfx.Make("growth", Models.Env(model).Mesh, Gfx.Bloom, root) };
                g.Filter = g.Look.GetComponent<MeshFilter>();
                growths.Add(g);
            }
            bool ice = model == "big_ring" || model == "big_frost" || model == "hit_ice", roots = model == "big_roots", moon = model == "big_moon";
            g.Filter.sharedMesh = Models.Env(model).Mesh;
            g.Age = 0; g.Late = late; g.Stand = stand; g.Turn = turn;
            g.Bones = model == "big_hands0" || model == "big_hands1";
            g.Tone = ice || roots || moon || g.Bones ? Color.white : Earth(at);
            g.Edge = g.Bones ? MeshKit.Shade(SoulGreen, 0.55f) : moon ? Aspect.Of(BossMove.Shards).Main : Edge(ice ? Bloom.Ice : roots ? Bloom.Thorn : Bloom.Rock);
            g.Look.transform.position = Gfx.W(at);
            g.Look.transform.rotation = turn;
            g.Look.transform.localScale = Vector3.one * size;
            Gfx.Color(g.Look, Fade(g.Tone, 0), Fade(g.Edge, 0));
            g.Look.gameObject.SetActive(true);
        }

        void Growths(float dt)
        {
            foreach (var g in growths)
            {
                if (!g.Look.gameObject.activeSelf) continue;
                g.Age += dt;
                float k = g.Age - g.Late;
                if (k > GrowthRise + g.Stand + GrowthFade) { g.Look.gameObject.SetActive(false); continue; }
                Gfx.Color(g.Look, Fade(g.Tone, Mathf.Clamp01(k / GrowthRise)), Fade(g.Edge, Mathf.Clamp01((k - GrowthRise - g.Stand) / GrowthFade)));
                // Костяные руки шарят: качаются вокруг своего места
                if (g.Bones) g.Look.transform.rotation = Quaternion.Euler(4 * Mathf.Sin(g.Age * 13), 0, 4 * Mathf.Sin(g.Age * 17 + 1)) * g.Turn * Quaternion.Euler(0, 7 * Mathf.Sin(g.Age * 9), 0);
            }
        }

        /// <summary>Всё, что выросло из земли от приёмов.</summary>
        void TickBoss(float dt)
        {
            Growths(dt);
            Melts(dt);
        }

        /// <summary>Холм над боссом, который ползёт под песком. e == null — никто не ползёт.</summary>
        public void Dig(float dt, float time, Enemy e)
        {
            moundUp = Mathf.MoveTowards(moundUp, e != null ? 1 : 0, dt * 5);
            bool on = moundUp > 0;
            if (mound == null)
            {
                if (!on) return;
                mound = Gfx.Make("mound", Models.Env("mound0").Mesh, Gfx.Lit, root);
            }
            if (mound.gameObject.activeSelf != on) mound.gameObject.SetActive(on);
            if (!on) return;
            if (e != null)
            {
                // Борозда длинная, поэтому вал поворачивает плавно
                if (moundUp < 0.3f || moundWay.SqrLen < 0.01f) moundWay = e.Dir;
                moundWay = (moundWay + (e.Dir + moundWay * -1) * Mathf.Min(1, dt * 7)).Norm;
                mound.transform.position = Gfx.W(e.Pos, 0);
                mound.transform.rotation = Yaw(moundWay) * Quaternion.Euler(0, 5 * Mathf.Sin(time * 11), 0);
            }
            float shiver = 1 + 0.05f * Mathf.Sin(time * 34);
            mound.transform.localScale = new Vector3(moundUp, moundUp * shiver, moundUp) * MoundSize;
            digIn -= dt;
            if (e == null || digIn > 0) return;
            digIn = 0.035f;
            Vector3 back = new Vector3(e.Dir.x, 0, e.Dir.y);
            Sand(Gfx.W(e.Pos, 0.3f) - back * (0.5f + R) + Around(0.9f * R, 0), 1.6f, 0.9f);
            if (R < 0.25f) Burst(Gfx.W(e.Pos, 0.4f), MeshKit.Hex(0xD9B06C), 1, 2.6f, 0.14f);
        }

        /// <summary>Три звезды кружат над головой оглушённого. e == null — никто не оглушён.</summary>
        public void Dizzy(float time, Enemy e, float high)
        {
            bool on = e != null;
            if (stars[0] == null)
            {
                if (!on) return;
                starMesh = Star();
                for (int i = 0; i < stars.Length; i++) stars[i] = Gfx.Make("star", starMesh, Gfx.Flat, root, false);
            }
            for (int i = 0; i < stars.Length; i++)
            {
                if (stars[i].gameObject.activeSelf != on) stars[i].gameObject.SetActive(on);
                if (!on) continue;
                float a = time * 4.6f + i * Mathf.PI * 2 / stars.Length;
                stars[i].transform.position = Gfx.W(e.Pos + e.Dir * (e.Def.Radius * 0.8f), high) + new Vector3(Mathf.Cos(a) * 0.95f, 0.1f * Mathf.Sin(a * 2), Mathf.Sin(a) * 0.6f);
                stars[i].transform.rotation = cam.transform.rotation * Quaternion.Euler(0, 0, 18 * Mathf.Sin(time * 5 + i));
                stars[i].transform.localScale = Vector3.one * (0.42f * Mathf.Clamp01(e.Stun * 4) * (1 + 0.2f * Mathf.Sin(a)));
            }
        }

        /// <summary>Пятиконечная звезда с тёмным контуром, стоит лицом к камере.</summary>
        static Mesh Star()
        {
            var m = new MeshKit();
            for (int layer = 0; layer < 2; layer++)
            {
                float size = layer == 0 ? 1.28f : 1f, z = layer == 0 ? 0.02f : 0;
                for (int i = 0; i < 10; i++)
                {
                    float a = i * Mathf.PI / 5, b = (i + 1) * Mathf.PI / 5, ra = (i % 2 == 0 ? 1f : 0.46f) * size, rb = (i % 2 == 0 ? 0.46f : 1f) * size;
                    Color edge = layer == 0 ? MeshKit.Hex(0x5A3410) : MeshKit.Hex(i % 2 == 0 ? 0xFFB52E : 0xFFD55A);
                    m.Tri(new Vector3(0, 0, z), new Vector3(Mathf.Sin(a) * ra, Mathf.Cos(a) * ra, z), new Vector3(Mathf.Sin(b) * rb, Mathf.Cos(b) * rb, z), layer == 0 ? edge : MeshKit.Hex(0xFFE98A), edge, edge);
                }
            }
            return m.Build("star");
        }

        /// <summary>Над разъярённым боссом поднимаются красные искры.</summary>
        public void Rage(float dt, Enemy e, float tall)
        {
            rageIn -= dt;
            if (e == null || rageIn > 0) return;
            rageIn = 0.045f;
            Vector3 at = Gfx.W(e.Pos, tall * (0.15f + 0.6f * R)) + Around(e.Def.Radius * (0.5f + 0.6f * R), 0);
            Bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3((R - 0.5f) * 0.5f, 1.4f + R * 1.4f, 0), 0.5f + R * 0.4f, 0.16f + R * 0.16f, 0.02f, new Color(1f, 0.38f, 0.16f, 1f), new Color(1f, 0.1f, 0.05f, 0.2f), true, 0, 0.5f, 0, 0, 1.4f);
            if (R < 0.35f) Bits.Emit(Particles.Flame, Particles.Pose.Camera, at, new Vector3(0, 1.2f, 0), 0.4f, 0.5f, 0.1f, new Color(1f, 0.32f, 0.12f, 0.55f), new Color(1f, 0.08f, 0.02f, 0.05f), true, 0, 0, R - 0.5f, R - 0.5f);
        }

        /// <summary>Рык: волны от босса и пыль, которую сдуло вокруг. cold — вой некроманта, волны зелёные.</summary>
        public void Roar(V2 at, Color dust, bool cold = false)
        {
            Ring(at, cold ? SoulGreen : new Color(1f, 0.42f, 0.25f, 1f), 7.5f, 0.6f);
            Ring(at, cold ? SoulPale : new Color(1f, 0.75f, 0.5f, 0.8f), 4.8f, 0.45f);
            for (int i = 0; i < 18; i++)
            {
                float a = i * Mathf.PI / 9;
                var way = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                Bits.Emit(Particles.Puff, Particles.Pose.Camera, Gfx.W(at, 0.2f) + way * 1.2f, way * 7f + Vector3.up * 0.4f, 0.6f, 0.6f, 1.6f, Fade(dust, 0.62f), Fade(dust, 0), false, 0, 3.2f, R * 6, 1);
            }
        }

        /// <summary>Отряд скован холодом: снежинки вокруг ног.</summary>
        public void Frost(float dt, bool on, V2 at)
        {
            frostIn -= dt;
            if (!on || frostIn > 0) return;
            frostIn = 0.05f;
            Bits.Emit(Particles.Snow, Particles.Pose.Camera, Gfx.W(at, 0.3f + R) + Around(0.7f * R, 0), Around(0.3f, 0.3f), 0.6f, 0.18f, 0.08f, new Color(0.8f, 0.96f, 1f, 1f), new Color(0.5f, 0.85f, 1f, 0f), true, 0, 0, R * 6, 3);
        }
    }
}
