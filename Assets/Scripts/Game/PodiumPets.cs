using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Питомцы на поляне: выбранный стоит на помосте, остальные свои живут вокруг. Выбрали другого — он прибегает сам,
    /// а прежний уходит на место. Тех, кого ещё нет, видно только на помосте, в холодном свете.
    /// </summary>
    public partial class Podium
    {
        class Beast
        {
            public string Id;
            public Actor Look;
            public V2 Home, Place;
            public bool Have, Flies, There;
            /// <summary>Через сколько секунд зверь снова чем-нибудь займётся.</summary>
            public float Whim;
        }

        const float PetSize = 1.62f, PetRoom = 3.25f, PetWide = 3.5f, PetPace = 4.6f, StandTop = 1.02f, StandFoot = 1.5f;
        /// <summary>Места вокруг помоста: ближние по бокам, дальние глубже, за спиной выбранного никого.</summary>
        static readonly V2[] yard = { new V2(-1.42f, 1.5f), new V2(1.42f, 1.5f), new V2(-1.95f, 3.1f), new V2(1.95f, 3.1f), new V2(-0.95f, 3.4f), new V2(0.95f, 3.4f), new V2(-2.5f, 4.9f), new V2(2.5f, 4.9f) };

        readonly Beast[] beasts = new Beast[Content.Pets.Length];
        Beast star;
        bool petsOn;
        /// <summary>Новый питомец знакомится: камера ближе, остальные звери ей не нужны.</summary>
        bool petAlone;
        const float AloneRoom = 2.5f, AloneWide = 2.3f;
        float treatIn;
        bool treatRaises;

        public bool PetsShown { get { return petsOn; } }

        /// <summary>Во сколько раз питомец крупнее самого себя в начале: с уровнями он подрастает, и на поле тоже.</summary>
        public static float Growth(int level) { return 0.92f + 0.32f * (level - 1) / (Content.PetMaxLevel - 1); }

        /// <summary>Выводит питомцев. have — кто уже свой, sizes — рост каждого, chosen — кто встанет на помост.</summary>
        public void ShowPets(bool[] have, float[] sizes, int chosen, Color light)
        {
            Vacate();
            if (casket != null) { casket.Hide(); casket = null; }
            now = null;
            Demo.Clear();
            fx.Clear(at);
            Dwell(Here);
            root.gameObject.SetActive(true);
            foreach (var kv in actors) kv.Value.Go.SetActive(false);
            petsOn = true;
            petAlone = false;
            treatIn = 0;
            turn = turnWant = 12;
            Backlight(1.35f);
            for (int i = 0; i < Content.Pets.Length; i++)
            {
                Beast b = BeastOf(i);
                b.Have = have[i];
                b.Look.Grown = sizes[i];
                b.Place = b.Home;
                b.There = false;
                b.Whim = 1.5f + Random.value * 5;
                b.Look.Go.SetActive(have[i]);
                b.Look.Face(new V2(-b.Home.x * 0.25f, -1));
                b.Look.Reborn(false);
            }
            star = null;
            Call(chosen, light);
            star.Place = new V2(0, 0); // первый уже на месте
            dawn = null;
            dawnFor = near = 0;
        }

        /// <summary>Питомцев создают, когда они впервые понадобились.</summary>
        Beast BeastOf(int i)
        {
            if (beasts[i] != null) return beasts[i];
            PetDef d = Content.Pets[i];
            return beasts[i] = new Beast { Id = d.Id, Look = new Actor(Models.Pet(d.Id), Models.Pet(d.Id).Scale * PetSize, root, d.Id, true), Home = yard[i], Flies = d.Flies };
        }

        /// <summary>На помост зовут другого.</summary>
        public void Call(int pet, Color light)
        {
            glow = light;
            Beast b = beasts[pet];
            if (b == star) return;
            if (star != null && !star.Have) star.Look.Go.SetActive(false);
            if (star != null) star.There = false;
            star = b;
            star.There = false;
            turnWant = 12;
            treatIn = 0;
            strikeIn = 4;
            if (b.Have) return;
            // Чужой не прибежит, он просто показывается
            b.Look.Go.SetActive(true);
            b.Place = new V2(0, 0);
            b.Look.Face(new V2(0, -1));
            b.Look.Reborn(true);
            blow = Mathf.Max(blow, 0.3f);
        }

        /// <summary>Питомец стал своим или вырос.</summary>
        public void Raise(int pet, bool have, float size) { beasts[pet].Have = have; beasts[pet].Look.Grown = size; }

        /// <summary>К питомцу летит угощение. raises — от него он подрастёт.</summary>
        public void Treat(float after, bool raises) { treatIn = after; treatRaises = raises; }

        /// <summary>Рад: прыжок, а летун делает круг.</summary>
        public void PetJoy()
        {
            if (star == null || !star.There) return;
            star.Look.Smile(1.1f);
            if (star.Id == "stone") star.Look.Cheer();
            else if (star.Flies) star.Look.Twirl(0.9f, 1);
            else star.Look.Hop(0.42f, 0.34f);
            strikeIn = 4;
        }

        /// <summary>Погладили: питомец жмурится от удовольствия, над ним взлетают сердечки.</summary>
        void Stroke()
        {
            if (star == null || !star.There) return;
            if (star.Have) fx.Hearts(star.Look.Go.transform.position + new Vector3(0, star.Look.Tall * 0.8f, -0.5f), 7, 0.34f);
            PetJoy();
        }

        void PetPlay()
        {
            if (star == null || !star.There) return;
            float r = Random.value;
            if (r < 0.35f) star.Look.Attack(0.35f, false);
            else if (r < 0.65f) star.Look.Yawn();
            else PetJoy();
            strikeIn = 3.5f + Random.value * 3;
        }

        void PetsAway()
        {
            petsOn = false;
            foreach (var b in beasts) if (b != null) b.Look.Go.SetActive(false);
        }

        void TickPets(float dt, float time)
        {
            turnWant = Mathf.Abs(turnWant) > 360 ? turnWant % 360 : turnWant;
            turn = Mathf.LerpAngle(turn, turnWant, 1 - Mathf.Exp(-dt * 14));
            foreach (var b in beasts)
            {
                if (!b.Look.Go.activeSelf) continue;
                V2 goal = b == star ? new V2(0, 0) : b.Home;
                float far = V2.Dist(goal, b.Place), step = PetPace * dt;
                bool moving = far > 0.02f;
                V2 dir;
                if (moving)
                {
                    dir = (goal - b.Place).Norm;
                    b.Place = far <= step ? goal : b.Place + dir * step;
                }
                else if (b == star)
                {
                    float a = (180 + turn) * Mathf.Deg2Rad;
                    dir = new V2(Mathf.Sin(a), Mathf.Cos(a));
                    if (!b.There) { b.There = true; b.Look.Face(dir); if (b.Have && b.Look != dawn) PetJoy(); }
                }
                else dir = new V2(-b.Home.x * 0.25f, -1).Norm;
                if (b.Look != dawn) b.Look.Gild(b.Have ? Color.white : Pale, b.Have ? Color.clear : Chill);
                b.Look.Tick(dt, at + b.Place, dir, moving, PetPace, time, false, moving ? null : b.Look.Stand);
                // На помост поднимаются прыжком
                float r = b.Place.Len, up = Mathf.Clamp01((StandFoot - r) / (StandFoot - StandTop)), hop = moving && !b.Flies ? Mathf.Sin(Mathf.Clamp01((StandFoot + 0.25f - r) / (StandFoot + 0.25f - StandTop + 0.25f)) * Mathf.PI) * 0.35f : 0;
                b.Look.Go.transform.localPosition += new Vector3(0, -0.6f * (1 - up) + hop, 0);
                if (b == star || moving) continue;
                b.Whim -= dt;
                if (b.Whim > 0) continue;
                b.Whim = 4 + Random.value * 6;
                float what = Random.value;
                if (what < 0.35f) b.Look.Yawn();
                else if (b.Flies) b.Look.Twirl(1.1f, 1);
                else if (b.Look.Clip("Own") != null && what < 0.6f) b.Look.Act("Own", 0.5f);
                else if (b.Look.Clip("Eat") != null && what < 0.8f) b.Look.Act("Eat", 0.5f);
                else b.Look.Hop(0.4f, 0.22f);
            }
            if (treatIn > 0 && (treatIn -= dt) <= 0 && star != null) Eaten();
            strikeIn -= dt;
            if (strikeIn <= 0 && dawn == null) PetPlay();
            // Каждый оставляет свой след, как на поле
            petDust -= dt;
            if (petDust > 0 || star == null || !star.Have) return;
            petDust = star.Id == "fire" ? 0.05f : 0.12f;
            Vector3 body = star.Look.Go.transform.position;
            if (star.Id == "fire") fx.PetTrail(body + new Vector3(0, star.Look.Tall * 0.75f, 0.5f), new Color(1f, 0.5f, 0.12f, 1f), 0.26f, 0.5f);
            else if (star.Id == "drake" && star.There) fx.PetTrail(star.Look.Mouth, new Color(1f, 0.45f, 0.12f, 1f), 0.14f, 0.6f);
        }
        float petDust;

        /// <summary>Угощение долетело: питомец ест, вокруг разлетаются искры, а выросший вспыхивает.</summary>
        void Eaten()
        {
            Vector3 mid = root.position + new Vector3(0, star.Look.Tall * 0.55f, -0.6f);
            for (int i = 0; i < 12; i++)
            {
                float a = Random.value * Mathf.PI * 2, v = 0.7f + Random.value * 1.3f;
                Color c = i % 2 == 0 ? new Color(1f, 0.62f, 0.72f, 1) : new Color(1f, 0.85f, 0.45f, 1);
                fx.Bits.Emit(i % 3 == 0 ? Particles.Star : Particles.Glow, Particles.Pose.Camera, mid, new Vector3(Mathf.Cos(a) * v, Mathf.Sin(a) * v + 0.7f, 0), 0.5f + Random.value * 0.4f, i % 3 == 0 ? 0.24f : 0.13f, 0.02f, c, new Color(c.r, c.g, c.b, 0), true, 0, 1.2f);
            }
            strikeIn = 3;
            if (!treatRaises)
            {
                if (star.Look.Clip("Eat") != null) star.Look.Act("Eat", 0.3f); else PetJoy();
                return;
            }
            star.Look.Glint(Color.white);
            PetJoy();
            Burst();
        }
    }
}
