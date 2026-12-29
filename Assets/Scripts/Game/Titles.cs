using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Заставка при входе: название локации или места, оружие врагов и чем их бить.</summary>
    public partial class Hud
    {
        const float TitleLasts = 3.6f, AdviceLasts = 5f, TitleLeast = 1.6f;

        /// <summary>Очередь заставок: место — его номер, локация — минус номер минус один.</summary>
        readonly List<int> titles = new List<int>();
        RectTransform title;
        CanvasGroup titleLook;
        float titleAge, titleEnd;

        public bool TitleShown { get { return title != null; } }

        /// <summary>Над отрядом сейчас крупные слова: название земли или, на невысоком экране, баннер. Карточка усиления их пропускает.</summary>
        public bool Overhead { get { return TitleShown || toastLeft > 0 && Screen.height / canvas.scaleFactor < 1420; } }

        public void ShowLand(int zone) { titles.Add(-1 - zone); }
        public void ShowPlace(int place) { titles.Add(place); }

        void HideTitle()
        {
            if (title != null) Object.Destroy(title.gameObject);
            title = null;
        }

        void TickTitle(float dt)
        {
            if (world.Duel != null || cue.gameObject.activeSelf || world.RaidLand >= 0 && world.RaidLand == world.Land) titles.Clear(); // наверху сейчас слова поважнее: приём босса, набег или тревога в лагере
            if (title == null)
            {
                if (titles.Count == 0 || WindowOpen || world.Dead || toastLeft > 0 || Brawl) return; // в драке не до названий
                int next = titles[0];
                titles.RemoveAt(0);
                // Пока заставка ждала, отряд мог уйти
                if (next < 0 ? world.Land == -1 - next : world.Spot == next) BuildTitle(next);
                return;
            }
            titleAge += dt;
            if (Brawl) titleEnd = Mathf.Min(titleEnd, Mathf.Max(TitleLeast, titleAge + 0.5f)); // напали, пока слова на экране: они уступают место
            if (titleAge > titleEnd || WindowOpen || world.Dead) { HideTitle(); return; }
            float k = Mathf.Clamp01(titleAge / 0.35f), ease = 1 - (1 - k) * (1 - k) * (1 - k);
            // Буквы собраны из нескольких слоёв, и полупрозрачные они выглядят грязно: слова влетают и сжимаются, а просвечивают лишь миг
            float gone = 1 - Mathf.Clamp01((titleEnd - titleAge) / 0.22f);
            titleLook.alpha = Mathf.Min(Mathf.Clamp01(titleAge / 0.1f), 1 - gone * gone * gone);
            title.localScale = Vector3.one * (Mathf.Lerp(1.22f, 1, ease) * (1 - 0.3f * gone * gone));
        }

        void BuildTitle(int what)
        {
            titleAge = 0;
            titleEnd = TitleLasts;
            title = Ui.Node("title", safe, new Vector2(0.5f, 1), new Vector2(0, -322), new Vector2(720, 200));
            title.SetSiblingIndex(0); // под кнопками: заставка ничего не закрывает
            titleLook = title.gameObject.AddComponent<CanvasGroup>();
            titleLook.alpha = 0;
            if (OnSound != null) OnSound(what < 0 ? "land" : "place");
            if (what < 0) Land(-1 - what); else Spot(world.Map.Places[what]);
        }

        static void Head(RectTransform title, string name)
        {
            // Длинное название мельче, чтобы влезло в одну строку
            int size = Mathf.Min(58, Mathf.FloorToInt(960f / name.Length));
            Ui.Label(name.ToUpperInvariant(), title, C, new Vector2(0, 44), new Vector2(720, 80), size, Color.white);
        }

        void Land(int zone)
        {
            Head(title, Story.Lands[zone]);
            EnemyDef boss = null;
            foreach (var e in world.Enemies) if (e.Def.Boss && !e.Bare && Core.Map.ZoneOf(e.Home) == zone) boss = e.Def;
            bool beaten = world.BeatenNow(boss.Id) > 0;
            string who = beaten ? world.NameOf(boss) + Lang.T(": побеждён") : Lang.T("Хозяин: ") + world.NameOf(boss);
            Chip(0, 84 + who.Length * 14.5f, beaten ? "check" : "skull", null, who, beaten ? Ui.Green : Ui.Gold, -18);
            Ui.Label(Lang.T("Локация ") + (zone + 1) + Lang.T(" из ") + Story.Lands.Length, title, C, new Vector2(0, 92), new Vector2(600, 34), 23, Ui.Cream);
        }

        void Spot(Place p)
        {
            Head(title, p.Def.Name);
            if (p.Weapons.Count == 0) return;
            bool weak = p.Weak.Count > 0, tough = !weak && p.Tough.Count > 0;
            string arms = Lang.T("Оружие врагов"), hint = weak ? Lang.T("Слабость") : Lang.T("Не берёт");
            float left = Mathf.Max(150, Ui.Wide(arms, 23)), right = Mathf.Max(110, Ui.Wide(hint, 23)); // слова на разных языках разной длины
            float a = left + 42 * p.Weapons.Count + 34, b = weak || tough ? right + 42 * (weak ? p.Weak : p.Tough).Count + 34 : 0, gap = b > 0 ? 14 : 0;
            float x = -(a + gap + b) * 0.5f;
            Chip(x + a * 0.5f, a, null, p.Weapons, arms, MeshKit.Hex(0xFF8A7A), -18);
            if (b > 0) Chip(x + a + gap + b * 0.5f, b, null, weak ? p.Weak : p.Tough, hint, weak ? Ui.Green : Ui.Cream, -18);
            HeroDef ready = weak ? Reserve(p) : null;
            if (ready == null) return;
            // В отряде некому бить по слабости, а в запасе такой герой есть
            titleEnd = AdviceLasts;
            Button take = Ui.Btn("advice", title, C, new Vector2(0, -82), new Vector2(400, 58), Ui.Blue, OpenSquad);
            Ui.Icn("hero_" + ready.Id, take.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(38, 2), 56);
            Ui.Label(Lang.T("Возьми в отряд: ") + ready.Name, take.targetGraphic.transform, C, new Vector2(26, 0), new Vector2(320, 44), 24, Color.white);
        }

        /// <summary>Самый сильный герой из запаса, который бьёт по слабости. null, если такой уже в отряде.</summary>
        HeroDef Reserve(Place p)
        {
            foreach (string id in world.Team) if (p.Weak.Contains(Content.Hero(id).Type)) return null;
            HeroDef best = null;
            foreach (var h in Content.Heroes)
                if (world.CopiesOf(h.Id) > 0 && p.Weak.Contains(h.Type) && (best == null || world.HeroDamage(h) > world.HeroDamage(best))) best = h;
            return best;
        }

        void Chip(float x, float width, string icon, List<DamageType> types, string text, Color color, float y)
        {
            Transform chip = Ui.Pic("panel", title, C, new Vector2(x, y), new Vector2(width, 54), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.86f), 2.2f).transform;
            int n = types == null ? 1 : types.Count;
            for (int i = 0; i < n; i++) Ui.Icn(types == null ? icon : Ui.TypeIcon(types[i]), chip, new Vector2(0, 0.5f), new Vector2(32 + i * 42, 0), 44);
            float from = 14 + n * 42;
            Ui.Label(text, chip, new Vector2(0, 0.5f), new Vector2(from + (width - from) * 0.5f - 6, 0), new Vector2(width - from - 6, 44), 23, color);
        }
    }
}
