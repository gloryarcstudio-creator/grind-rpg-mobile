using System;
using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Готовит по одному то, что скоро понадобится: модели и сетки зверей этой земли и соседних, частые звуки, полоски.
    /// Иначе всё это читалось бы в тот миг, когда зверь впервые выходит на экран, и картинка бы дёрнулась.
    /// После каждого дела отдыхает в несколько раз дольше, чем оно заняло.
    /// </summary>
    public class Warm
    {
        const float Rest = 5, FightRest = 25; // во сколько раз отдых дольше дела

        /// <summary>Знаки, которые появляются прямо в бою.</summary>
        static readonly string[] Icons = { "pin_shade", "pin_bed", "pin_rim", "pin_me", "plaque", "chart", "heart", "regen", "melee", "ranged", "magic", "armor", "speed", "cover", "ward", "chance", "edge", "blow_melee", "blow_ranged", "blow_magic", "mighty", "strong", "feeble", "soul", "moon", "crystal" };

        /// <summary>Картинки окон, которые открывают чаще всего: «Сегодня», отряд, лавка. Готовятся последними, когда со зверями закончено.</summary>
        static readonly string[] Pictures = { "check", "lock", "flag", "tent", "shop", "daily", "tower", "shrine", "den", "paw", "chop", "board", "star", "rays", "glow", "chest_veteran", "chest_champion", "chest_elite",
            "pack_hp1", "pack_hp2", "pack_hp3", "pack_melee1", "pack_melee2", "pack_melee3", "pack_ranged1", "pack_ranged2", "pack_ranged3", "pack_magic1", "pack_magic2", "pack_magic3", "pack_regen1", "pack_regen2", "pack_regen3",
            "pack_vip_card0", "pack_vip_card1", "pack_vip_card2", "pack_vip_daily", "pack_vip_luck", "pack_vip_slot", "pack_vip_zone1", "pack_vip_zone2", "pack_crystals5", "pet_fire", "vip_zone1" };

        readonly World world;
        readonly Attire attire;
        readonly Queue<Action> jobs = new Queue<Action>();
        readonly HashSet<string> done = new HashSet<string>();
        readonly System.Diagnostics.Stopwatch clock = new System.Diagnostics.Stopwatch();
        int zone = -1, level = -1, known;
        float wait;
        /// <summary>По крошечному предмету из каждого материала под ногами отряда: видеокарта готовит шейдер, когда рисует им впервые.</summary>
        GameObject samples;
        int shownFor = 20;

        public Warm(World world, Transform stage, Bars bars, Sfx sfx, Attire attire, Func<int, IEnumerable<Action>> settle)
        {
            this.settle = settle;
            this.world = world;
            this.attire = attire;
            samples = new GameObject("samples");
            samples.transform.SetParent(stage, false);
            samples.transform.position = Gfx.W(world.Pos, -1);
            samples.transform.localScale = Vector3.one * 0.05f;
            var disc = new MeshKit();
            disc.Ring(0, 1, 6, Color.white, Color.white);
            Mesh flat = disc.Build("sample"), solid = Models.Env("shot_lisa").Mesh;
            foreach (var m in new[] { Gfx.Lit, Gfx.Solid, Gfx.Firm, Gfx.Leaves, Gfx.Embers, Gfx.Ours, Gfx.Theirs, Gfx.Bloom, Gfx.Ghost, Gfx.Blaze, Gfx.Whirl, Gfx.Shroud, Gfx.Trail, Gfx.Peril, Gfx.Fire, Gfx.Slash }) Gfx.Make("solid", solid, m, samples.transform);
            foreach (var m in new[] { Gfx.Flat, Gfx.Shine }) Gfx.Make("flat", flat, m, samples.transform, false);

            Land(Map.ZoneOf(world.Pos));
            for (int i = 0; i < 12; i++) jobs.Enqueue(bars.Spare);
            foreach (string name in Icons) { string n = name; jobs.Enqueue(() => Ui.Icon(n)); }
            foreach (string name in new[] { "big_roots", "big_frost", "big_ring", "big_stones", "big_crag", "big_star", "big_comet" }) { string n = name; jobs.Enqueue(() => Models.Env(n)); }
            foreach (string name in Sfx.Common) { string n = name; jobs.Enqueue(() => sfx.Load(n)); }
            later = jobs.Count;
            Near();
            Windows();
            later = jobs.Count - later;
        }

        readonly int later;

        /// <summary>Дела до начала игры, пока ещё виден экран загрузки: жители этой земли, знаки и звуки боя. Не дольше стольких секунд, остальное потом.</summary>
        public IEnumerator<float> Early(float seconds)
        {
            int all = Mathf.Max(1, jobs.Count - later);
            for (float spent = 0; jobs.Count > later && spent < seconds;)
            {
                spent += Do();
                yield return 1 - (jobs.Count - later) / (float)all;
            }
        }

        /// <summary>Что собрать заранее для окон с героями. Спрашивает снова, когда в отряде кто-то новый или в новом облике.</summary>
        public Func<World, IEnumerable<Action>> Stage;
        /// <summary>Что собрать заранее для посёлка этой земли.</summary>
        readonly Func<int, IEnumerable<Action>> settle;

        public void Tick(float dt)
        {
            if (samples != null && --shownFor <= 0) { UnityEngine.Object.Destroy(samples); samples = null; }
            int now = Map.ZoneOf(world.Pos);
            // Меченые звери меняют цвет попоны, когда в отряде появляется новый герой
            if (now != zone || level != Quality.Level || known != Known())
            {
                if (level != Quality.Level) done.Clear(); // у другого качества свои сетки
                Land(now);
                Near();
            }
            if (attire.Changed()) Suits();
            wait -= dt;
            if (wait > 0 || jobs.Count == 0 || Models.Coming) return;
            wait = Do() * (world.InCombat ? FightRest : Rest);
        }

        float Do()
        {
            clock.Reset();
            clock.Start();
            jobs.Dequeue()();
            return (float)clock.Elapsed.TotalSeconds;
        }

        int Known() { int n = 0; foreach (var h in Content.Heroes) if (world.CopiesOf(h.Id) > 0) n++; return n; }

        void Windows()
        {
            for (int i = 0; i < Content.TowerBosses.Length; i++) { Picture("mini_" + i); Picture("boss_" + Content.TowerBosses[i]); }
            foreach (var h in Content.Heroes) { Picture("hero_" + h.Id); Picture("face_" + h.Id); }
            foreach (string name in Pictures) Picture(name);
        }

        void Picture(string name) { if (done.Add(name)) jobs.Enqueue(() => Ui.Icon(name)); }

        void Near() { Dwellers(zone + 1); Dwellers(zone - 1); }

        void Land(int of)
        {
            zone = of;
            level = Quality.Level;
            known = Known();
            Dwellers(of);
            if (of >= 0 && of < Story.Lands.Length) { Picture("land_" + of); Picture("view_" + of); } // их покажут окно «Сегодня» и карта
            if (done.Add("sheet" + of)) jobs.Enqueue(() => Atlas.Around(world.Pos.y)); // а этот снимок карта
        }

        /// <summary>Все, кто живёт в этой земле: звери, пленники, хозяева костров.</summary>
        void Dwellers(int of)
        {
            foreach (var e in world.Enemies)
            {
                if (Map.ZoneOf(e.Home) != of) continue;
                Look look = Models.Enemy(e.Def);
                if (e.Raid) { if (done.Add(e.Def.Id)) { jobs.Enqueue(() => { Model m = look.Model; }); Sew(look, () => look.Dressed); } continue; }
                Add(look);
                if (Thicket.Takes(e.Def) && done.Add("hewn" + look.File)) foreach (var chore in Thicket.Prepare(e.Def)) jobs.Enqueue(chore);
                if (e.Def.Kin != null) Drape(look, world.HeroOf(e));
                if (e.Def.Body != Body.Cage) continue;
                Look jailed = Models.Hero(e.Def.Hero);
                Add(jailed);
                if (done.Add("jailed" + e.Def.Hero)) Sew(jailed, () => jailed.Captive);
            }
            for (int i = 0; i < Story.Folk.Length; i++) if (Map.ZoneOf(world.Map.FolkAt(i)) == of) Add(Models.Folk(Story.Folk[i].Id));
            if (of < 0 || of >= Content.Hamlets.Length) return;
            foreach (Trade t in new[] { Trade.Wife, Trade.Hewer, Trade.Kid })
            {
                if (!done.Add("dweller" + of + t)) continue;
                Look look = Models.Dweller(t, of);
                jobs.Enqueue(() => { Model m = look.Model; });
                Sew(look, () => look.Dressed);
            }
            foreach (var chore in settle(of)) jobs.Enqueue(chore);
        }

        void Add(Look look)
        {
            if (!done.Add(look.File)) return;
            jobs.Enqueue(() => { Model m = look.Model; });
            Sew(look, () => look.Dressed);
        }

        /// <summary>Каждый в отряде может стать ведущим одним нажатием: вещи примеряем заранее.</summary>
        void Suits()
        {
            foreach (var u in world.Party)
            {
                HeroDef h = u.Hero;
                Sew(Models.Hero(h.Id), () => attire.Of(h, world.StarsOf(h), true));
                Sew(Models.Hero(h.Id), () => attire.Of(h, world.StarsOf(h), false));
            }
            if (Stage != null) foreach (var chore in Stage(world)) jobs.Enqueue(chore);
        }

        void Drape(Look look, string hero)
        {
            if (!done.Add(look.File + hero)) return;
            Color cloth = Models.Cloth(hero);
            Sew(look, () => look.Draped(cloth));
        }

        /// <summary>Сетка и силуэт по отдельности: это два самых долгих дела.</summary>
        void Sew(Look look, Func<Suit> of)
        {
            jobs.Enqueue(() => of().Get(look.Fit));
            jobs.Enqueue(() => of().Get(Part.Shade));
            // Кто бросает кольца или горшки, на миг остаётся без них: такие сетки тоже нужны до боя
            jobs.Enqueue(() =>
            {
                int all = (look.Model.Holds[0] >= 0 ? 1 : 0) | (look.Model.Holds[1] >= 0 ? 2 : 0);
                for (int i = 1; i <= all; i++)
                {
                    if ((i & all) != i) continue;
                    int gone = i;
                    jobs.Enqueue(() => of().Get(look.Fit, gone));
                    jobs.Enqueue(() => of().Get(Part.Shade, gone));
                }
            });
        }
    }
}
