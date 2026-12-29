using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Помост, на котором герой стоит в своём окне и на празднике. Это обычная сцена в стороне от карты:
    /// пока окно открыто, туда смотрит главная камера, а бой стоит на паузе.
    /// </summary>
    public partial class Podium
    {
        /// <summary>Место помоста, далеко за краем карты.</summary>
        static readonly V2 at = new V2(0, -400);
        /// <summary>Высота лучей за героем и за карточкой, и сколько места в кадре нужно сундуку с карточкой.</summary>
        const float HeroHigh = 1.15f, BoxHigh = 2.45f;
        public const float BoxRoom = 3.7f;

        readonly Transform root, rays, halo;
        readonly MeshRenderer raysLook, haloLook;
        readonly Fx fx;
        readonly Dictionary<string, Actor> actors = new Dictionary<string, Actor>();
        Actor now;
        Color glow = Color.white;
        float turn, turnWant, blow, bright, flameIn, emberIn, strikeIn;

        readonly Casket[] caskets = new Casket[2];
        Casket casket;
        float jolt;
        /// <summary>Тяжёлый удар: камера вздрагивает.</summary>
        public void Jolt() { jolt = 1; }

        public bool Shown { get { return now != null || casket != null || treeOn || petsOn || squadOn; } }
        /// <summary>Какая часть высоты экрана снизу и сверху занята окном: герой встаёт между ними.</summary>
        public float Bottom = 0.5f, Top = 0.15f;
        /// <summary>Герой вышел на помост: игра одевает его. Число — с какими звёздами показать, -1 — со своими.</summary>
        public System.Action<string, Actor, int> OnShow;
        string shown;
        /// <summary>Герой красуется и на празднике: показывает удары, пока на него смотрят.</summary>
        bool shows;

        public Podium(Transform parent, Fx fx)
        {
            this.fx = fx;
            root = new GameObject("Podium").transform;
            root.SetParent(parent, false);
            root.position = Gfx.W(at);

            stand = Put("stand", Vector3.zero, 0, 1);
            braziers[0] = Put("brazier", new Vector3(-2.15f, -0.6f, 0.9f), 0, 1);
            braziers[1] = Put("brazier", new Vector3(2.15f, -0.6f, 0.9f), 60, 1);
            var r = new MeshKit();
            const int beams = 14;
            for (int i = 0; i < beams; i++)
            {
                float a = i * Mathf.PI * 2 / beams, w = (i % 2 == 0 ? 0.13f : 0.08f), far = i % 2 == 0 ? 4.6f : 3.6f;
                Color c = new Color(1, 1, 1, 0.5f), none = new Color(1, 1, 1, 0);
                Vector3 mid = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0), left = new Vector3(Mathf.Cos(a + w), Mathf.Sin(a + w), 0), right = new Vector3(Mathf.Cos(a - w), Mathf.Sin(a - w), 0);
                r.Tri(Vector3.zero, left * far, mid * far, c, none, none);
                r.Tri(Vector3.zero, mid * far, right * far, c, none, none);
            }
            raysLook = Gfx.Make("rays", r.Build("podium rays"), Gfx.Shine, root, false);
            rays = raysLook.transform;
                        var h = new MeshKit();
            const int sides = 32;
            for (int i = 0; i < sides; i++)
            {
                float a = i * Mathf.PI * 2 / sides, b = (i + 1) * Mathf.PI * 2 / sides;
                h.Tri(Vector3.zero, new Vector3(Mathf.Cos(b), Mathf.Sin(b), 0) * 3.4f, new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0) * 3.4f, new Color(1, 1, 1, 0.75f), new Color(1, 1, 1, 0), new Color(1, 1, 1, 0));
            }
            haloLook = Gfx.Make("halo", h.Build("podium halo"), Gfx.Shine, root, false);
            halo = haloLook.transform;
            Backlight(HeroHigh);
            root.gameObject.SetActive(false);
        }

        /// <summary>
        /// Что можно собрать заранее, по одному делу за раз: места отряда, герои, питомцы, Древо и Титан. Иначе всё это собиралось бы в тот миг,
        /// когда игрок открыл окно. Пока поляна показывается, ничего не трогаем: нужное она уже собрала сама.
        /// </summary>
        public IEnumerable<System.Action> Chores(World world)
        {
            yield return () => { if (!Shown && plinths == null) { BuildSquad(); Clear(false); } };
            foreach (var u in world.Party)
            {
                string id = u.Hero.Id;
                yield return () =>
                {
                    if (Shown) return;
                    Actor a;
                    if (!actors.TryGetValue(id, out a)) actors[id] = a = new Actor(Models.Hero(id), Models.HeroScale, root, id, true);
                    if (OnShow != null) OnShow(id, a, -1); // сетка вблизи подробнее, чем в бою, её тоже шьём заранее
                    a.Go.SetActive(false);
                };
            }
            // Поляны: та, где отряд сейчас, и родные земли тех, кто в отряде
            int near = Mathf.Clamp(Map.ZoneOf(world.Pos), 0, 5);
            yield return () => { if (Shown) return; Raise(near); Paint(near - 1); };
            foreach (var u in world.Party) { int home = HomeOf(u.Hero.Id); yield return () => Raise(home); }
            for (int i = 0; i < Content.Pets.Length; i++)
            {
                int pet = i;
                yield return () => { if (!Shown && beasts[pet] == null) BeastOf(pet).Look.Go.SetActive(false); };
            }
            if (world.TreeAwake) yield return () => { if (!Shown && blooms == null) { BuildTree(); Plant(false); } };
            if (world.TitanLevel > 0) yield return () => { if (!Shown && titan == null) { BuildTitan(); Fit(false); } };
        }

        Transform Put(string name, Vector3 place, float yaw, float size, Transform to = null)
        {
            var t = Gfx.Make(name, Models.Env(name).Mesh, Gfx.Lit, to ?? root).transform;
            t.localPosition = place;
            t.localRotation = Quaternion.Euler(0, yaw, 0);
            t.localScale = Vector3.one * size;
            return t;
        }

        /// <summary>Гряда гор: ломаная линия вершин, книзу тонет в тумане.</summary>
        void Ridge(float z, float low, float high, Color color, int seed, Transform to)
        {
            var k = new MeshKit();
            const int n = 26;
            Color foot = Color.Lerp(color, MeshKit.Hex(0x6E4C68), 0.55f);
            Vector3 last = Vector3.zero;
            for (int i = 0; i <= n; i++)
            {
                float side = Mathf.Abs(i / (float)n - 0.5f) * 2; // к середине ниже, чтобы за героем было небо
                var top = new Vector3(-20 + 40f * i / n, Mathf.Lerp(low, high, MeshKit.Hash(seed * 31 + i) * (0.35f + 0.65f * side)), 0);
                if (i > 0)
                {
                    Vector3 a = new Vector3(last.x, -3, 0), b = new Vector3(top.x, -3, 0);
                    k.Tri(a, last, top, foot, color, color);
                    k.Tri(a, top, b, foot, color, foot);
                }
                last = top;
            }
            Gfx.Make("ridge", k.Build("podium ridge"), Gfx.Flat, to, false).transform.localPosition = new Vector3(0, 0, z);
        }

        /// <summary>Сверху на помост падает сундук. rich: сундук элиты, glow: цвет лучшего, что внутри.</summary>
        public Casket Drop(bool rich, Color glow)
        {
            this.glow = glow;
            Vacate();
            now = null;
            Dwell(0);
            root.gameObject.SetActive(true);
            foreach (var kv in actors) kv.Value.Go.SetActive(false);
            int k = rich ? 1 : 0;
            if (caskets[k] == null) caskets[k] = new Casket(root, fx, rich);
            if (caskets[1 - k] != null) caskets[1 - k].Hide();
            casket = caskets[k];
            casket.Drop(glow);
            Backlight(BoxHigh);
            jolt = -1;
            dawn = null;
            dawnFor = near = 0;
            return casket;
        }

        /// <summary>Из сундука вылетела находка: лучи за карточкой берут её цвет.</summary>
        public void Pop(Color glow)
        {
            this.glow = glow;
            casket.Pop(glow);
            Burst();
        }

        /// <summary>На какой высоте лучи: за спиной героя или за карточкой над сундуком.</summary>
        void Backlight(float y)
        {
            rays.localPosition = new Vector3(0, y, 2.6f);
            halo.localPosition = new Vector3(0, y - 0.05f, 2.7f);
        }

        /// <summary>В холодном свете стоит тот, кого у отряда ещё нет.</summary>
        static readonly Color Pale = new Color(0.8f, 0.84f, 0.96f, 1), Chill = new Color(0.2f, 0.25f, 0.45f, 0.3f);

        /// <summary>Ставит героя на помост. dark — бледным, его ещё нет, pop — появление со вспышкой, stars — чей облик показать.</summary>
        public Actor Show(string id, bool dark, Color glow, bool pop, int stars = -1)
        {
            this.glow = glow;
            Vacate();
            if (casket != null) { casket.Hide(); casket = null; }
            Backlight(HeroHigh);
            Dwell(HomeOf(id));
            root.gameObject.SetActive(true);
            foreach (var kv in actors) if (kv.Key != id) kv.Value.Go.SetActive(false);
            Actor a;
            if (!actors.TryGetValue(id, out a)) actors[id] = a = new Actor(Models.Hero(id), Models.HeroScale, root, id, true);
            a.Go.SetActive(true);
            shown = id;
            shows = false;
            dawn = null;
            dawnFor = near = 0;
            if (OnShow != null) OnShow(id, a, stars);
            a.Gild(dark ? Pale : Color.white, dark ? Chill : Color.clear);
            if (a != now || pop) { a.Face(new V2(0, -1)); a.Reborn(true); turn = 40; turnWant = 14; } // выходит вполоборота
            if (a != now) { tall = Room(a); Demo.Clear(); fx.Clear(at); }
            now = a;
            strikeIn = 3.5f;
            if (pop) Burst();
            return a;
        }

        /// <summary>Герой на глазах меняет облик на тот, что даёт это число звёзд.</summary>
        public void Wear(int stars)
        {
            if (now == null) return;
            if (OnShow != null) OnShow(shown, now, stars);
            now.Hit(Color.white, new V2(0, 0));
            Burst();
        }

        /// <summary>Герой примеряет вещь: переодевается, поворачивается нужным боком, вокруг вспыхивают искры цвета её редкости.</summary>
        public void Refit(Color light, float face)
        {
            if (now == null || TitanShown) return;
            glow = light;
            if (OnShow != null) OnShow(shown, now, -1);
            now.Glint(Color.Lerp(light, Color.white, 0.5f));
            turnWant = face;
            strikeIn = 5;
            blow = Mathf.Max(blow, 0.45f);
            for (int i = 0; i < 16; i++)
            {
                float a = Random.value * Mathf.PI * 2, r = 0.5f + Random.value * 0.4f;
                fx.Bits.Emit(i % 3 == 0 ? Particles.Star : Particles.Glow, Particles.Pose.Camera, root.position + new Vector3(Mathf.Cos(a) * r, 0.3f + Random.value * 1.5f, -0.5f), new Vector3(Mathf.Cos(a) * 0.5f, 0.9f + Random.value, 0), 0.5f + Random.value * 0.4f, i % 3 == 0 ? 0.26f : 0.14f, 0.03f, Color.Lerp(light, Color.white, 0.4f), new Color(light.r, light.g, light.b, 0f), true);
            }
        }

        /// <summary>Сколько места в кадре нужно герою: над головой запас под рога, шляпы, крылья и поднятые руки.</summary>
        static float Room(Actor a) { return Mathf.Max(a.Tall + 0.62f, a.Crest + 0.24f); }
        float tall;

        public void Hide()
        {
            Vacate();
            now = null;
            Demo.Clear();
            if (casket != null) { casket.Hide(); casket = null; }
            dawn = null;
            dawnFor = near = 0;
            root.gameObject.SetActive(false);
        }

        /// <summary>Поворот героя пальцем, в градусах.</summary>
        public void Turn(float by) { turnWant += by; strikeIn = 5; }

        /// <summary>Герой показывает удар.</summary>
        public void Strike(bool special)
        {
            if (treeOn) { Rustle(); return; }
            if (petsOn) { Stroke(); return; }
            if (squadOn) return;
            if (now == null || now.Frozen) return;
            now.Attack(0.35f, special);
            strikeIn = 4 + Random.value * 3;
        }

        public void Cheer() { if (now != null) now.Cheer(); }

        /// <summary>Приём, который герой показывает на помосте: он идёт по тем же часам, что и в бою.</summary>
        public readonly List<Feat> Demo = new List<Feat>();
        /// <summary>Поставить актёру движение приёма, и второе: приём ударил.</summary>
        public System.Action<HeroDef, Actor, V2> OnPerform;
        public System.Action<HeroDef, V2, V2, int> OnLand;

        /// <summary>Герой показывает свой коронный приём.</summary>
        public void Perform(HeroDef h)
        {
            if (now == null || Demo.Count > 0) return;
            CrownDef d = Content.CrownOf(h.Crown);
            // Приёмы по кругу идут вокруг героя, полоса уходит вбок, а то, что падает на врагов, бьёт за его спиной
            V2 side = new V2(0.94f, -0.34f), back = at + new V2(0.2f, 3f);
            bool line = d.Length > 0;
            if (line) { turnWant = turn = -70; now.Face(side); }
            var f = new Feat { Kind = h.Crown, At = d.Around || line ? at : back, Dir = line ? side : new V2(0, -1), Next = d.Delay, Left = d.Hits };
            Demo.Add(f);
            demoOf = h;
            strikeIn = d.Time + 3;
            if (OnPerform != null) OnPerform(h, now, f.At);
        }
        HeroDef demoOf;

        void TickDemo(float dt)
        {
            if (Demo.Count == 0) return;
            Feat f = Demo[0];
            CrownDef d = f.Def;
            f.Age += dt;
            f.Next -= dt;
            while (f.Next <= 0 && f.Left > 0)
            {
                f.Next += Mathf.Max(0.01f, d.Step);
                f.Left--;
                if (OnLand != null) OnLand(demoOf, f.At, f.At + f.Dir * d.Length, f.Left);
            }
            if (f.Age > d.Time + (d.Id == Crown.Cleave ? d.Length / Content.CleaveSpeed : 0)) Demo.Clear();
        }

        /// <summary>Вспышка и фонтан искр за спиной героя.</summary>
        public void Burst()
        {
            blow = 1;
            Vector3 mid = root.position + new Vector3(0, casket != null ? BoxHigh - 0.3f : treeOn ? 2.3f : petsOn ? 1.2f : TitanShown ? 1.9f : 1.1f, 0.6f);
            for (int i = 0; i < 46; i++)
            {
                float a = Random.value * Mathf.PI * 2, v = 1.5f + Random.value * 4.5f;
                var c = Color.Lerp(glow, new Color(1f, 0.85f, 0.4f, 1), Random.value);
                fx.Bits.Emit(i % 3 == 0 ? Particles.Star : Particles.Glow, Particles.Pose.Camera, mid, new Vector3(Mathf.Cos(a) * v, Mathf.Sin(a) * v + 1.2f, -0.4f * Random.value), 0.7f + Random.value * 0.9f, i % 3 == 0 ? 0.34f : 0.16f, 0.03f, new Color(1, 0.96f, 0.85f, 1), new Color(c.r, c.g, c.b, 0), true, 1.4f, 1.3f, Random.value * 3, Random.value * 4 - 2);
            }
        }

        /// <summary>Свет помоста вместо света круга.</summary>
        public void Light(Light sun, Camera cam)
        {
            lamp = sun;
            lens = cam;
            (treeOn ? night : lights[land]).Apply(sun, cam);
            sun.transform.rotation = Quaternion.Euler(38, 28, 0);
        }

        Light lamp;
        Camera lens;

        /// <summary>party — свет за спиной ярче, как на празднике.</summary>
        public void Tick(float dt, float time, bool party)
        {
            if (!Shown) return;
            if (now != null)
            {
                tall = TitanShown ? TitanRoom : Mathf.Lerp(tall, Room(now), 1 - Mathf.Exp(-dt * 9)); // камера плавно отходит, когда выросли крылья
                turnWant = Mathf.Abs(turnWant) > 360 ? turnWant % 360 : turnWant;
                turn = Mathf.LerpAngle(turn, turnWant, 1 - Mathf.Exp(-dt * 14));
                float a = (180 + turn) * Mathf.Deg2Rad;
                now.Tick(dt, at, new V2(Mathf.Sin(a), Mathf.Cos(a)), false, 0, time, false, now.Stand);
                strikeIn -= dt;
                if (strikeIn <= 0 && (!party || shows)) Strike(Random.value < 0.3f);
                if (TitanShown) TickTitan(dt, time);
            }
            else if (treeOn) TickTree(dt, time);
            else if (petsOn) TickPets(dt, time);
            else if (squadOn) TickSquad(dt, time);
            else
            {
                casket.Tick(dt, time, root.position);
                if (jolt < 0 && casket.Landed) jolt = 1; // камера вздрагивает от удара о помост
            }
            if (jolt > 0) jolt = Mathf.MoveTowards(jolt, 0, dt * 3);

            TickDemo(dt);
            blow = Mathf.MoveTowards(blow, 0, dt * 1.1f);
            if (dawn == null) bright = Mathf.MoveTowards(bright, party ? 1 : 0.4f, dt * 2.5f);
            TickDawn(dt);
            float wave = (0.9f + Mathf.Sin(time * 2.1f) * 0.1f) * (land > 0 ? 0.6f : 1), veil = land > 0 ? 0.42f : 1; // за героем светлая даль, лучи её не прячут
            rays.localRotation = Quaternion.Euler(0, 0, time * 9);
            rays.localScale = Vector3.one * (1 + blow * 0.5f);
            Gfx.Color(raysLook, new Color(glow.r, glow.g, glow.b, Mathf.Min(1, (bright * 0.5f + blow * 0.4f) * wave)), Color.clear);
            halo.localScale = Vector3.one * (1 + blow * 0.6f);
            Gfx.Color(haloLook, new Color(glow.r, glow.g, glow.b, Mathf.Min(1, bright * 0.5f + blow * 0.5f) * veil), Color.clear);
            Gfx.Edge(Color.Lerp(glow, Color.white, 0.5f), 0.35f, 0); // за спиной героя лучи, они и обводят его
            if (treeOn) { Gfx.FireAt(root.position + new Vector3(0, 1f, -1.6f), 5.5f, treeAwake ? new Color(0.16f, 0.42f, 0.5f, 1) : new Color(0, 0, 0, 1)); return; }
            float heat = 0.92f + Mathf.Sin(time * 9) * 0.06f;
            Gfx.FireAt(root.position + new Vector3(-1.9f, 1.5f, 0.9f), 5.5f, new Color(0.85f * heat, 0.45f * heat, 0.17f * heat, 1));

            flameIn -= dt;
            for (int guard = 0; flameIn <= 0 && guard < 6; guard++)
            {
                flameIn += 0.03f;
                float side = Random.value < 0.5f ? -1 : 1, q = Random.value * Mathf.PI * 2, r = Random.value * 0.2f;
                fx.Bits.Emit(Particles.Flame, Particles.Pose.Camera, root.position + new Vector3(side * braziers[1].localPosition.x + Mathf.Cos(q) * r, 0.62f + Random.value * 0.1f, braziers[1].localPosition.z + Mathf.Sin(q) * r), new Vector3(-Mathf.Cos(q) * r * 0.6f, 0.9f + Random.value * 0.9f, 0), 0.4f + Random.value * 0.3f, 0.5f + Random.value * 0.25f, 0.12f, new Color(1f, 0.56f, 0.14f, 0.6f), new Color(0.95f, 0.16f, 0.03f, 0.1f), true, 0, 0.3f, (Random.value - 0.5f) * 0.5f, (Random.value - 0.5f) * 1.2f, 0.3f);
            }
            emberIn -= dt;
            if (emberIn > 0) return;
            emberIn = party ? 0.05f : 0.12f;
            Color e = party ? Color.Lerp(glow, new Color(1f, 0.85f, 0.4f, 1), Random.value) : new Color(1f, 0.6f, 0.25f, 1);
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, root.position + new Vector3((Random.value - 0.5f) * 5, -0.4f + Random.value, 0.2f + Random.value * 2), new Vector3((Random.value - 0.5f) * 0.3f, 0.5f + Random.value * 0.8f, 0), 1.6f + Random.value, 0.09f, 0.02f, new Color(e.r, e.g, e.b, 0.9f), new Color(e.r, e.g * 0.5f, e.b * 0.4f, 0), true, 0, 0.1f, 0, 0, 0.5f);
        }

        /// <summary>Ставит камеру так, чтобы герой целиком встал между верхней и нижней частью окна.</summary>
        public void Shoot(Camera cam)
        {
            const float pitch = 7f;
            float low = treeOn ? TreeGround - 0.1f : petsOn ? -0.55f : squadOn ? SquadLow : -0.32f; // пол помоста чуть ниже ступней
            float tall = treeOn ? TreeRoom : petsOn ? PetRoom : squadOn ? Tight ? TightRoom : SquadRoom : now != null ? this.tall : BoxRoom;
            float room = Mathf.Max(0.2f, 1 - Top - Bottom), half = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            float distance = Mathf.Clamp(tall / (2 * half * room), 6.5f, 22);
            if (TitanShown) distance = Mathf.Max(distance, TitanWide * Screen.height / (2 * half * Screen.width)); // арка должна поместиться и в ширину
            if (treeOn || petsOn || squadOn) distance = Mathf.Max(distance, (treeOn ? TreeWide : petsOn ? PetWide : Tight ? TightWide : SquadWide) * Screen.height / (2 * half * Screen.width));
            distance *= Mathf.Lerp(1, CloseUp, near);
            float view = 2 * half * distance; // высота кадра на расстоянии героя
            float mid = low + tall * Mathf.Lerp(0.5f, 0.62f, near) - (Bottom + room * 0.5f - 0.5f) * view;
            if (squadOn) mid += Mathf.Max(0, room * view - tall) * 0.3f; // на высоком экране отряд стоит ближе к окну, над ним остаётся небо
            cam.transform.rotation = Quaternion.Euler(pitch, 0, 0);
            cam.transform.position = root.position + new Vector3(0, mid + (jolt > 0 ? Mathf.Sin(jolt * 22) * jolt * 0.09f : 0), 0) - cam.transform.forward * distance;
            cam.nearClipPlane = 1; // земля подходит к самой камере
            cam.farClipPlane = distance + 22;
            Gfx.HoleAt(root.position + new Vector3(0, treeOn ? -40 : 0, 0)); // Древо растворяться не должно
            if (treeOn)
            {
                // Цветы придвинуты к камере вдоль взгляда: на экране они на своих местах, но крона всегда за ними
                float near = Before / distance;
                arbor.localPosition = (cam.transform.position - root.position) * near;
                arbor.localScale = Vector3.one * (1 - near);
            }
            QualitySettings.shadowDistance = distance + 10;
            Skyward(cam.transform.position, dawn != null ? DimSky : 1);
        }
    }
}
