using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Окно «Характеристики»: наверху отряд на фоне своей земли, под ним одиннадцать плиток с числами, каждая своего цвета, а ниже
    /// карточка выбранной: что она делает, из чего сложилась и кого победить, чтобы она выросла.
    /// </summary>
    public partial class Hud
    {
        static readonly Stat[] AllStats = { Stat.Hp, Stat.Regen, Stat.Melee, Stat.Ranged, Stat.Magic, Stat.Crit, Stat.Edge, Stat.Armor, Stat.Cover, Stat.Ward, Stat.Speed };

        public static string StatName(Stat s)
        {
            switch (s)
            {
                case Stat.Hp: return Lang.T("Здоровье");
                case Stat.Regen: return Lang.T("Заживление");
                case Stat.Melee: return Lang.T("Ближняя атака");
                case Stat.Ranged: return Lang.T("Дальняя атака");
                case Stat.Magic: return Lang.T("Магия");
                case Stat.Crit: return Lang.T("Шанс сильного удара");
                case Stat.Edge: return Lang.T("Мощь сильного удара");
                case Stat.Armor: return Lang.T("Броня от ударов");
                case Stat.Cover: return Lang.T("Броня от стрел");
                case Stat.Ward: return Lang.T("Броня от магии");
                default: return Lang.T("Скорость");
            }
        }

        static string OriginName(Origin o)
        {
            switch (o)
            {
                case Origin.Start: return Lang.T("начало");
                case Origin.Wins: return Lang.T("победы");
                case Origin.Gear: return Lang.T("вещи");
                case Origin.Set: return Lang.T("набор");
                case Origin.Pet: return Lang.T("питомец");
                case Origin.Heroes: return Lang.T("герои");
                case Origin.Souls: return Lang.T("Древо душ");
                default: return Lang.T("святыня");
            }
        }

        static string OriginIcon(Origin o)
        {
            switch (o)
            {
                case Origin.Start: return "fire";
                case Origin.Wins: return "skull";
                case Origin.Gear: return "armor";
                case Origin.Set: return "star";
                case Origin.Pet: return "paw";
                case Origin.Heroes: return "squad";
                case Origin.Souls: return "tree";
                default: return "shrine";
            }
        }

        /// <summary>Цвет доли на полосе и подчёркивания под слагаемым.</summary>
        static Color OriginColor(Origin o)
        {
            switch (o)
            {
                case Origin.Start: return StartTone;
                case Origin.Wins: return Ui.Gold;
                case Origin.Gear: return Ui.Blue;
                case Origin.Set: return SetTone;
                case Origin.Pet: return Ui.Ember;
                case Origin.Heroes: return Ui.Green;
                case Origin.Souls: return SoulTone;
                default: return ShrineTone;
            }
        }

        static readonly Color StartTone = MeshKit.Hex(0x9FB2C4), SetTone = MeshKit.Hex(0xB07CF0), SoulTone = MeshKit.Hex(0x46D6D0), ShrineTone = MeshKit.Hex(0xF08AC0), NoneTone = MeshKit.Hex(0x8C9DB0);

        /// <summary>Что характеристика делает в бою.</summary>
        string StatSense(Stat s)
        {
            switch (s)
            {
                case Stat.Hp: return Lang.T("Одно на весь отряд. Кончится, и отряд отступит к очагу");
                case Stat.Regen: return Lang.T("Столько здоровья возвращается каждую секунду, даже в бою");
                case Stat.Melee: return Fighters(DamageType.Melee);
                case Stat.Ranged: return Fighters(DamageType.Ranged);
                case Stat.Magic: return Fighters(DamageType.Magic);
                case Stat.Crit: return Lang.T("Как часто удар героя выходит сильным");
                case Stat.Edge: return Lang.T("Сколько наносит сильный удар. Обычный считается за 100%");
                case Stat.Armor: return Lang.T("Столько урона не проходит от каждого удара вблизи");
                case Stat.Cover: return Lang.T("Столько урона не проходит от каждого выстрела");
                case Stat.Ward: return Lang.T("Столько урона не проходит от каждого заклинания");
                default: return Lang.T("Как быстро бежит отряд");
            }
        }

        /// <summary>Кому из отряда нужна эта атака.</summary>
        string Fighters(DamageType type)
        {
            string names = "";
            foreach (var u in world.Party) if (u.Hero.Type == type) names += (names == "" ? "" : ", ") + u.Hero.Name;
            return names == "" ? Lang.T("Прибавка к каждому удару. Сейчас в отряде так никто не бьёт") : Lang.T("Прибавка к каждому удару. Нужна тем, кто в отряде: ") + names;
        }

        static Stat statShown = Stat.Hp;

        /// <summary>Цвет плитки: атаки, здоровье и заживление как в лавке, броня в цвет своего щита.</summary>
        static Color StatTone(Stat s)
        {
            switch (s)
            {
                case Stat.Armor: return WareOf(Stat.Melee);
                case Stat.Cover: return WareOf(Stat.Regen);
                case Stat.Ward: return WareOf(Stat.Magic);
                case Stat.Crit: case Stat.Edge: return CritTone;
                case Stat.Speed: return SpeedTone;
                default: return WareOf(s);
            }
        }

        static readonly Color CritTone = MeshKit.Hex(0xC9543A), SpeedTone = MeshKit.Hex(0x2F9FA8);

        float photoIdle = -1; // меньше нуля: картину земли никто не держит

        /// <summary>Окно закрыли: картина больше не нужна в памяти.</summary>
        void TickStats(float dt)
        {
            if (photoIdle < 0 || Opened == "stats" || Opened == "tower") return;
            photoIdle += dt;
            if (photoIdle < 1) return; // окно ещё уходит с экрана
            photoIdle = -1;
            if (todayView == null) Postcard.Drop();
        }

        /// <summary>Отряд по пояс на фоне земли, по которой он идёт: ведущий в середине и ближе, остальные по сторонам.</summary>
        void SquadBanner(Transform box, float y, float tall)
        {
            Transform frame = Ui.Pic("kit_well", box, new Vector2(0.5f, 1), new Vector2(0, -y - tall * 0.5f), new Vector2(636, tall), Color.white, 1.6f).transform;
            var size = new Vector2(622, tall - 14);
            photoIdle = 0;
            RawImage land = Minimap.Layer(frame, Postcard.Photo(Core.Map.ZoneOf(world.Pos)), size);
            float part = size.y / size.x * Postcard.Shape;
            land.uvRect = new Rect(0, 1 - 0.20f - part, 1, part);
            land.color = new Color(0.80f, 0.82f, 0.90f, 1);
            Ui.Pic("kit_hem", frame, C, Vector2.zero, new Vector2(636, tall), Color.white, 1.7f);
            int n = world.Party.Count;
            float step = Mathf.Min(122, 470f / Mathf.Max(1, n - 1));
            for (int i = n - 1; i >= 0; i--) // крайние позади, ведущий последним, поверх всех
            {
                int place = (i + 1) / 2 * (i % 2 == 1 ? -1 : 1);
                float big = i == 0 ? 190 : 166;
                Ui.Icn("bust_" + world.Party[i].Hero.Id, frame, new Vector2(0.5f, 0), new Vector2(place * step, big * 0.5f - 2), big);
            }
        }

        /// <summary>back: какое окно вернуть, когда это закроют.</summary>
        void OpenStats(UnityEngine.Events.UnityAction back)
        {
            const float Row = 112, First = 318, CardTop = 712, CardTall = 418, Bar = 590;
            const int Most = 6, InRow = 3;
            Transform box = Open(Lang.T("Характеристики"), CardTop + CardTall + 16);
            Opened = "stats";
            Vector2 top = new Vector2(0.5f, 1), left = new Vector2(0, 0.5f), right = new Vector2(1, 0.5f), corner = new Vector2(0, 1), far = new Vector2(1, 1);
            var x = Ui.Btn("back", box, corner, new Vector2(46, -44), new Vector2(64, 64), Ui.Blue, () => { Click(); Close(); back(); });
            Ui.Icn("arrow", x.targetGraphic.transform, C, Vector2.zero, 42).transform.localRotation = Quaternion.Euler(0, 0, 90);

            SquadBanner(box, 94, 168);

            // Плитки по смыслу: жизнь и бег, атаки, сильный удар, броня
            Stat[][] rows = { new[] { Stat.Hp, Stat.Regen, Stat.Speed }, new[] { Stat.Melee, Stat.Ranged, Stat.Magic }, new[] { Stat.Crit, Stat.Edge }, new[] { Stat.Armor, Stat.Cover, Stat.Ward } };
            var tiles = new Button[AllStats.Length]; var values = new Text[AllStats.Length]; var marks = new Image[AllStats.Length]; var shown = new Stat[AllStats.Length];
            int n = 0;
            for (int r = 0; r < rows.Length; r++)
                for (int c = 0; c < rows[r].Length; c++, n++)
                {
                    Stat s = shown[n] = rows[r][c];
                    int many = rows[r].Length;
                    float wide = (632 - 10 * (many - 1)) / (float)many;
                    tiles[n] = Ui.LuxBtn("stat " + s, box, top, new Vector2((c - (many - 1) * 0.5f) * (wide + 10), -First - r * Row), new Vector2(wide, 100), StatTone(s), () => { Click(); statShown = s; refreshWindow(); });
                    Transform face = tiles[n].targetGraphic.transform;
                    Ui.Icn(Ui.StatIcon(s), face, left, new Vector2(42, 14), 54);
                    values[n] = Ui.Label("", face, left, new Vector2(78 + 62, 15), new Vector2(124, 40), 30, Color.white, TextAnchor.MiddleLeft);
                    Ui.Label(StatName(s), face, C, new Vector2(0, -32), new Vector2(wide - 12, 28), 18, Ui.Cream, TextAnchor.MiddleCenter, false);
                    marks[n] = Ui.Icn("check", face, far, new Vector2(-20, -20), 28);
                }

            Image cardTone = Ui.Lux(box, top, new Vector2(0, -CardTop - CardTall * 0.5f), new Vector2(636, CardTall), 1.7f);
            Transform card = cardTone.transform;
            var icon = Ui.Icn("heart", card, corner, new Vector2(60, -58), 80);
            var name = Ui.Label("", card, corner, new Vector2(116 + 180, -34), new Vector2(360, 40), 28, Color.white, TextAnchor.MiddleLeft);
            var total = Ui.Label("", card, far, new Vector2(-18 - 90, -36), new Vector2(180, 50), 40, Ui.Gold, TextAnchor.MiddleRight);
            var sense = Ui.Label("", card, corner, new Vector2(116 + 249, -82), new Vector2(498, 50), 19, Ui.Cream, TextAnchor.MiddleLeft, false);

            // Полоса: сколько от всего числа дало каждое слагаемое
            Ui.Pic("kit_well", card, top, new Vector2(0, -210), new Vector2(614, 196), Color.white, 2f);
            Transform bed = Ui.Pic("panel", card, top, new Vector2(0, -136), new Vector2(Bar + 8, 30), Ui.Panel, 3f).transform;
            var bars = new Image[Most]; var chips = new GameObject[Most]; var chipIcons = new Image[Most]; var chipNames = new Text[Most]; var chipValues = new Text[Most]; var chipLines = new Image[Most];
            for (int i = 0; i < Most; i++)
            {
                bars[i] = Ui.Pic("panel", bed, left, Vector2.zero, new Vector2(20, 22), Color.white, 4f);
                Transform chip = Ui.Node("part " + i, card, corner, new Vector2(20 + 99 + i % InRow * 199, -190 - i / InRow * 64), new Vector2(190, 60));
                chips[i] = chip.gameObject;
                chipIcons[i] = Ui.Icn("fire", chip, left, new Vector2(24, 3), 42);
                chipNames[i] = Ui.Label("", chip, left, new Vector2(52 + 68, 15), new Vector2(136, 24), 17, Ui.Cream, TextAnchor.MiddleLeft, false);
                chipValues[i] = Ui.Label("", chip, left, new Vector2(52 + 68, -9), new Vector2(136, 28), 21, Color.white, TextAnchor.MiddleLeft);
                chipLines[i] = Ui.Pic("panel", chip, new Vector2(0.5f, 0), new Vector2(0, 1), new Vector2(182, 6), Color.white, 6f);
            }

            // Кто её даёт
            Transform giver = Ui.Pic("kit_well", card, new Vector2(0.5f, 0), new Vector2(0, 60), new Vector2(614, 98), Color.white, 2f).transform;
            Transform frame = Ui.Pic("panel", giver, left, new Vector2(54, 0), new Vector2(84, 84), Ui.Panel, 2.2f).transform;
            var who = Ui.Icn("skull", frame, C, Vector2.zero, 78);
            var hint = Ui.Label("", giver, left, new Vector2(108 + 160, 28), new Vector2(320, 26), 17, Ui.Cream, TextAnchor.MiddleLeft, false);
            var beast = Ui.Label("", giver, left, new Vector2(108 + 160, 1), new Vector2(320, 34), 24, Color.white, TextAnchor.MiddleLeft);
            var gives = Ui.Label("", giver, left, new Vector2(108 + 160, -28), new Vector2(320, 26), 17, Ui.Green, TextAnchor.MiddleLeft, false);
            var find = Ui.Btn("find", giver, right, new Vector2(-88, 0), new Vector2(152, 66), Ui.Blue, () =>
            {
                float wait; int land; bool hard;
                Enemy e = world.GiverOf(statShown, out wait, out land, out hard);
                if (e == null) return;
                Seek = e; Flag = null; Click(); Close();
            });
            Ui.Label(Lang.T("Вести"), find.targetGraphic.transform, C, Vector2.zero, new Vector2(144, 50), 25, Color.white);

            refreshWindow = () =>
            {
                for (int i = 0; i < shown.Length; i++)
                {
                    Stat s = shown[i];
                    values[i].text = Ui.Value(s, world.Total(s));
                    marks[i].gameObject.SetActive(world.StatFull(s));
                    Ui.LuxFace(tiles[i], StatTone(s), s == statShown);
                }

                Ui.Tone(cardTone, StatTone(statShown));
                icon.sprite = Ui.Icon(Ui.StatIcon(statShown));
                name.text = StatName(statShown);
                total.text = Ui.Value(statShown, world.Total(statShown));
                sense.text = StatSense(statShown);
                ShowParts(bars, chips, chipIcons, chipNames, chipValues, chipLines, Bar);

                float wait; int land; bool hard;
                Enemy e = world.GiverOf(statShown, out wait, out land, out hard);
                bool done = world.StatFull(statShown);
                find.gameObject.SetActive(e != null && !done);
                if (done)
                {
                    who.sprite = Ui.Icon("check");
                    hint.text = Lang.T("Победы дали всё, что могли");
                    beast.text = Lang.T("Набрано");
                    gives.text = Lang.T("Такие враги дают теперь здоровье");
                }
                else if (e != null)
                {
                    who.sprite = Ui.Icon(FoeFace(e.Def));
                    hint.text = Lang.T("Больше всех даёт");
                    beast.text = e.Def.Name;
                    gives.text = Ui.Amount(e.Gives, e.Amount) + ", " + Story.Lands[Core.Map.ZoneOf(e.Home)];
                }
                else
                {
                    who.sprite = Ui.Icon(hard ? "skull" : land >= 0 ? "lock" : "moon");
                    hint.text = Lang.T("Больше всех даёт");
                    beast.text = hard ? Lang.T("Пока не по силам") : land >= 0 ? Lang.T("Впереди: ") + Lang.T(ShortLands[land]) : wait > 0 ? Lang.T("Все побеждены") : Lang.T("На сегодня всё");
                    gives.text = hard ? Lang.T("Сначала усиль отряд") : land >= 0 ? Lang.T("Победи хозяина земли") : wait > 0 ? Lang.T("Первый вернётся через ") + Ui.Clock(wait) : Lang.T("Вернутся завтра");
                }
                gives.color = e != null || done ? Ui.Green : Ui.Cream;
            };
            refreshWindow();
        }

        /// <summary>Раскладывает число на доли: полоса и подпись к каждой.</summary>
        void ShowParts(Image[] bars, GameObject[] chips, Image[] icons, Text[] names, Text[] values, Image[] lines, float wide)
        {
            var parts = world.PartsOf(statShown, true); // и то, чего ещё нет: видно, чем силу можно поднять
            // Доли складываются внутри своего порядка, а порядки перемножаются
            float flat = 0, first = 1, second = 1, at = 4;
            foreach (var p in parts) if (!p.Share) flat += p.Value; else if (p.Row == 1) first += p.Value; else second += p.Value;
            float all = flat * first * second;
            for (int i = 0; i < bars.Length; i++)
            {
                bool on = i < parts.Count;
                chips[i].SetActive(on);
                float share = !on || all <= 0 ? 0 : (parts[i].Share ? flat * (parts[i].Row == 1 ? 1 : first) : 1) * parts[i].Value / all;
                bars[i].gameObject.SetActive(share > 0.004f);
                if (!on) continue;
                var p = parts[i];
                float w = share * wide;
                bars[i].rectTransform.sizeDelta = new Vector2(Mathf.Max(6, w - 2), 22);
                bars[i].rectTransform.anchoredPosition = new Vector2(at + w * 0.5f, 0);
                bars[i].color = lines[i].color = OriginColor(p.From);
                at += w;
                bool none = p.Value == 0 && p.From != Origin.Wins;
                icons[i].sprite = Ui.Icon(OriginIcon(p.From));
                icons[i].color = none ? Ui.Absent : Color.white;
                if (none) lines[i].color = Ui.Panel;
                values[i].color = none ? NoneTone : Color.white;
                names[i].text = OriginName(p.From);
                values[i].text = none ? Lang.T("пока нет") : p.Share ? "+" + Percent(Mathf.Round(p.Value * 1000) / 1000) : Ui.Value(statShown, p.Value);
                if (p.From == Origin.Wins && Content.Steady(statShown)) values[i].text += Lang.T(" из ") + Ui.Value(statShown, Content.StatCap(statShown, world.Circle));
                Ui.Size(values[i], values[i].text.Length > 10 ? 17 : 21); // «25,8% из 35%» остаётся в одну строку
            }
        }
    }
}
