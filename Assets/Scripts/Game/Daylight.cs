using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Живой свет над землёй: тени облаков плывут по земле, траве и воде, порывы ветра бегут по траве светлыми волнами,
    /// а у кромки деревьев сквозь кроны падают лучи с пылинками. Сами тени и волны рисуют шейдеры (EmberCloud и EmberGust
    /// в EmberCommon.cginc), здесь решается, куда всё уплыло и насколько оно заметно. На правила не влияет.
    /// </summary>
    public class Daylight
    {
        /// <summary>Лес, каменоломня, перевал, пески, гора, погост: насколько густа тень облака.</summary>
        static readonly float[] thick = { 0.55f, 0.62f, 0.5f, 0.4f, 0.55f, 0.6f };

        const int Lamps = 6;
        const float High = 6.4f, Lean = 2.5f, Reach = 11;

        class Beam { public Vector3 At; public float Wide, Phase; }

        readonly World world;
        readonly Particles bits;
        readonly List<Beam> beams = new List<Beam>();
        readonly MeshRenderer[] shafts = new MeshRenderer[Lamps], pools = new MeshRenderer[Lamps];
        float cloud, gust, power = -1, motes;

        static float R { get { return Random.value; } }

        public Daylight(World world, Transform stage, Particles bits)
        {
            this.world = world; this.bits = bits;
            for (int i = 0; i < world.Map.Props.Count; i++)
            {
                Prop p = world.Map.Props[i];
                bool crown = p.Kind == PropKind.Tree || p.Kind == PropKind.Pine || p.Kind == PropKind.SnowPine || p.Kind == PropKind.Yew;
                if (!crown || MeshKit.Hash(i + 4100) > 0.55f) continue;
                // Луч проходит перед кроной и ложится справа от ствола: на тёмной листве он виден лучше всего
                V2 at = p.A + new V2(0.9f + MeshKit.Hash(i + 4250) * 0.7f, -1.2f - MeshKit.Hash(i + 4200) * 0.8f);
                bool near = false;
                foreach (var b in beams) if ((b.At - Gfx.W(at)).sqrMagnitude < 5 * 5) near = true;
                foreach (var h in world.Map.Hearths) if (V2.Dist(h.Pos, at) < 4) near = true;
                if (!near) beams.Add(new Beam { At = Gfx.W(at), Wide = 0.8f + MeshKit.Hash(i + 4300) * 0.5f, Phase = MeshKit.Hash(i + 4400) * 6.3f });
            }
            Mesh shaft = Shaft(), pool = Pool();
            for (int i = 0; i < Lamps; i++)
            {
                shafts[i] = Gfx.Make("sunbeam", shaft, Gfx.Shine, stage, false);
                pools[i] = Gfx.Make("sun pool", pool, Gfx.Shine, stage, false);
                shafts[i].gameObject.SetActive(false);
                pools[i].gameObject.SetActive(false);
            }
        }

        /// <summary>Три полосы света разной ширины: ярче посередине, а к краям, к кроне и к земле тают.</summary>
        static Mesh Shaft()
        {
            var m = new MeshKit();
            float[] mid = { 0, -0.62f, 0.55f }, half = { 0.34f, 0.2f, 0.15f }, glow = { 1, 0.62f, 0.5f };
            float[] rows = { 0, 0.16f, 0.6f, 1 }, bright = { 0, 1, 0.62f, 0 };
            for (int s = 0; s < mid.Length; s++)
                for (int r = 0; r + 1 < rows.Length; r++)
                    for (int side = -1; side <= 1; side += 2)
                    {
                        Vector3 lowIn = Along(rows[r], mid[s]), highIn = Along(rows[r + 1], mid[s]);
                        Vector3 lowOut = Along(rows[r], mid[s] + side * half[s]), highOut = Along(rows[r + 1], mid[s] + side * half[s]);
                        Color low = new Color(1, 1, 1, bright[r] * glow[s]), high = new Color(1, 1, 1, bright[r + 1] * glow[s]), none = new Color(1, 1, 1, 0);
                        m.Tri(lowIn, highIn, lowOut, low, high, none);
                        m.Tri(lowOut, highIn, highOut, none, high, none);
                    }
            return m.Build("sunbeam");
        }

        /// <summary>Точка луча: k — от земли к кроне, x — поперёк. Кверху луч чуть уже и уходит влево, к солнцу.</summary>
        static Vector3 Along(float k, float x) { return new Vector3(x * (1.15f - 0.4f * k) - Lean * k, 0.03f + High * k, 0); }

        static Mesh Pool()
        {
            var m = new MeshKit();
            const int sides = 20;
            Color mid = new Color(1, 1, 1, 1), half = new Color(1, 1, 1, 0.55f), none = new Color(1, 1, 1, 0);
            for (int i = 0; i < sides; i++)
            {
                float a = i * Mathf.PI * 2 / sides, b = (i + 1) * Mathf.PI * 2 / sides;
                Vector3 p = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a) * 0.62f), q = new Vector3(Mathf.Cos(b), 0, Mathf.Sin(b) * 0.62f);
                m.Tri(Vector3.zero, q * 0.5f, p * 0.5f, mid, half, half);
                m.Tri(p * 0.5f, q * 0.5f, q, half, half, none);
                m.Tri(p * 0.5f, q, p, half, none, none);
            }
            return m.Build("sun pool");
        }

        /// <summary>indoors — на экране помост с героями или вершина башни: там облаков и лучей нет.</summary>
        public void Tick(float dt, float time, Vector3 focus, Skies skies, bool indoors)
        {
            int land = Mathf.Clamp(Map.ZoneOf(new V2(focus.x, focus.z)), 0, 5);
            Mood mood = Mood.Of(world.Circle);
            bool night = mood.Torch > 0.5f;
            float foul = Mathf.Clamp01(skies.Tone); // в ненастье небо затянуто целиком, отдельных теней нет
            float want = thick[land] * (night ? 0.8f : 1) * (1 - 0.7f * foul);
            power = power < 0 ? want : Mathf.MoveTowards(power, want, dt * 0.2f);
            // Рисунок повторяется, поэтому пройденный путь можно сбрасывать каждые двадцать повторов
            cloud = Mathf.Repeat(cloud + dt * 0.014f * skies.Wind, 20);
            gust = Mathf.Repeat(gust + dt * 0.13f * skies.Wind, 10);
            Gfx.Cloud(new Vector2(20 - cloud, 10 - cloud * 0.5f), indoors ? 0 : power, gust);
            Beams(dt, time, focus, mood, night, indoors ? 0 : 1 - foul);
        }

        void Beams(float dt, float time, Vector3 focus, Mood mood, bool night, float clear)
        {
            int n = 0;
            if (clear > 0.02f)
                foreach (var b in beams)
                {
                    float dx = Mathf.Abs(b.At.x - focus.x), dz = Mathf.Abs(b.At.z - focus.z);
                    if (n >= Lamps || dx > Reach || dz > Reach + 4) continue;
                    // Луч дышит: крона качается, солнце то проглянет, то спрячется
                    float a = clear * (0.62f + 0.38f * Mathf.Sin(time * 0.42f + b.Phase)) * Mathf.Clamp01((Reach - dx) * 0.5f);
                    Color c = Tone(b.At.z, mood, night);
                    shafts[n].gameObject.SetActive(true);
                    shafts[n].transform.position = b.At;
                    shafts[n].transform.localScale = new Vector3(b.Wide, 1, 1);
                    Gfx.Color(shafts[n], new Color(c.r, c.g, c.b, c.a * a), Color.clear);
                    pools[n].gameObject.SetActive(true);
                    pools[n].transform.position = b.At + Vector3.up * 0.04f;
                    pools[n].transform.localScale = new Vector3(b.Wide * 1.35f, 1, b.Wide * 1.35f);
                    Gfx.Color(pools[n], new Color(c.r, c.g, c.b, c.a * a * 0.7f), Color.clear);
                    n++;
                }
            if (n > 0 && (motes += dt * 2.2f * n) > 1)
            {
                motes = 0;
                Transform t = shafts[(int)(R * 0.999f * n)].transform;
                float k = 0.1f + R * 0.5f;
                Vector3 at = t.position + new Vector3((R - 0.5f) * 1.1f - Lean * k * t.localScale.x, High * k, -0.05f);
                Color c = Tone(t.position.z, mood, night);
                bits.Emit(Particles.Glow, Particles.Pose.Camera, at, new Vector3(0.12f + R * 0.1f, -0.06f - R * 0.08f, 0), 3 + R * 1.5f, 0.05f, 0.09f, new Color(c.r, c.g, c.b, 0.85f), new Color(c.r, c.g, c.b, 0), true, 0, 0, 0, 0, 0.3f);
            }
            for (; n < Lamps && shafts[n].gameObject.activeSelf; n++) { shafts[n].gameObject.SetActive(false); pools[n].gameObject.SetActive(false); }
        }

        /// <summary>Цвет луча: солнце этого круга, на перевале холоднее, на погосте зеленоватый.</summary>
        static Color Tone(float z, Mood mood, bool night)
        {
            Color c = mood.Sun;
            float a = night ? 0.24f : 0.36f;
            if (z > Map.Zone6 - 4) return new Color(c.r * 0.7f, c.g * 0.98f, c.b * 0.92f, a * 0.8f);
            if (z > Map.Zone3 - 4) return new Color(c.r * 0.86f, c.g * 0.95f, 1, a * 0.7f);
            return new Color(c.r, c.g, c.b, a);
        }
    }
}
