using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Титан на помосте: каменный, пока алтарь спит, и живой после пробуждения. Аркой вокруг него висят семь самоцветов, сами камни рисует окно (Hud.Jewels).
    /// От найденного к груди Титана тянется луч, а на празднике самоцветы влетают в него и камень раскалывается.
    /// </summary>
    public partial class Podium
    {
        class Jewel
        {
            public MeshRenderer Halo, Ray;
            public Vector3 Home, At;
            /// <summary>Насколько самоцвет горит, от 0 до 1, и полёт к груди Титана от 0 до 1. Отрицательный полёт — висит на месте.</summary>
            public float Lit, Flash, Size, Fly = -1;
            public bool Have, Gone;
        }

        const float TitanSize = 1.12f, ArchWide = 1.78f, ArchHigh = 1.86f, ArchFrom = 1.98f, FlyFor = 0.42f, GemWide = 0.6f;
        /// <summary>Сколько места нужно в кадре арке с самоцветами: в высоту и в ширину.</summary>
        const float TitanRoom = 4.7f, TitanWide = 4.5f;
        static readonly Color hot = new Color(1f, 0.55f, 0.16f, 1);

        /// <summary>Тот из двух, кто сейчас на помосте: живой или спящий в камне.</summary>
        Actor titan;
        Actor live, idol;
        Jewel[] jewels;
        Transform stand;
        readonly Transform[] braziers = new Transform[2];
        float quake, swell, heat;
        bool asleep;
        int chosen;

        public bool TitanShown { get { return now != null && now == titan; } }
        /// <summary>Самоцвет долетел до Титана.</summary>
        public System.Action<int> OnFed;

        /// <summary>Место самоцвета в арке: три слева, три справа, последний над головой. Порядок тот же, что у камней алтаря.</summary>
        static Vector3 Arch(int gem)
        {
            float a = (gem == Content.GemCount - 1 ? 0 : gem < 3 ? gem * 37 - 112 : gem * 37 - 73) * Mathf.Deg2Rad;
            return new Vector3(Mathf.Sin(a) * ArchWide, ArchFrom + Mathf.Cos(a) * ArchHigh, 0.35f);
        }

        /// <summary>Где самоцвет сейчас, чтобы окно поставило на него кнопку.</summary>
        public Vector3 GemAt(int gem) { return root.position + Arch(gem); }

        /// <summary>Каким окно рисует самоцвет поверх сцены: где он сейчас, какой ширины в мире, найден ли. false — уже влетел в Титана.</summary>
        public bool GemLook(int gem, out Vector3 at, out float wide, out bool have)
        {
            Jewel j = jewels[gem];
            at = root.position + j.At;
            wide = j.Size * GemWide;
            have = j.Have;
            return !j.Gone;
        }

        Vector3 Chest { get { return new Vector3(0, titan.Tall * 0.62f, -0.35f); } }

        void BuildTitan()
        {
            titan = live = new Actor(Models.Titan, TitanSize, root, "Titan", true);
            jewels = new Jewel[Content.GemCount];
            var h = new MeshKit();
            const int sides = 20;
            for (int i = 0; i < sides; i++)
            {
                float a = i * Mathf.PI * 2 / sides, b = (i + 1) * Mathf.PI * 2 / sides;
                h.Tri(Vector3.zero, new Vector3(Mathf.Cos(b), Mathf.Sin(b), 0) * 0.62f, new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0) * 0.62f, new Color(1, 1, 1, 0.8f), new Color(1, 1, 1, 0), new Color(1, 1, 1, 0));
            }
            Mesh glare = h.Build("gem glare");
            for (int i = 0; i < jewels.Length; i++)
            {
                var j = jewels[i] = new Jewel { Home = Arch(i) };
                j.Halo = Gfx.Make("gem glare", glare, Gfx.Shine, root, false);
                j.Halo.transform.localPosition = j.Home + new Vector3(0, 0, 0.3f);
                j.Ray = Gfx.Make("gem ray", Ray(j.Home, Chest), Gfx.Shine, root, false);
                j.Ray.transform.localPosition = new Vector3(0, 0, 0.2f);
            }
        }

        /// <summary>Луч от самоцвета к груди: узкий у самоцвета, к Титану расходится и тает.</summary>
        static Mesh Ray(Vector3 from, Vector3 to)
        {
            var k = new MeshKit();
            to.z = from.z = 0;
            Vector3 along = (to - from).normalized, side = new Vector3(-along.y, along.x, 0);
            Color full = new Color(1, 1, 1, 0.75f), none = new Color(1, 1, 1, 0);
            Vector3 mid = Vector3.Lerp(from, to, 0.55f);
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 a = from + side * (0.05f * s), b = mid + side * (0.13f * s), c = to + side * (0.24f * s);
                // Обе стороны видны: порядок вершин зависит от того, с какого края луча они лежат
                Flat(k, from, a, mid, full, none, full, s); Flat(k, a, b, mid, none, none, full, s);
                Flat(k, mid, b, to, full, none, none, s); Flat(k, b, c, to, none, none, none, s);
            }
            return k.Build("gem ray");
        }

        static void Flat(MeshKit k, Vector3 a, Vector3 b, Vector3 c, Color ca, Color cb, Color cc, int side)
        {
            if (side > 0) k.Tri(a, b, c, ca, cb, cc); else k.Tri(a, c, b, ca, cc, cb);
        }

        /// <summary>Ставит Титана на помост. awake — алтарь уже пробуждали, have — какие самоцветы этого круга найдены.</summary>
        public void ShowTitan(bool awake, bool[] have, bool party)
        {
            if (casket != null) { casket.Hide(); casket = null; }
            Dwell(0);
            root.gameObject.SetActive(true);
            foreach (var kv in actors) kv.Value.Go.SetActive(false);
            if (titan == null) BuildTitan();
            if (!awake && idol == null) idol = new Actor(Models.Idol, TitanSize, root, "Titan idol", true);
            Swap(awake);
            bool fresh = now != titan;
            glow = awake ? hot : MeshKit.Hex(0x7A86B8);
            asleep = !awake;
            quake = swell = 0;
            titan.Frozen = asleep;
            if (fresh) { Demo.Clear(); fx.Clear(at); titan.Face(new V2(0, -1)); titan.Reborn(false); turn = turnWant = 10; }
            now = titan;
            strikeIn = 3.2f;
            Fit(true);
            Backlight(1.9f);
            for (int i = 0; i < jewels.Length; i++)
            {
                Jewel j = jewels[i];
                j.Have = have[i];
                j.Lit = have[i] ? 1 : 0;
                j.Flash = 0;
                j.Fly = -1;
                j.Gone = false;
            }
            chosen = party ? -1 : chosen;
        }

        /// <summary>Ставит на помост живого Титана или спящего.</summary>
        void Swap(bool awake)
        {
            titan = awake ? live : idol;
            live.Go.SetActive(awake);
            if (idol != null) idol.Go.SetActive(!awake);
        }

        /// <summary>Под Титана помост шире, а чаши с огнём стоят дальше.</summary>
        void Fit(bool big)
        {
            stand.localScale = big ? new Vector3(1.32f, 1, 1.32f) : Vector3.one;
            for (int i = 0; i < 2; i++) braziers[i].localPosition = new Vector3((i * 2 - 1) * (big ? 2.5f : 2.15f), -0.6f, big ? 1.7f : 0.9f);
            if (jewels == null) return;
            foreach (var j in jewels) { j.Halo.gameObject.SetActive(false); j.Ray.gameObject.SetActive(false); }
            if (big) return;
            live.Go.SetActive(false);
            if (idol != null) idol.Go.SetActive(false);
        }

        public void Choose(int gem) { chosen = gem; if (gem >= 0) jewels[gem].Flash = 0.6f; }

        /// <summary>Самоцвет срывается с места и летит в грудь Титана.</summary>
        public void Feed(int gem) { if (jewels[gem].Fly < 0 && !jewels[gem].Gone) jewels[gem].Fly = 0; }

        /// <summary>Каменная корка разлетается, под ней живой Титан. Разбуженный раньше просто вспыхивает и становится больше.</summary>
        public void Crack()
        {
            Vector3 mid = root.position + Chest;
            fx.Burst(mid + new Vector3(0, 0.3f, 0), MeshKit.Hex(0x8A8590), asleep ? 34 : 12, 5.2f, 0.26f);
            fx.Burst(mid, MeshKit.Hex(0xE8641E), 16, 4.4f, 0.16f);
            if (asleep) fx.Burst(mid + new Vector3(0, 0.5f, 0), MeshKit.Hex(0x7C9A3C), 14, 3.6f, 0.2f); // и мох слетает вместе с коркой
            fx.Rise(root.position + new Vector3(0, 0.1f, 0), hot, 46, 1.3f);
            if (asleep)
            {
                // Корка осыпалась: на месте статуи тот же Титан, только живой, и смотрит туда же
                Swap(true);
                now = titan;
                titan.Face(new V2(Mathf.Sin((180 + turn) * Mathf.Deg2Rad), Mathf.Cos((180 + turn) * Mathf.Deg2Rad)));
                titan.Reborn(false);
            }
            asleep = false;
            titan.Frozen = false;
            swell = heat = 1;
            glow = hot;
            titan.Glint(Color.white);
            titan.Act("CheerTitan", 0.5f);
            Burst();
            strikeIn = 3.4f;
            Jolt();
        }

        void TickTitan(float dt, float time)
        {
            quake = Mathf.MoveTowards(quake, 0, dt * 3.2f);
            swell = Mathf.MoveTowards(swell, 0, dt * 1.5f);
            heat = Mathf.MoveTowards(heat, asleep ? 0 : 0.35f, dt * 0.8f);
            // Камень холодный и тёмный, но с каждым самоцветом в его трещинах разгорается жар
            float share = 0;
            foreach (var j in jewels) share += j.Lit / jewels.Length;
            float beat = 0.5f + 0.5f * Mathf.Sin(time * 2.2f);
            if (asleep)
            {
                float warm = Mathf.Clamp01(share * (0.72f + 0.2f * beat) + quake * 0.5f), tone = Mathf.Lerp(0.62f, 1f, warm);
                titan.Gild(new Color(tone, tone, tone, 1), new Color(1f, 0.5f, 0.15f, 0.28f * quake));
                titan.Face(new V2(Mathf.Sin((180 + turn) * Mathf.Deg2Rad), Mathf.Cos((180 + turn) * Mathf.Deg2Rad)));
            }
            else titan.Gild(Color.white, new Color(1f, 0.6f, 0.2f, 0.05f + 0.35f * swell));
            float shiver = quake > 0 ? Mathf.Sin(time * 70) * quake * 0.03f : 0;
            titan.Grown = 1 + Mathf.Sin(swell * Mathf.PI) * 0.16f;
            titan.Go.transform.localPosition += new Vector3(shiver, 0, 0);

            for (int i = 0; i < jewels.Length; i++)
            {
                Jewel j = jewels[i];
                Color c = Altar.Colors[i];
                j.Flash = Mathf.MoveTowards(j.Flash, 0, dt * 2.2f);
                if (j.Gone) continue;
                Vector3 p = j.Home + new Vector3(0, Mathf.Sin(time * 1.7f + i * 1.3f) * 0.05f, 0);
                float size = (j.Have ? 1.5f : 1.15f) * (1 + j.Flash * 0.4f);
                if (j.Fly >= 0)
                {
                    j.Fly += dt / FlyFor;
                    float k = Mathf.Clamp01(j.Fly);
                    p = Vector3.Lerp(p, Chest, k * k) + new Vector3(0, 0, -Mathf.Sin(k * Mathf.PI) * 0.7f);
                    size *= 1 + Mathf.Sin(k * Mathf.PI) * 0.5f - k * 0.5f;
                    fx.PetTrail(root.position + p, c, 0.34f, 0.2f);
                    if (j.Fly >= 1)
                    {
                        j.Gone = true;
                        j.Halo.gameObject.SetActive(false); j.Ray.gameObject.SetActive(false);
                        quake = 1;
                        titan.Glint(c);
                        fx.Rise(root.position + Chest, c, 12, 0.4f);
                        fx.Bits.Emit(Particles.Star, Particles.Pose.Camera, root.position + Chest + new Vector3(0, 0, -0.6f), Vector3.zero, 0.3f, 0.8f, 2.6f, Color.white, new Color(c.r, c.g, c.b, 0.1f), true);
                        if (OnFed != null) OnFed(i);
                        continue;
                    }
                }
                j.At = p;
                j.Size = size;
                if (j.Halo.gameObject.activeSelf != j.Have) { j.Halo.gameObject.SetActive(j.Have); j.Ray.gameObject.SetActive(j.Have); }
                if (!j.Have) continue;
                j.Halo.transform.localPosition = p + new Vector3(0, 0, 0.3f);
                float wave = 0.75f + 0.25f * Mathf.Sin(time * 2.6f - i * 0.9f);
                Gfx.Color(j.Halo, new Color(c.r, c.g, c.b, 0.55f * wave + j.Flash * 0.4f), Color.clear);
                Gfx.Color(j.Ray, new Color(c.r, c.g, c.b, j.Fly >= 0 ? 0.3f : 0.75f * wave), Color.clear);
            }
            if (asleep) return;
            // Живой Титан дышит углями
            coalIn -= dt;
            for (int guard = 0; coalIn <= 0 && guard < 5; guard++)
            {
                coalIn += 0.05f;
                float up = 0.35f + Random.value * 0.65f;
                fx.Bits.Emit(up > 0.85f ? Particles.Flame : Particles.Glow, Particles.Pose.Camera, root.position + new Vector3((Random.value - 0.5f) * (up > 0.85f ? 0.7f : 1.7f), titan.Tall * up, -0.3f), new Vector3((Random.value - 0.5f) * 0.3f, 0.7f + Random.value * 0.7f, 0),
                    0.6f + Random.value * 0.5f, up > 0.85f ? 0.34f : 0.11f, 0.03f, new Color(1f, 0.7f, 0.25f, 0.9f), new Color(1f, 0.25f, 0.05f, 0f), true);
            }
        }
        float coalIn;
    }
}
