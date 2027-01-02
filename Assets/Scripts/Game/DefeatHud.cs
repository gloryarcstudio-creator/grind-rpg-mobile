using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Поражение. Кнопки гаснут, камера спускается к павшему отряду, а снизу выезжает разбор боя:
    /// кто победил, сколько ему оставалось, чем его бить и что усилить прямо сейчас. Советы выбирает Core/Fall.cs.
    /// </summary>
    public partial class Hud
    {
        /// <summary>Когда выезжает разбор, сколько секунд ждём игрока и за сколько экран темнеет перед подъёмом.</summary>
        const float FallShows = 1.1f, FallWaits = 16, FallDims = 0.25f;
        const int FallTips = 3;

        GameObject fallSheet;
        RectTransform fallTitle;
        Text fallCount;
        float fallAge, fallOut, fallNextIn;
        AdviceKind? fallNext;

        /// <summary>Насколько мир уже погас: 0 — обычный вид, 1 — отряд лежит, вокруг холодный свет.</summary>
        public float Fallen { get; private set; }

        public void ShowDead()
        {
            if (window != null) Close();
            Stick.Release();
            HideToast();
            fallAge = 0.001f;
            fallOut = 0;
            fallNext = null;
            fade.transform.SetAsLastSibling();
        }

        void TickFall(float dt, float time)
        {
            if (fallNext.HasValue && !world.Dead && (fallNextIn -= dt) <= 0) { AdviceKind kind = fallNext.Value; fallNext = null; if (Free) Follow(kind); }
            if (world.Dead && fallAge > 0)
            {
                fallAge += dt;
                float k = Mathf.Clamp01(fallAge / 0.9f);
                Fallen = k * k * (3 - 2 * k);
                Douse(1 - Mathf.Clamp01(fallAge * 2.5f));
                if (fallSheet == null && fallAge > FallShows) BuildFall();
                if (fallOut > 0)
                {
                    fallOut += dt;
                    fade.color = new Color(0.03f, 0.04f, 0.08f, Mathf.Lerp(0.18f, 1, fallOut / FallDims));
                    if (fallOut >= FallDims) world.Rise();
                    return;
                }
                fade.color = new Color(0.03f, 0.05f, 0.13f, Fallen * 0.18f);
                if (fallSheet == null) return;
                float t = Mathf.Clamp01((fallAge - FallShows) / 0.35f), left = FallShows + FallWaits - fallAge;
                fallTitle.localScale = Vector3.one * (Mathf.Lerp(1.5f, 1, t) + Mathf.Sin(t * Mathf.PI) * 0.06f);
                fallTitle.GetComponent<CanvasGroup>().alpha = t;
                fallCount.text = Mathf.Max(0, Mathf.CeilToInt(left)).ToString();
                if (left <= 0) StandUp(null);
                return;
            }
            if (fallAge > 0)
            {
                // Отряд уже у очага: темнота скрыла переход, теперь она расходится
                fallAge = Fallen = 0;
                fade.color = new Color(0.03f, 0.04f, 0.08f, 1);
                if (fallSheet != null) Object.Destroy(fallSheet);
                fallSheet = null;
                slides.Clear();
            }
            if (safeLook != null && !safeLook.blocksRaycasts) { safeLook.alpha = Mathf.Min(1, safeLook.alpha + dt * 2.5f); safeLook.blocksRaycasts = safeLook.alpha >= 1; }
            if (fade.color.a > 0) { Color c = fade.color; c.a = Mathf.MoveTowards(c.a, 0, dt * 1.6f); fade.color = c; }
        }

        void Douse(float alpha)
        {
            if (safeLook == null) safeLook = safe.gameObject.AddComponent<CanvasGroup>();
            safeLook.alpha = alpha;
            safeLook.blocksRaycasts = false; // погасшие кнопки не нажимаются
        }

        /// <summary>Отряд поднимается. next — совет, который игрок выбрал: его окно откроется уже у очага.</summary>
        void StandUp(AdviceKind? next)
        {
            if (!world.Dead || fallOut > 0) return;
            fallOut = 0.001f;
            fallNext = next;
            fallNextIn = 0.75f;
            fade.transform.SetAsLastSibling();
        }

        void Follow(AdviceKind kind)
        {
            switch (kind)
            {
                case AdviceKind.Team: OpenSquad(); break;
                case AdviceKind.Kits: OpenShop(ShopPower); break;
                case AdviceKind.Daily: TakeDaily(); break;
                case AdviceKind.Soul: OpenShop(ShopSouls); break;
                case AdviceKind.Boon: OpenTree(); break;
                case AdviceKind.Titan: OpenTitan(); break;
                case AdviceKind.Gear: OpenGear(); break;
                case AdviceKind.Chest: OpenShop(ShopHeroes); break;
                case AdviceKind.Errand: ShowGoal(); break;
                default: OpenToday(); break;
            }
        }

        /// <summary>Лицо врага. У хранителей, меченых и золотых зверей и у ватаг своих картинок нет, они похожи на обычных.</summary>
        public static string FoeFace(EnemyDef d)
        {
            if (d.Boss) return "boss_" + d.Id;
            if (d.Kin != null) return "who_" + d.Kin;
            switch (d.Id)
            {
                case "thrall": case "rattler": return "who_skeleton";
                case "rattlelord": return "who_graveguard";
                case "cutthroat": case "scamp": case "scamplord": return "who_bandit";
                case "ashling": case "ashlord": return "who_imp";
                case "whelp": case "whelplord": return "who_raider";
                case "gremlin": return "who_goblin";
                case "gremlord": return "who_rider";
                case "novice": case "novicelord": return "who_zealot";
            }
            if (d.Id.StartsWith("gold_", System.StringComparison.Ordinal)) return "who_" + d.Id.Substring(5);
            if (d.Id.StartsWith("guard_", System.StringComparison.Ordinal)) return "who_" + d.Id.Substring(6);
            return "who_" + d.Id;
        }

        static readonly Dictionary<string, string> mugs = new Dictionary<string, string>();

        /// <summary>То же лицо, но круглое: для кружков на карте, отметок возрождения и мыслей. Рисует art/foes.py.</summary>
        public static string FoeMug(EnemyDef d)
        {
            string s;
            if (mugs.TryGetValue(d.Id, out s)) return s;
            string face = FoeFace(d);
            return mugs[d.Id] = d.Boss ? "lord_" + d.Id : "mug_" + face.Substring(4);
        }

        void BuildFall()
        {
            RectTransform area = Sheet("fall", out fallSheet);
            slides.Clear();
            bool tower = world.InTower;
            var top = new Vector2(0.5f, 1);
            fallTitle = Ui.Node("title", area, top, new Vector2(0, -128), new Vector2(700, 150));
            fallTitle.gameObject.AddComponent<CanvasGroup>().alpha = 0;
            Ui.Label(Lang.T("Огонь угас"), fallTitle, C, new Vector2(0, 26), new Vector2(700, 90), 68, Ui.Ember);
            Ui.Label(tower ? Lang.T("Награды за пройденные этажи остаются") : Lang.T("Вся сила остаётся с вами"), fallTitle, C, new Vector2(0, -38), new Vector2(680, 40), 26, Color.white);

            List<Advice> tips = world.Advise(FallTips);
            const float row = 84, gap = 8;
            float tall = 236 + tips.Count * (row + gap) + 112;
            Image rim;
            RectTransform box = Ui.Window(area, new Vector2(0.5f, 0), new Vector2(0, tall * 0.5f + 22), new Vector2(676, tall), out rim, false);
            Vector2 home = rim.rectTransform.anchoredPosition;
            slides.Add(new Slide { Rect = rim.rectTransform, Look = rim.gameObject.AddComponent<CanvasGroup>(), Home = home, Off = new Vector2(0, -160), In = 0.12f });

            SlayerCard(box, new Vector2(0, -98));
            Ui.Label(Lang.T("Стань сильнее"), box, top, new Vector2(0, -206), new Vector2(620, 38), 24, Ui.Gold);
            for (int i = 0; i < tips.Count; i++) TipRow(box, "advice " + i, tips[i], new Vector2(0, -230 - row * 0.5f - i * (row + gap)), new Vector2(652, row), 0.3f + i * 0.09f);

            var up = Ui.Btn("rise", box, new Vector2(0.5f, 0), new Vector2(0, 60), new Vector2(652, 88), Ui.Ember, () => { Click(); StandUp(null); });
            Ui.Icn("fire", up.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(58, 0), 56);
            Ui.Label(tower ? Lang.T("Вернуться к двери башни") : Lang.T("Подняться у очага"), up.targetGraphic.transform, C, Vector2.zero, new Vector2(470, 60), 30, Color.white);
            var ring = Ui.Icn("circle", up.targetGraphic.transform, new Vector2(1, 0.5f), new Vector2(-52, 0), 54);
            ring.color = new Color(0, 0, 0, 0.28f);
            fallCount = Ui.Label("", ring.transform, C, Vector2.zero, new Vector2(54, 40), 25, Color.white);
            slideAge = 0;
        }

        /// <summary>Кто победил: лицо, сколько здоровья ему оставалось и чем его бить.</summary>
        void SlayerCard(Transform box, Vector2 at)
        {
            Enemy foe = world.Slayer;
            var side = new Vector2(0, 0.5f);
            Transform card = Ui.Lux(box, new Vector2(0.5f, 1), at, new Vector2(652, 164), 1.7f, MeshKit.Hex(0xB83440));
            bool close = foe != null && world.SlayerLeft <= 0.2f;
            Color halo = close ? Ui.Gold : Ui.Red;
            if (foe != null && foe.Def.Boss) Ui.Lair(foe.Def.Id, card, 153);
            else
            {
                Transform plate = Ui.Pic("glow", card, side, new Vector2(84, 0), new Vector2(196, 196), new Color(halo.r, halo.g, halo.b, 0.7f)).transform;
                Image face = Ui.Icn(foe != null ? FoeFace(foe.Def) : "fire", plate, C, Vector2.zero, 146);
                if (foe != null && foe.Def.Vip > 0) face.color = MeshKit.Hex(0xFFD257); // золотые звери закрытых зон
            }
            const float left = 180, room = 456, mid = left + room * 0.5f;
            string word = foe != null && foe.Habit != Habit.None ? Content.HabitOf(foe.Habit).Hint : close ? Lang.T("Почти получилось!") : foe != null && world.SlayerLeft >= 0.75f ? Lang.T("Пока слишком силён") : Lang.T("Последний бой");
            bool missed = world.SlayerBlows > 1; // от сильных ударов не уходили: это и подскажем, силу копить не обязательно
            if (missed) word = Lang.T("Уходи из красного круга! Попало: ") + world.SlayerBlows;
            Ui.Label(word, card, side, new Vector2(mid, 60), new Vector2(room, 30), 21, missed ? MeshKit.Hex(0xFFA79A) : close ? Ui.Gold : Ui.Cream, TextAnchor.MiddleLeft, false);
            string name = foe != null ? world.NameOf(foe) : Lang.T("Огонь из-под земли");
            Ui.Label(name, card, side, new Vector2(mid, 31), new Vector2(room, 42), Ui.Wide(name, 32) > room ? 25 : 32, Color.white, TextAnchor.MiddleLeft);
            if (foe == null)
            {
                Ui.Label(Lang.T("Держись подальше от трещин и пламени"), card, side, new Vector2(mid, -26), new Vector2(room, 60), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
                return;
            }
            Ui.Pic("kit_well", card, side, new Vector2(mid, -8), new Vector2(room, 32), Color.white, 3.4f);
            float share = Mathf.Max(0.07f, world.SlayerLeft);
            Ui.Pic("panel", card, side, new Vector2(left + 3 + (room - 6) * share * 0.5f, -8), new Vector2((room - 6) * share, 26), Ui.Red, 4f);
            Ui.Label(Lang.T("Осталось здоровья: ") + Mathf.Max(1, Mathf.CeilToInt(world.SlayerLeft * 100)) + "%", card, side, new Vector2(mid, -8), new Vector2(room, 32), 20, Color.white);

            // Чем бьёт он и чем бить его
            float x = left;
            if (foe.Def.Damage > 0) x = Trait(card, x, Lang.T("Его удар"), MeshKit.Hex(0xFFA79A), Ui.TypeIcon(foe.Def.Hits)) + 26;
            for (int pass = 0; pass < 2; pass++)
            {
                var kinds = new List<string>();
                for (int t = 0; t < 3; t++) { float k = foe.Def.Versus((DamageType)t); if (pass == 0 ? k > 1.05f : k < 0.95f) kinds.Add(Ui.TypeIcon((DamageType)t)); }
                if (kinds.Count == 0) continue;
                Trait(card, x, pass == 0 ? Lang.T("Слабость") : Lang.T("Почти не берёт"), pass == 0 ? Ui.Green : Ui.Cream, kinds.ToArray());
                break;
            }
        }

        /// <summary>Подпись и значки за ней. Возвращает, где кончается ряд.</summary>
        static float Trait(Transform card, float x, string text, Color color, params string[] icons)
        {
            const float y = -52;
            var side = new Vector2(0, 0.5f);
            float wide = Ui.Wide(text, 21) + 4;
            Ui.Label(text, card, side, new Vector2(x + wide * 0.5f, y), new Vector2(wide + 6, 34), 20, color, TextAnchor.MiddleLeft, false);
            x += wide;
            foreach (string icon in icons) { Ui.Icn(icon, card, side, new Vector2(x + 19, y), 36); x += 38; }
            return x;
        }

        void TipRow(Transform box, string name, Advice tip, Vector2 at, Vector2 size, float when)
        {
            string icon, head, note;
            Tip(tip, out icon, out head, out note);
            var b = Ui.Btn(name, box, new Vector2(0.5f, 1), at, size, Ui.Card, () => { Click(); StandUp(tip.Kind); });
            Transform face = b.targetGraphic.transform;
            var side = new Vector2(0, 0.5f);
            Color glow = Ui.Gold; glow.a = 0.3f;
            Ui.Pic("glow", face, side, new Vector2(52, 0), new Vector2(104, 104), glow);
            Ui.Icn(icon, face, side, new Vector2(52, 0), 70);
            const float left = 104;
            float room = size.x - left - 70;
            Ui.Label(head, face, side, new Vector2(left + room * 0.5f, 14), new Vector2(room, 36), Ui.Wide(head, 24) > room ? 20 : 24, Color.white, TextAnchor.MiddleLeft);
            Ui.Tiny(Ui.Label(note, face, side, new Vector2(left + room * 0.5f, -17), new Vector2(room, 30), 21, tip.Kind == AdviceKind.Team ? Ui.Green : Ui.Cream, TextAnchor.MiddleLeft, false), Mathf.Clamp(Mathf.FloorToInt(room / (note.Length * 0.6f)), 15, 21));
            Ui.Icn("arrow", face, new Vector2(1, 0.5f), new Vector2(-38, 0), 40).rectTransform.localRotation = Quaternion.Euler(0, 0, -90);
            var rect = (RectTransform)b.transform;
            slides.Add(new Slide { Rect = rect, Look = b.gameObject.AddComponent<CanvasGroup>(), Home = rect.anchoredPosition, Off = new Vector2(120, 0), In = when });
        }

        void Tip(Advice a, out string icon, out string head, out string note)
        {
            switch (a.Kind)
            {
                case AdviceKind.Team: icon = "squad"; head = Lang.T("Есть отряд сильнее"); note = Lang.T("урон выше на ") + Mathf.RoundToInt((a.Gain - 1) * 100) + "%"; break;
                case AdviceKind.Titan: icon = "titan"; head = Lang.T("Мощь Титана осталась в запасе"); note = Lang.T("в бою коснись звезды справа"); break;
                case AdviceKind.Kits: icon = "pack_melee2"; head = Lang.T("Бесплатные наборы в лавке"); note = Lang.T("урон и здоровье, раз в день"); break;
                case AdviceKind.Daily: icon = "pack_vip_daily"; head = Lang.T("Ежедневный сундук"); note = Lang.T("кристаллы и герой каждый день"); break;
                case AdviceKind.Soul: icon = "pack_souls1"; head = Lang.T("Дар Древа"); note = Lang.T("бесплатная душа, раз в день"); break;
                case AdviceKind.Boon: icon = "tree"; head = Lang.T("Древо душ может вырасти"); note = Lang.T("душ хватает на новое умение"); break;
                case AdviceKind.Gear: icon = "gear_hoard"; head = Lang.T("Сундук мастера"); note = Lang.T("кристаллов хватает на оружие и броню"); break;
                case AdviceKind.Chest: icon = "chest_veteran"; head = Lang.T("Сундук с героем"); note = Lang.T("копии делают отряд сильнее"); break;
                case AdviceKind.Errand:
                    icon = PrepShown ? PrepIcon() : "quest";
                    head = questTitle.text;
                    note = PrepShown && world.Ready < 1 ? Lang.T("Готовность ") + PrepPercent + "%, " + questText.text : questText.text;
                    break;
                default: icon = "today"; head = Lang.T("Дела на сегодня"); note = Lang.T("награды, которые ещё ждут"); break;
            }
        }
    }
}
