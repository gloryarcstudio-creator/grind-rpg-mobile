using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Вещи отряда словами, кнопка снаряжения внизу и вести о новых вещах. Само окно лежит в Wardrobe.cs.</summary>
    public partial class Hud
    {
        static readonly string[] SlotNames = { "Оружие", "Шлем", "Щит" }, SlotIcons = { "crit", "heart", "armor" }, RarityNames = { "Обычная", "Необычная", "Редкая", "Эпическая", "Мифическая", "Проклятая" };

        Button gearButton;
        readonly Image[] gearFace = new Image[3];
        GameObject gearDot;
        /// <summary>Какая вещь выбрана в окне, какая ещё не просмотрена и что о ней сказать.</summary>
        string gearPick, gearNew, gearWord;
        float gearPop;
        RectTransform gearMark;

        /// <summary>Главная прибавка вещи словами.</summary>
        public static string GearMain(GearDef g, int level) { return GearWord(g) + (g.Slot == GearSlot.Shield ? " -" : " +") + Percent(g.Power(level)); }
        /// <summary>Что усиливает вещь.</summary>
        public static string GearWord(GearDef g) { return g.Slot == GearSlot.Weapon ? Lang.T("Урон отряда") : g.Slot == GearSlot.Helmet ? Lang.T("Здоровье отряда") : Lang.T("Урон по отряду"); }

        /// <summary>Рисунок особого свойства.</summary>
        static string TraitIcon(GearTrait t)
        {
            switch (t)
            {
                case GearTrait.Keen: return "chance";
                case GearTrait.Frost: return "star_cold";
                case GearTrait.Thirst: return "heart";
                case GearTrait.Regen: return "regen";
                case GearTrait.Luck: return "star_fortune";
                case GearTrait.Fury: return "wrath";
                case GearTrait.Block: return "star_rock";
                case GearTrait.Thorns: return "edge";
                case GearTrait.Mirror: return "ward";
                case GearTrait.Blaze: return "fire";
                case GearTrait.Roar: return "burst";
                case GearTrait.Ward: return "veil";
                case GearTrait.Avenge: return "skull";
                case GearTrait.Hex: return "star_breaker";
                case GearTrait.Grasp: return "hand";
                default: return "seal";
            }
        }

        /// <summary>Особое свойство вещи словами.</summary>
        public static string GearHelp(GearDef g, int level)
        {
            float v = g.TraitPower(level);
            string p = Percent(v);
            switch (g.Trait)
            {
                case GearTrait.Keen: return Lang.T("Шанс крита больше на ") + p;
                case GearTrait.Frost: return Lang.T("Удары замедляют врагов на ") + p + Lang.T(", боссов вдвое слабее");
                case GearTrait.Thirst: return Lang.T("Каждая победа лечит отряд на ") + p;
                case GearTrait.Regen: return Lang.T("Здоровье восстанавливается быстрее на ") + p;
                case GearTrait.Luck: return Lang.T("Шанс ") + p + Lang.T(" получить двойную награду за победу");
                case GearTrait.Fury: return Lang.T("Когда здоровья меньше половины, урон больше на ") + p;
                case GearTrait.Block: return Lang.T("Отбивает каждый ") + Lang.Nth(Mathf.RoundToInt(v)) + Lang.T(" удар");
                case GearTrait.Thorns: return Lang.T("Кто ударил вплотную, получает ") + p + Lang.T(" от лучшего удара отряда");
                case GearTrait.Mirror: return Lang.T("Шанс ") + p + Lang.T(" вернуть стрелу или заклинание хозяину");
                case GearTrait.Blaze: return Lang.T("Удары поджигают врагов: ещё ") + p + Lang.T(" урона за ") + Content.BurnTime + Lang.T(" секунды");
                case GearTrait.Roar: return Lang.T("Когда здоровья меньше половины, рёв оглушает врагов на ") + Lang.Dot(v.ToString("0.#")) + Lang.T(" с");
                case GearTrait.Ward: return Lang.T("Приёмы боссов, огонь и яд ранят слабее на ") + p;
                case GearTrait.Avenge: return Lang.T("Павший враг бросает в соседа череп: ") + p + Lang.T(" удара");
                case GearTrait.Hex: return Lang.T("Самый крепкий враг проклят: урон ему +") + p;
                case GearTrait.Grasp: return Lang.T("Каждый ") + Lang.Nth(Mathf.RoundToInt(v)) + Lang.T(" удар: руки из-под земли держат врагов");
                default: return Lang.T("Простая и надёжная вещь");
            }
        }

        /// <summary>Кнопка снаряжения внизу: видно, что надето.</summary>
        void BuildGearButton()
        {
            gearButton = Ui.Btn("gear", safe, new Vector2(1, 0), new Vector2(-158, 66), new Vector2(94, 94), Color.white, OpenGear, "hud_dusk", 1.6f);
            Transform face = gearButton.targetGraphic.transform;
            gearFace[0] = Ui.Icn("gear_sword", face, C, new Vector2(-4, 8), 80);
            gearFace[1] = Ui.Icn("gear_cap", face, new Vector2(1, 1), new Vector2(-17, -19), 38);
            gearFace[2] = Ui.Icn("gear_boards", face, new Vector2(1, 0), new Vector2(-20, 22), 42);
            gearDot = Dot(face, new Vector2(1, 1), new Vector2(-4, -4), 30);
        }

        void RefreshGearButton()
        {
            for (int i = 0; i < gearFace.Length; i++)
            {
                GearDef g = world.Worn[i];
                gearFace[i].gameObject.SetActive(g != null);
                if (g != null) gearFace[i].sprite = Ui.Icon("gear_" + g.Id);
            }
            gearDot.SetActive(gearNew != null);
        }

        /// <summary>Пришла вещь. Если окно открыто, показываем её прямо в нём и возвращаем true: отдельный баннер не нужен.</summary>
        public bool GearNews(string id, bool fresh)
        {
            gearPick = id;
            if (Opened != "gear") { if (fresh) gearNew = id; return false; }
            gearChest = false; // после сундука окно покажет саму находку на ведущем
            gearWord = fresh ? Lang.T("Новая вещь!") : Lang.T("Уровень вырос!");
            gearPop = 1;
            return true;
        }

        /// <summary>Собран набор: в открытом окне говорим об этом на карточке, иначе баннером.</summary>
        public void SetNews(int set)
        {
            if (Opened == "gear") { gearWord = Lang.T("Набор собран!"); gearPop = 1; refreshWindow(); return; }
            Toast("gear_" + Content.Gear[set].Id, Content.Sets[set].Name + Lang.T(" собран!"), Content.Sets[set].Help);
        }

        void TickGear(float dt)
        {
            if (gearPop <= 0 || gearMark == null) return;
            gearPop = Mathf.Max(0, gearPop - dt * 2.2f);
            gearMark.localScale = Vector3.one * (1 + Mathf.Sin(gearPop * Mathf.PI) * 0.06f);
        }
    }
}
