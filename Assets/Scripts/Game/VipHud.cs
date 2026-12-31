using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Окно VIP: колода карт, по которой листают уровни, главная награда уровня большой картинкой, остальные короткими числами,
    /// медали больших наград и сундук дня.
    /// Здесь же праздник нового уровня. Картинки рисует art/goods.py, числа лежат в Content.Vips.
    /// </summary>
    public partial class Hud
    {
        /// <summary>Что даёт уровень. Fresh — такого раньше не было, иначе прежняя награда выросла.</summary>
        class Perk
        {
            public string Icon, Name, Value = "", Note;
            /// <summary>Подпись маленькой плитки. Пусто — берётся название.</summary>
            public string Short;
            public bool Fresh;
            public Color Light;
        }
        /// <summary>Большая награда на пути от первого уровня к последнему.</summary>
        class Mile { public int Level; public string Icon; public Image Rim, Face; public Text State; public GameObject Done; }
        /// <summary>Плитка выезжает на место не сразу, а в свою очередь.</summary>
        class Slide { public RectTransform Rect; public CanvasGroup Look; public Vector2 Home, Off; public float In; }

        const string TwoHeroes = "two";
        static readonly Color Won = MeshKit.Hex(0xC9973A);
        readonly List<Slide> slides = new List<Slide>();
        Transform vipCard, dailyPic;
        float slideAge;

        GameObject vipSheet, vipOld;
        RectTransform vipRays, vipBig, vipTap, vipTitle;
        Text vipNumber;
        float vipAge, vipIn;
        int vipFrom = -1, vipTo;

        public static string Percent(float k) { return Lang.Dot((k * 100).ToString("0.#")) + "%"; }

        string VipProgress()
        {
            int next = world.Vip + 1;
            return next < Content.Vips.Length ? world.VipPoints + " / " + Content.Vips[next].Points : world.VipPoints.ToString();
        }

        /// <summary>Чем выше уровень, тем дороже карта: камень, бронза, серебро, золото, самоцвет.</summary>
        static string CardIcon(int level) { return "pack_vip_card" + (level == 0 ? 0 : level < 4 ? 1 : level < 7 ? 2 : level < Content.Vips.Length - 1 ? 3 : 4); }

        static Color CardGlow(int level) { return MeshKit.Hex(level == 0 ? 0x8E9BAD : level < 4 ? 0xF0A060 : level < 7 ? 0xBFD8FF : level < Content.Vips.Length - 1 ? 0xFFD35A : 0xA98CFF); }

        static string ChestIcon(int level) { return level < 4 ? "chest_veteran" : level < 7 ? "chest_elite" : "chest_champion"; }

        /// <summary>Чем уровень level лучше уровня from. Сначала то, чего раньше не было.</summary>
        List<Perk> Perks(int from, int level)
        {
            var list = new List<Perk>();
            VipDef now = Content.Vips[level], was = Content.Vips[from];
            Color gold = MeshKit.Hex(0xFFD35A), blue = MeshKit.Hex(0x7DB8FF), green = MeshKit.Hex(0x6FE08A);
            if (from < Content.DailyVip && level >= Content.DailyVip)
                list.Add(new Perk { Icon = "pack_vip_daily", Name = Lang.T("Ежедневный сундук"), Note = Lang.T("кристаллы и герой каждый день"), Fresh = true, Light = MeshKit.Hex(0xA98CFF) });
            for (int i = 0; i < world.Map.Vips.Count; i++)
            {
                VipZone z = world.Map.Vips[i];
                if (z.Vip > from && z.Vip <= level) list.Add(new Perk { Icon = ZoneIcon(i), Name = z.Name, Note = Lang.T("золотые звери ") + z.Where, Short = Lang.T("Золотые звери"), Fresh = true, Light = gold });
            }
            foreach (var p in Content.Pets)
                if (p.Vip > from && p.Vip <= level) list.Add(new Perk { Icon = "pet_" + p.Id, Name = p.Name, Note = p.Title, Fresh = true, Light = MeshKit.Hex(0xFF9A4A) });
            if (now.Slots > was.Slots) list.Add(new Perk { Icon = "pack_vip_slot", Name = Lang.T("Место в отряде"), Value = "+" + (now.Slots - was.Slots), Note = Lang.T("ещё один боец"), Fresh = true, Light = blue });
            if (now.DailyHeroes > was.DailyHeroes) list.Add(new Perk { Icon = TwoHeroes, Name = Lang.T("Герои дня"), Value = "×" + now.DailyHeroes, Fresh = true, Light = blue });
            if (now.Luck != was.Luck) list.Add(new Perk { Icon = "pack_vip_luck", Name = Lang.T("Удача в бою"), Value = "×" + now.Times, Note = Lang.T("прибавка за победу, шанс ") + Percent(now.Luck), Short = Lang.T("Удача ") + Percent(now.Luck), Fresh = was.Luck <= 0, Light = green });
            if (now.DailyBoost > was.DailyBoost) list.Add(new Perk { Icon = "pack_crystals5", Name = Lang.T("Кристаллы дня"), Value = "+" + Percent(now.DailyBoost), Fresh = was.DailyBoost <= 0, Light = MeshKit.Hex(0x7DEBEE) });
            if (now.ChestLevel > was.ChestLevel) list.Add(new Perk { Icon = ChestIcon(now.ChestLevel), Name = Lang.T("Уровень сундуков"), Short = Lang.T("Сундуки лучше"), Value = "+" + now.ChestLevel, Fresh = was.ChestLevel <= 0, Light = gold });
            return list;
        }

        static string ZoneIcon(int zone) { return "pack_vip_zone" + (zone % 2 + 1); }

        /// <summary>Карта с номером уровня на гладком поле внизу.</summary>
        static Transform VipCard(Transform parent, Vector2 anchor, Vector2 pos, float size, int level, out Image face, out Text number)
        {
            face = Ui.Icn(CardIcon(level), parent, anchor, pos, size);
            number = Ui.Label("VIP " + level, face.transform, C, new Vector2(0, -size * 0.2f), new Vector2(size * 0.5f, size * 0.16f), Mathf.RoundToInt(size * 0.115f), Color.white);
            return face.transform;
        }

        /// <summary>Окно VIP. level — какую карту показать, 0 — ближайший неполученный уровень.</summary>
        void OpenVip(int level)
        {
            float down, seen = StallRoom(VipHeight, out down);
            Transform box = Open("", VipHeight, "open", down);
            Opened = "vip";
            flyers.Clear(); twinkles.Clear(); slides.Clear();
            purse = null; popped = null;
            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0), side = new Vector2(0, 0.5f);
            int last = Content.Vips.Length - 1, page = level > 0 ? level : Mathf.Min(last, world.Vip + 1), shown = 0, level0 = -1, way = 1;
            System.Action<int> turn = to => { if (to < 1 || to > last || to == page) return; way = to < page ? -1 : 1; page = to; Click(); refreshWindow(); };

            Treasury(seen, page);

            // Вывеска
            Ui.Label("VIP", box, top, new Vector2(0, -44), new Vector2(200, 60), 46, Ui.Gold);
            Ui.Icn("vip", box, top, new Vector2(-88, -44), 58);
            Ui.Icn("vip", box, top, new Vector2(88, -44), 58);
            Star(box, top, new Vector2(-150, -30), 26, 0); Star(box, top, new Vector2(142, -62), 30, 1.4f); Star(box, top, new Vector2(18, -22), 22, 2.3f);

            // Колода: посередине карта уровня, по бокам соседние
            const float deck = -214;
            var rays = Ui.Pic("rays", box, top, new Vector2(0, deck), new Vector2(380, 380), Color.white);
            var glow = Ui.Pic("glow", box, top, new Vector2(0, deck), new Vector2(330, 330), Color.white);
            RectTransform cards = Ui.Node("cards", box, top, new Vector2(0, deck), Vector2.zero), pile = null, goods = null;
            for (int i = 0; i < 4; i++) Star(box, top, new Vector2((i % 2 * 2 - 1) * (56 + i * 11), deck + 84 - i * 46), 30 + i % 2 * 8, i * 0.9f);
            Hidden("card left", box, top, new Vector2(-165, deck), new Vector2(130, 190), () => turn(page - 1));
            Hidden("card right", box, top, new Vector2(165, deck), new Vector2(130, 190), () => turn(page + 1));
            Button back = Ui.Btn("back", box, top, new Vector2(-282, deck), new Vector2(64, 92), Ui.Blue, () => turn(page - 1));
            Button on = Ui.Btn("next", box, top, new Vector2(282, deck), new Vector2(64, 92), Ui.Blue, () => turn(page + 1));
            Ui.Icn("arrow", back.targetGraphic.transform, C, Vector2.zero, 42).rectTransform.localRotation = Quaternion.Euler(0, 0, 90);
            Ui.Icn("arrow", on.targetGraphic.transform, C, Vector2.zero, 42).rectTransform.localRotation = Quaternion.Euler(0, 0, -90);
            var need = Ui.Label("", box, top, new Vector2(0, -346), new Vector2(520, 38), 27, Color.white);

            // Путь от нынешнего уровня до следующего
            const float road = 372;
            var now = Ui.Label("", box, top, new Vector2(-250, -392), new Vector2(120, 40), 28, Ui.Gold);
            var next = Ui.Label("", box, top, new Vector2(250, -392), new Vector2(120, 40), 28, Ui.Cream);
            var track = Ui.Pic("kit_well", box, top, new Vector2(0, -392), new Vector2(road, 38), Color.white, 3.1f);
            var fill = Ui.Pic("panel", track.transform, side, new Vector2(3, 0), new Vector2(road - 6, 32), Ui.Gold, 3.7f).rectTransform;
            fill.pivot = side;
            var points = Ui.Label("", track.transform, C, Vector2.zero, new Vector2(road, 36), 23, Color.white);
            Ui.Label(Lang.T("Очки VIP приходят с наборами кристаллов и не сгорают"), box, top, new Vector2(0, -427), new Vector2(620, 30), 18, Ui.Cream, TextAnchor.MiddleCenter, false);

            // Большие награды: касание открывает их уровень
            var miles = Miles();
            for (int i = 0; i < miles.Count; i++)
            {
                Mile m = miles[i];
                var at = new Vector2((i - (miles.Count - 1) * 0.5f) * 103, -936);
                m.Rim = Ui.Pic("circle", box, top, at, new Vector2(94, 94), Color.white);
                m.Rim.gameObject.name = "mile " + i;
                m.Rim.raycastTarget = true;
                var b = m.Rim.gameObject.AddComponent<Button>();
                b.targetGraphic = m.Rim;
                b.onClick.AddListener(() => turn(m.Level));
                m.Face = Ui.Pic("circle", m.Rim.transform, C, Vector2.zero, new Vector2(82, 82), Color.white);
                if (m.Icon == TwoHeroes) { Ui.Icn("face_grom", m.Rim.transform, C, new Vector2(13, 6), 52); Ui.Icn("face_lisa", m.Rim.transform, C, new Vector2(-13, -5), 52); }
                else if (m.Icon.StartsWith("mug_", System.StringComparison.Ordinal) || m.Icon.StartsWith("pack_vip_zone", System.StringComparison.Ordinal)) Ui.Icn(m.Icon, m.Rim.transform, C, Vector2.zero, 84);
                else Ui.Icn(m.Icon, m.Rim.transform, C, new Vector2(0, 2), 68);
                m.State = Ui.Label("", box, top, new Vector2(at.x, -998), new Vector2(102, 28), 19, Ui.Gold);
                m.Done = Ui.Icn("check", m.Rim.transform, new Vector2(1, 0), new Vector2(-12, 14), 34).gameObject;
            }

            // Сундук дня и лавка
            var daily = Ui.Btn("vip daily", box, low, new Vector2(-196, 58), new Vector2(228, 82), Ui.Green, () => { if (world.DailyReady || world.Vip >= Content.DailyVip) TakeDaily(); else turn(Content.DailyVip); });
            dailyPic = Ui.Icn("pack_vip_daily", daily.targetGraphic.transform, side, new Vector2(48, 6), 98).transform;
            var dailyText = Ui.Label("", daily.targetGraphic.transform, side, new Vector2(161, 0), new Vector2(126, 60), 20, Color.white);
            var shop = Ui.Btn("shop", box, low, new Vector2(118, 58), new Vector2(384, 82), Ui.Ember, () => OpenShop(ShopCrystals));
            Ui.Icn("crystal", shop.targetGraphic.transform, side, new Vector2(46, 0), 48);
            Ui.Label(Lang.T("Получить очки VIP"), shop.targetGraphic.transform, C, new Vector2(26, 0), new Vector2(310, 50), 26, Color.white);

            refreshWindow = () =>
            {
                int have = world.Vip;
                now.text = "VIP " + have;
                next.text = have < last ? "VIP " + (have + 1) : "";
                points.text = VipProgress() + (have < last ? "" : Lang.T(", это высший уровень"));
                float k = have < last ? Mathf.Clamp01(world.VipPoints / (float)Content.Vips[have + 1].Points) : 1;
                fill.gameObject.SetActive(k > 0.02f);
                fill.sizeDelta = new Vector2((road - 6) * k, 32);
                need.text = page == have ? Lang.T("Ваш уровень") : page < have ? Lang.T("Уже ваш") : Lang.T("Нужно очков: ") + Content.Vips[page].Points;
                need.color = page <= have ? MeshKit.Hex(0x7FE08A) : Color.white;
                back.interactable = page > 1;
                on.interactable = page < last;
                Ui.SetFace(back, page > 1 ? Ui.Blue : Ui.Grey);
                Ui.SetFace(on, page < last ? Ui.Blue : Ui.Grey);
                foreach (var m in miles)
                {
                    bool got = m.Level <= have, here = m.Level == page;
                    m.Rim.color = here ? Color.white : got ? Ui.Gold : MeshKit.Hex(0x5B7490);
                    m.Face.color = here ? Ui.Ember : got ? MeshKit.Hex(0x7A5A1E) : Ui.Ink;
                    m.State.text = "VIP " + m.Level;
                    m.State.color = here ? Color.white : got ? MeshKit.Hex(0x7FE08A) : Ui.Gold;
                    m.Done.SetActive(got);
                }
                Ui.SetFace(daily, world.DailyReady ? Ui.Green : Ui.Grey);
                dailyText.text = world.DailyReady ? Lang.T("Забрать") : have < Content.DailyVip ? Lang.T("Откроет\nVIP ") + Content.DailyVip : Lang.T("Новый\nзавтра");
                if (shown == page && level0 == have) return;
                bool first = shown == 0;
                shown = page; level0 = have;
                Stock(page);
                Color light = CardGlow(page);
                light.a = 0.3f; rays.color = light;
                light.a = 0.6f; glow.color = light;
                if (goods != null) { Object.Destroy(goods.gameObject); Object.Destroy(pile.gameObject); }
                slides.Clear();
                pile = Ui.Node("pile", cards, C, Vector2.zero, Vector2.zero);
                goods = Ui.Node("goods", box, top, Vector2.zero, Vector2.zero);
                for (int i = 0; i < 3; i++)
                {
                    int of = page + (i < 2 ? i * 2 - 1 : 0); // соседи лежат под картой уровня
                    if (of >= 0 && of <= last) DeckCard(pile, of, of - page, have, first ? 0 : way);
                }
                List<Perk> perks = Perks(page - 1, page);
                bool mine = page <= have; // у полученного уровня рамка золотая и ничего не «новое»
                Enter(BigPerk(perks[0], goods, new Vector2(0, -588), mine), way * 90, 0);
                Row(perks, goods, -806, mine, way * 70, 0.08f);
                slideAge = 0;
            };
            refreshWindow();
        }

        /// <summary>Место для касания поверх картинки, самого его не видно.</summary>
        static void Hidden(string name, Transform box, Vector2 anchor, Vector2 at, Vector2 size, UnityEngine.Events.UnityAction press)
        {
            var b = Ui.Btn(name, box, anchor, at, size, Color.clear, press);
            b.targetGraphic.color = Color.clear;
            b.GetComponent<Image>().color = Color.clear;
        }

        void Enter(RectTransform what, float from, float wait)
        {
            slides.Add(new Slide { Rect = what, Look = Ui.Veil(what.gameObject), Home = what.anchoredPosition, Off = new Vector2(from, 0), In = wait });
        }

        /// <summary>Карта в колоде: своя большая и яркая, соседние поменьше и в тени. У полученных стоит галочка.</summary>
        void DeckCard(Transform pile, int level, int place, int have, int way)
        {
            Image face; Text number;
            float size = place == 0 ? 238 : 168;
            Transform card = VipCard(pile, C, new Vector2(place * 165, place == 0 ? 0 : -8), size, level, out face, out number);
            if (level <= have && level > 0) Ui.Icn("check", card, C, new Vector2(size * 0.27f, -size * 0.36f), size * 0.25f);
            if (place == 0) vipCard = card;
            else
            {
                face.color = new Color(0.55f, 0.6f, 0.7f, 1);
                number.color = new Color(0.8f, 0.84f, 0.9f, 1);
                card.localRotation = Quaternion.Euler(0, 0, place * -7);
            }
            if (way != 0) Enter(face.rectTransform, way * 130, 0);
        }

        /// <summary>Главная награда уровня: снимок золотой зоны, отряд с новым местом или вещь в лучах своего цвета.</summary>
        RectTransform BigPerk(Perk p, Transform box, Vector2 at, bool mine)
        {
            RectTransform tile = Ui.Node("big perk", box, C, at, new Vector2(628, 278));
            Ui.Pic("panel", tile, C, Vector2.zero, new Vector2(628, 278), mine ? Won : p.Fresh ? Ui.Ember : MeshKit.Shade(Ui.Blue, 0.8f), 1.8f);
            bool zone = p.Icon.StartsWith("pack_vip_zone", System.StringComparison.Ordinal), slot = p.Icon == "pack_vip_slot";
            var side = new Vector2(0, 0.5f);
            if (zone) Ui.Pic("vip_zone" + p.Icon.Substring(13), tile, C, Vector2.zero, new Vector2(616, 266), Color.white);
            else Ui.Pic("panel", tile, C, Vector2.zero, new Vector2(616, 266), Color.Lerp(Ui.Ink, p.Light, 0.3f), 1.9f);
            if (slot) Bench(tile);
            if (zone || slot)
            {
                Transform strip = Ui.Pic("panel", tile, new Vector2(0.5f, 0), new Vector2(0, 39), new Vector2(608, 62), new Color(0.05f, 0.07f, 0.11f, 0.8f), 3.4f).transform;
                Ui.Label(p.Name, strip, side, new Vector2(206, 0), new Vector2(380, 46), 32, Color.white, TextAnchor.MiddleLeft);
                Ui.Label(p.Note, strip, new Vector2(1, 0.5f), new Vector2(-158, 0), new Vector2(284, 50), 20, Ui.Cream, TextAnchor.MiddleRight, false);
            }
            else
            {
                Color light = p.Light;
                light.a = 0.35f; Ui.Pic("rays", tile, side, new Vector2(148, 0), new Vector2(260, 260), light);
                light.a = 0.55f; Ui.Pic("glow", tile, side, new Vector2(148, 0), new Vector2(280, 262), light);
                Ui.Icn(p.Icon, tile, side, new Vector2(148, 0), 226);
                bool value = p.Value != "";
                Ui.Label(p.Name, tile, side, new Vector2(446, value ? 82 : 36), new Vector2(330, 92), 36, Color.white, TextAnchor.MiddleLeft);
                if (value) Ui.Label(p.Value, tile, side, new Vector2(446, 14), new Vector2(330, 80), 66, Ui.Gold, TextAnchor.MiddleLeft);
                Ui.Label(p.Note, tile, side, new Vector2(446, value ? -66 : -52), new Vector2(330, 64), 23, Ui.Cream, TextAnchor.MiddleLeft, false);
            }
            if (!p.Fresh || mine) return tile;
            var tag = Ui.Pic("panel", tile, new Vector2(0, 1), new Vector2(66, -13), new Vector2(112, 34), Ui.Ember, 3.4f);
            Ui.Label(Lang.T("НОВОЕ"), tag.transform, C, Vector2.zero, new Vector2(112, 34), 19, Color.white);
            return tile;
        }

        /// <summary>Все награды, кроме первой: до четырёх в ряд, если больше, то в два ряда.</summary>
        void Row(List<Perk> perks, Transform box, float top, bool mine, float from, float wait)
        {
            int rest = perks.Count - 1, first = rest > 4 ? (rest + 1) / 2 : rest;
            for (int i = 0; i < rest; i++)
            {
                bool second = i >= first;
                int n = second ? rest - first : first, k = second ? i - first : i;
                float wide = (628 - 8 * (n - 1)) / n;
                Enter(SmallPerk(perks[i + 1], box, new Vector2((k - (n - 1) * 0.5f) * (wide + 8), top - (second ? 126 : 0)), new Vector2(wide, 118), mine), from, wait + i * 0.06f);
            }
        }

        /// <summary>Нынешний отряд в ряд, а за ним место, которое откроет этот уровень.</summary>
        void Bench(Transform tile)
        {
            var row = new List<string>(world.Team);
            foreach (var h in Content.Heroes) if (row.Count < Content.MaxSlots - 1 && !row.Contains(h.Id)) row.Add(h.Id);
            const float step = 118;
            for (int i = 0; i < Content.MaxSlots; i++)
            {
                bool free = i == Content.MaxSlots - 1;
                var at = new Vector2((i - (Content.MaxSlots - 1) * 0.5f) * step, 32);
                if (free) Ui.Pic("glow", tile, C, at, new Vector2(184, 184), new Color(1, 0.83f, 0.35f, 0.7f));
                if (free) Ui.Pic("panel", tile, C, at, new Vector2(110, 110), Ui.Gold, 2.2f);
                if (free) Ui.Label("+", tile, C, at + new Vector2(0, 4), new Vector2(100, 100), 84, Color.white);
                else Ui.Icn("hero_" + row[i], tile, C, at, 116);
            }
        }

        /// <summary>Награда поменьше: картинка, число и подпись.</summary>
        RectTransform SmallPerk(Perk p, Transform box, Vector2 at, Vector2 size, bool mine)
        {
            RectTransform tile = Ui.Node("small perk", box, C, at, size);
            Ui.Pic("panel", tile, C, Vector2.zero, size, mine ? Won : p.Fresh ? Ui.Ember : MeshKit.Shade(Ui.Blue, 0.8f), 2f);
            Ui.Pic("kit_card", tile, C, Vector2.zero, size - new Vector2(6, 6), Color.white, 2.2f);
            bool tight = size.x < 170;
            float pic = tight ? 62 : 74, value = tight ? 27 : 36, gap = p.Value != "" ? 8 : 0, wide = p.Value != "" ? Ui.Wide(p.Value, value) : 0, room = size.x - pic - gap - 22;
            if (wide > room) { value *= room / wide; wide = room; }
            float left = (size.x - pic - gap - wide) * 0.5f;
            var side = new Vector2(0, 0.5f);
            string word = p.Short ?? p.Name;
            bool two = word.Length * 12.8f > size.x - 8; // подпись в две строки приподнимает картинку
            float lift = two ? 26 : 18;
            var eye = new Vector2(left + pic * 0.5f, lift);
            if (p.Icon == TwoHeroes) { Ui.Icn("face_grom", tile, side, eye + new Vector2(11, 4), pic * 0.76f); Ui.Icn("face_lisa", tile, side, eye + new Vector2(-11, -4), pic * 0.76f); }
            else Ui.Icn(p.Icon, tile, side, eye, pic);
            if (p.Value != "") Ui.Label(p.Value, tile, side, new Vector2(left + pic + gap + wide * 0.5f, lift), new Vector2(wide + 12, 50), (int)value, Ui.Gold);
            Ui.Label(word, tile, new Vector2(0.5f, 0), new Vector2(0, two ? 31 : 25), new Vector2(size.x - 6, two ? 52 : 34), 21, Color.white);
            return tile;
        }

        /// <summary>Награды, которые открываются один раз и навсегда.</summary>
        List<Mile> Miles()
        {
            var list = new List<Mile> { new Mile { Level = Content.DailyVip, Icon = "pack_vip_daily" } };
            for (int i = 0; i < world.Map.Vips.Count; i++) list.Add(new Mile { Level = world.Map.Vips[i].Vip, Icon = ZoneIcon(i) });
            foreach (var p in Content.Pets) if (p.Vip > 0) list.Add(new Mile { Level = p.Vip, Icon = "mug_" + p.Id });
            for (int i = 1; i < Content.Vips.Length; i++)
            {
                if (Content.Vips[i].Slots > Content.Vips[i - 1].Slots) list.Add(new Mile { Level = i, Icon = "pack_vip_slot" });
                if (Content.Vips[i].DailyHeroes > Content.Vips[i - 1].DailyHeroes) list.Add(new Mile { Level = i, Icon = TwoHeroes });
            }
            for (int i = 1; i < list.Count; i++) // вставками: равные остаются в прежнем порядке
                for (int k = i; k > 0 && list[k - 1].Level > list[k].Level; k--) { Mile m = list[k]; list[k] = list[k - 1]; list[k - 1] = m; }
            if (list.Count > 6) list.RemoveRange(6, list.Count - 6);
            return list;
        }

        void Star(Transform parent, Vector2 anchor, Vector2 at, float size, float when)
        {
            Transform star = Ui.Icn("twinkle", parent, anchor, at, size).transform;
            star.localScale = Vector3.zero;
            twinkles.Add(new Twinkle { Star = star, At = when, Pace = 2.8f + when % 1 * 0.6f });
        }

        // ---------- Новый уровень ----------

        /// <summary>Уровень VIP вырос: карта переворачивается новой стороной, под ней всё, что прибавилось.</summary>
        public void VipRise(int from, int to)
        {
            if (vipFrom < 0) { vipFrom = from; vipIn = purse != null && window != null ? 1.3f : 0.3f; } // сначала кристаллы долетят до кошелька
            vipTo = to;
        }

        void OpenVipRise()
        {
            RectTransform area = Sheet("vip rise", out vipSheet);
            vipSheet.GetComponent<Image>().color = new Color(0.05f, 0.05f, 0.12f, 0.9f);
            vipSheet.GetComponent<Image>().raycastTarget = true;
            slides.Clear();
            vipAge = 0;
            Color light = CardGlow(vipTo); light.a = 0.6f;
            var middle = new Vector2(0, 236);
            vipRays = Ui.Pic("rays", area, C, middle, new Vector2(1150, 1150), light).rectTransform;
            Ui.Pic("glow", area, C, middle, new Vector2(520, 520), light);
            vipBig = (RectTransform)VipCard(area, C, middle, 350, vipTo, out _, out vipNumber);
            // Прежняя карта лежит поверх новой, поэтому новая загружена раньше, чем понадобится
            vipOld = Ui.Icn(CardIcon(vipFrom), vipBig, C, Vector2.zero, 350).gameObject;
            vipNumber.text = "VIP " + vipFrom;
            vipNumber.transform.SetAsLastSibling();
            vipTitle = Ui.Label(Lang.T("НОВЫЙ УРОВЕНЬ VIP"), area, C, new Vector2(0, 470), new Vector2(680, 70), 46, Ui.Gold).rectTransform;
            // Главная награда большой картинкой, остальные под ней по четыре в ряд
            List<Perk> perks = Perks(vipFrom, vipTo);
            Enter(BigPerk(perks[0], area, new Vector2(0, -124), false), 0, 1.05f);
            Row(perks, area, -336, false, 0, 1.2f);
            foreach (var s in slides) s.Off = new Vector2(0, -60);
            slideAge = 0;
            vipTap = Ui.Label(Lang.T("Нажми, чтобы продолжить"), area, new Vector2(0.5f, 0), new Vector2(0, 84), new Vector2(600, 50), 27, Color.white).rectTransform;
            var all = Ui.Btn("vip done", vipSheet.transform, C, Vector2.zero, new Vector2(2000, 3000), Color.clear, EndVipRise);
            all.targetGraphic.color = Color.clear;
            all.GetComponent<Image>().color = Color.clear;
        }

        void EndVipRise()
        {
            if (vipSheet == null || vipAge < 1.2f) return; // случайное касание в первый миг не считается
            Click();
            Object.Destroy(vipSheet);
            vipSheet = null;
            vipFrom = -1;
            slides.Clear();
            Refresh();
        }

        void TickVip(float dt, float time)
        {
            if (vipFrom >= 0 && vipSheet == null && feast == null && unbox == null && !Waking && !Unpacking && !Scene && !world.Dead && (vipIn -= dt) <= 0) OpenVipRise();
            if (vipSheet != null)
            {
                vipAge += dt;
                vipRays.localRotation = Quaternion.Euler(0, 0, time * 11);
                // Карта делает полтора оборота, в середине последнего меняется на новую
                float k = Mathf.Clamp01(vipAge / 0.95f), turn = (1 - (1 - k) * (1 - k) * (1 - k)) * 3, wide = Mathf.Abs(Mathf.Cos(turn * Mathf.PI));
                if (turn > 2.5f && vipOld.activeSelf) { vipOld.SetActive(false); vipNumber.text = "VIP " + vipTo; Spark(); if (OnSound != null) OnSound("gem"); }
                float jump = Mathf.Sin(Mathf.Clamp01((vipAge - 0.7f) / 0.5f) * Mathf.PI) * 0.14f, s = Mathf.Min(1, vipAge * 5) + jump;
                vipBig.localScale = new Vector3(Mathf.Max(0.03f, wide) * s, s, 1);
                vipBig.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(time * 1.6f) * 2.5f);
                float t = Mathf.Clamp01(vipAge / 0.3f);
                vipTitle.localScale = Vector3.one * (t * (1 + Mathf.Sin(t * Mathf.PI) * 0.35f) + 0.001f);
                vipTap.gameObject.SetActive(vipAge > 1.9f);
                vipTap.localScale = Vector3.one * (1 + Mathf.Sin(time * 4) * 0.03f);
            }
            else if (window == null) { if (fallSheet == null) slides.Clear(); vipCard = null; dailyPic = null; }
            else if (vipCard != null)
            {
                vipCard.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(time * 1.3f) * 2);
                dailyPic.localScale = Vector3.one * (world.DailyReady ? 1 + Mathf.Sin(time * 5) * 0.05f : 1);
            }
            if (slides.Count == 0) return;
            slideAge += dt;
            bool moving = false;
            foreach (var s in slides)
            {
                float k = Mathf.Clamp01((slideAge - s.In) / 0.24f), q = 1 - (1 - k) * (1 - k);
                s.Rect.anchoredPosition = s.Home + s.Off * (1 - q);
                s.Look.alpha = q;
                moving |= k < 1;
            }
            if (!moving) slides.Clear();
        }

        /// <summary>Искры разлетаются из-под новой карты.</summary>
        void Spark()
        {
            for (int i = 0; i < 16; i++)
            {
                float a = i * 0.3927f + 0.2f, r = 150 + i % 3 * 26;
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                Vector2 at = vipBig.anchoredPosition;
                var star = Ui.Icn("twinkle", vipBig.parent, C, at, 44 + i % 3 * 12);
                star.color = Color.Lerp(CardGlow(vipTo), Color.white, 0.4f);
                flyers.Add(new Flyer { Rect = star.rectTransform, From = at + d * 60, Mid = at + d * r, To = at + d * (r + 90), Time = 0.7f + i % 3 * 0.12f, Turn = 200 });
            }
        }
    }
}
