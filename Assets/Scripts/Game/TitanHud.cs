using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Мощь Титана на экране: круглая кнопка с зарядом и табличка над алтарём. Окно и сцена пробуждения лежат в TitanWindow.cs.</summary>
    public partial class Hud
    {
        /// <summary>Место кнопки Титана от правого нижнего угла.</summary>
        public static readonly Vector2 TitanAt = new Vector2(-72, 292);
        static readonly Color dusk = new Color(0.36f, 0.4f, 0.48f, 1), flame = new Color(1f, 0.62f, 0.16f, 1);

        /// <summary>Во сколько раз меньше круг Титана в бою, пока сила не накоплена.</summary>
        const float SmallTitan = 0.72f;
        Button titanButton;
        float titanLess;
        Image titanFace, titanFill, titanLock;
        Text titanText;
        RectTransform altarSign;
        Text altarTitle, altarText, altarCount;
        int titanShown = -1, altarShown = -1;

        /// <summary>Хранитель, к которому игрок попросил дорогу в окне Титана.</summary>
        public Enemy Seek;
        /// <summary>Нажали на заряженную кнопку: пора превращаться.</summary>
        public UnityAction OnTitan;

        void BuildTitan()
        {
            // Круглая кнопка: тёмный обод, заряд бежит по нему, внутри звезда или лицо Титана
            titanButton = Ui.Btn("titan", safe, new Vector2(1, 0), TitanAt, new Vector2(120, 120), Ui.Ink, TapTitan);
            var lip = titanButton.GetComponent<Image>();
            foreach (var part in new[] { lip, (Image)titanButton.targetGraphic }) { part.sprite = Ui.Icon("circle"); part.type = Image.Type.Simple; }
            Transform face = titanButton.targetGraphic.transform;
            titanFill = Ui.Pic("ring", face, C, Vector2.zero, new Vector2(118, 118), flame);
            titanFill.type = Image.Type.Filled;
            titanFill.fillMethod = Image.FillMethod.Radial360;
            titanFill.fillOrigin = 2;
            titanFill.fillAmount = 0;
            Ui.Pic("circle", face, C, Vector2.zero, new Vector2(90, 90), MeshKit.Hex(0x4A3340));
            titanFace = Ui.Icn("star", face, C, new Vector2(0, 2), 74);
            titanLock = Ui.Icn("lock", face, new Vector2(1, 0), new Vector2(-20, 26), 36);
            titanText = Ui.Label("", face, new Vector2(0.5f, 0), new Vector2(0, 8), new Vector2(150, 38), 28, Ui.Cream);

            altarSign = Ui.Pic("panel", canvas.transform, Vector2.zero, Vector2.zero, new Vector2(344, 118), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.86f), 2.2f).rectTransform;
            altarSign.SetSiblingIndex(1);
            altarTitle = Ui.Label("", altarSign, new Vector2(0.5f, 1), new Vector2(0, -24), new Vector2(336, 30), 20, Ui.Cream);
            altarText = Ui.Label("", altarSign, new Vector2(0.5f, 1), new Vector2(0, -53), new Vector2(336, 30), 20, Ui.Gold);
            altarCount = Ui.Label("", altarSign, new Vector2(0.5f, 0), new Vector2(0, 25), new Vector2(376, 40), 32, Color.white);
            altarSign.gameObject.SetActive(false);
        }

        void TapTitan()
        {
            if (world.TitanReady) { if (OnTitan != null) OnTitan(); }
            else if (!world.IsTitan) { Click(); OpenTitan(); }
        }

        /// <summary>Ставит табличку над её местом на поле, в стороне от кнопок и от отряда: Bars.Place.</summary>
        public System.Action<RectTransform, Vector2> Lodge;

        /// <summary>Табличка висит над статуей и не мешает смотреть на бой.</summary>
        void TickAltar(Camera cam)
        {
            V2 at = world.Map.Altar;
            bool near = !Podium.Shown && !Introducing && !Scene && !world.Dead && !world.InCombat && !world.IsTitan && Mathf.Abs(at.x - world.Pos.x) < 6 && Mathf.Abs(at.y + 2 - world.Pos.y) < 9;
            if (altarSign.gameObject.activeSelf != near) altarSign.gameObject.SetActive(near);
            if (!near) return;
            Vector3 s = cam.WorldToScreenPoint(Gfx.W(at + new V2(0, 3.7f), 3.9f));
            Vector2 p = new Vector2(s.x, s.y) / canvas.scaleFactor;
            // Издалека статуя уходит под верхние панели: табличка сперва прижимается под них, а дальше прячется
            float under = Screen.height / canvas.scaleFactor - 286, fade = 1 - Mathf.Clamp01((p.y - under - 40) / 60);
            altarSign.localScale = Vector3.one * Mathf.Max(0.01f, fade);
            if (Lodge != null) Lodge(altarSign, new Vector2(p.x, Mathf.Min(p.y, under)));
            int now = world.AltarLit ? 100 + world.TitanLevel : world.GemsFound * 10 + world.GemsPlaced;
            if (now == altarShown) return;
            altarShown = now;
            bool lit = world.AltarLit;
            altarTitle.text = lit ? Lang.T("Алтарь пробуждён") : world.GemsReady ? Lang.T("Все самоцветы собраны,") : Lang.T("Собери все самоцветы, чтобы");
            altarText.text = lit ? Lang.T("Мощь Титана: уровень ") + world.TitanLevel : world.GemsReady ? Lang.T("встань в круг алтаря") : Lang.T("пробудить мощь Титана");
            altarCount.text = lit ? "" : (world.GemsReady ? world.GemsPlaced : world.GemsFound) + "/" + Content.GemCount;
            altarSign.sizeDelta = new Vector2(344, lit ? 78 : 118);
        }

        void TickTitan(float dt, float time, Camera cam)
        {
            TickAltar(cam);
            TickTitanWindow(dt, time, cam);
            if (Seek != null && (Seek.Def.Gem > 0 && world.Gems[Seek.Def.Gem - 1] || !Seek.Alive)) Seek = null;

            bool on = world.IsTitan, ready = world.TitanReady, known = world.TitanLevel > 0;
            titanFill.fillAmount = on ? world.TitanLeft / world.TitanLasts : known ? world.Rage : world.GemsFound / (float)Content.GemCount;
            titanFill.color = on ? Color.Lerp(flame, Ui.Red, 0.5f + 0.5f * Mathf.Sin(time * 9)) : ready ? Color.Lerp(Ui.Gold, Color.white, 0.3f + 0.3f * Mathf.Sin(time * 6)) : known ? flame : Ui.Grey;
            // Пока Титан только копит силу, в бою его круг меньше. Накопил — вырастает на глазах
            titanLess = Mathf.MoveTowards(titanLess, on || ready ? 0 : battle, dt * 4);
            titanButton.transform.localScale = Vector3.one * (ready ? 1.06f + Mathf.Sin(time * 5) * 0.06f : on ? 1.05f : 1) * Mathf.Lerp(1, SmallTitan, titanLess);
            ((RectTransform)titanButton.transform).anchoredPosition = TitanAt + new Vector2(20, -17) * titanLess;
            titanFace.rectTransform.localRotation = Quaternion.Euler(0, 0, ready ? Mathf.Sin(time * 10) * 4 : 0);
            // Надпись меняется редко, поэтому строку собираем только при смене
            int now = on ? 2000 + Mathf.CeilToInt(world.TitanLeft) : ready ? 1999 : known ? 1000 + Mathf.FloorToInt(world.Rage * 100) : world.GemsFound;
            if (now == titanShown) return;
            titanShown = now;
            titanFace.sprite = Ui.Icon(known ? "titan" : "star");
            titanFace.rectTransform.sizeDelta = Vector2.one * (known ? 88 : 66);
            titanFace.color = on || ready ? Color.white : known ? new Color(0.68f, 0.68f, 0.74f, 1) : dusk;
            titanLock.gameObject.SetActive(!known);
            titanText.text = on ? Mathf.CeilToInt(world.TitanLeft).ToString() : ready ? Lang.T("Титан!") : known ? Mathf.FloorToInt(world.Rage * 100) + "%" : world.GemsFound + "/" + Content.GemCount;
            titanText.color = on || ready ? Ui.Gold : Ui.Cream;
            titanText.fontSize = on ? 34 : 28;
        }

        Enemy Guardian(int gem)
        {
            foreach (var e in world.Enemies) if (e.Def.Gem == gem + 1) return e;
            return null;
        }
    }
}
