using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Ворота новой земли после победы. Камера опускается к воротам, печать босса ломается, створки распахиваются,
    /// камера пролетает в проём и поднимается над новой землёй. Там встаёт её имя, а снизу выезжает лист: какие герои
    /// теперь свободны и кто здесь живёт. Пока он открыт, камера медленно летит дальше. После некроманта то же самое
    /// у портала: он загорается на глазах. Касание пропускает сцену.
    /// </summary>
    public partial class Hud
    {
        const float PassGo = 0.8f, PassBack = 0.8f, PassStart = PassGo + 1.5f;
        /// <summary>Сколько секунд после ворот до листа с новостями: над землёй и у портала.</summary>
        const float PassLong = 4.8f, PassPortal = 2.6f;
        /// <summary>На какой секунде полёта над землёй встаёт её имя, у портала раньше.</summary>
        const float PassName = 2.7f, PortalName = 0.9f;

        GameObject pass;
        RectTransform passWords, passTop, passLow, passCard, passSheet;
        CanvasGroup passLook;
        List<string[]> passNews;
        V2 passGate;
        float passAge, passFly, passOver, passTall, passIn;
        bool passBroke, passShown, passLeft;

        /// <summary>Камера у ворот новой земли или у портала, здесь же лист с новостями.</summary>
        public bool Passing { get { return pass != null; } }
        /// <summary>Ворота, у которых идёт сцена, и земля за ними.</summary>
        public V2 PassGate { get { return passGate; } }
        public int PassLand { get { return spoilLand; } }
        /// <summary>Сколько секунд камера летит сквозь ворота. Пока створки закрыты, ноль.</summary>
        public float PassFly { get { return passFly; } }
        /// <summary>Сцену пропустили: камера идёт над воротами прямо к последнему виду, 0…1.</summary>
        public float PassOver { get { return passOver * passOver * (3 - 2 * passOver); } }
        /// <summary>Сцена у портала, а не у ворот. Сколько она идёт и насколько лист уже поднялся.</summary>
        public bool AtRing { get { return spoilLand == 0; } }
        public float PassAge { get { return passAge; } }
        public float PassSlide { get { return Smooth(Mathf.Clamp01(passIn / 0.45f)); } }
        /// <summary>Какую долю экрана снизу занял лист и сколько секунд он открыт.</summary>
        public float PassCover { get { return passSheet == null ? 0 : Mathf.Clamp01((passTall * 0.5f + passSheet.anchoredPosition.y) / High); } }
        public float PassRest { get { return passIn; } }
        /// <summary>Босс новой земли. Он видит, что ворота открылись: поворачивается к камере и рычит. У портала его нет.</summary>
        public Enemy PassHost { get; private set; }
        /// <summary>Камера долетела, пора ломать печать на воротах с этим номером, а -1 — зажигать портал.</summary>
        public UnityAction<int> OnPassage;
        /// <summary>Победа ещё показывается, а то, что она открыла, ждёт своей сцены.</summary>
        bool Awaited { get { return !passBroke && (collecting || spoils != null || Opened == "spoils" || win != null || onward != null || pass != null); } }
        /// <summary>Номер ворот, которые ждут окна победы, чтобы открыться на глазах. -1 — никакие.</summary>
        public int GateAhead { get { return spoilLand > 0 && Awaited ? spoilLand - 1 : -1; } }
        /// <summary>Портал ждёт того же.</summary>
        public bool PortalAhead { get { return spoilCircle > 0 && Awaited; } }
        float PassEnd { get { return PassStart + (AtRing ? PassPortal : PassLong); } }

        void BeginPassage(List<string[]> news)
        {
            Close();
            HideToast();
            HideTitle();
            Stick.Release();
            passNews = news;
            passAge = passFly = passOver = passIn = 0;
            passBroke = passShown = passLeft = false;
            passSheet = null;
            passGate = AtRing ? world.Map.Portal : world.Map.Gates[spoilLand - 1].Mid;
            FarGoal = passGate + new V2(0, 0.2f);
            PassHost = AtRing ? null : world.Enemies.Find(e => e.Def.Boss && !e.Bare && !e.Tower && Ember.Core.Map.ZoneOf(e.Home) == spoilLand);
            RectTransform area = Sheet("passage", out pass);
            var tap = pass.AddComponent<Button>();
            tap.targetGraphic = pass.GetComponent<Image>();
            tap.transition = Selectable.Transition.None;
            tap.onClick.AddListener(() => { if (passAge > 0.5f && passAge < PassEnd) passAge = PassEnd; });
            passTop = Curtain(pass, 1);
            passLow = Curtain(pass, 0);
            passWords = Ui.Node("words", area, new Vector2(0.5f, 0), new Vector2(0, 250), new Vector2(720, 150));
            Ui.Label(AtRing ? Lang.T("Портал горит!") : Lang.T("Печать сломана!"), passWords, C, new Vector2(0, 28), new Vector2(720, 84), 58, Ui.Gold);
            passWords.localScale = Vector3.zero;
            passCard = Ui.Node("card", area, new Vector2(0.5f, 0), new Vector2(0, 236), new Vector2(720, 220));
            passLook = passCard.gameObject.AddComponent<CanvasGroup>();
            passLook.alpha = 0;
            Ui.Pic("glow", passCard, C, new Vector2(0, -20), new Vector2(1250, 460), new Color(0.03f, 0.04f, 0.07f, 0.85f));
            string name = AtRing ? Lang.T("Круг ") + spoilCircle : Story.Lands[spoilLand];
            Ui.Label(name.ToUpperInvariant(), passCard, C, new Vector2(0, 40), new Vector2(720, 90), Mathf.Min(66, Mathf.FloorToInt(880f / name.Length)), Color.white);
            Ui.Pic("panel", passCard, C, new Vector2(0, -10), new Vector2(420, 5), Ui.Gold, 20f);
            Ui.Label(AtRing ? Mood.Of(spoilCircle - 1).Name : Lang.T("Локация ") + (spoilLand + 1) + Lang.T(" из ") + Story.Lands.Length, passCard, C, new Vector2(0, -42), new Vector2(700, 44), 30, Ui.Gold);
            HideWorldUi(true);
        }

        void TickPassage(float dt)
        {
            if (pass == null) return;
            // Пропустили сцену: камера сразу идёт к последнему виду
            if (passAge > PassStart) passFly += dt;
            if (passAge >= PassEnd && passFly < PassEnd - PassStart - 1) passOver = Mathf.MoveTowards(passOver, 1, dt * 2.2f);
            // Земли, люди и звери оживают вокруг места, куда смотрит камера
            if (!AtRing) FarGoal = passGate + new V2(0, Mathf.Lerp(0.2f, 14, Mathf.Max(PassOver, Smooth(Mathf.Clamp01((passFly - 0.8f) / 1.4f)))) + PassGlide);
            float named = AtRing ? PortalName : PassName, call = passShown ? 1 : Mathf.Clamp01((passFly - named) / 0.3f);
            if (passShown && !passLeft) passIn += dt; else passAge += dt;
            float slide = PassSlide, go = Mathf.Clamp01((passAge - 0.1f) / (PassGo - 0.1f)), home = Smooth(Mathf.Clamp01((passAge - PassEnd) / PassBack));
            if (!passShown) home = 0;
            // Имя земли поднимается вместе с листом и остаётся над ним
            passLook.alpha = call * (1 - home);
            passCard.localScale = Vector3.one * (Mathf.Lerp(1.4f, 1, Smooth(call)) * Mathf.Lerp(1, 0.86f, slide));
            passCard.anchoredPosition = new Vector2(0, Mathf.Lerp(236, passTall + 92, slide));
            if (!passBroke && (go >= 1 || passAge >= PassEnd))
            {
                passBroke = true;
                if (OnPassage != null) OnPassage(spoilLand - 1);
            }
            float word = passAge - PassGo - (AtRing ? 0.35f : Gateways.Crack);
            passWords.localScale = Vector3.one * (word <= 0 || passShown || passFly > (AtRing ? named - 0.1f : 0.5f) ? 0.001f : word < 0.18f ? Mathf.Lerp(0.3f, 1.1f, word / 0.18f) : word < 0.3f ? Mathf.Lerp(1.1f, 1, (word - 0.18f) / 0.12f) : 1);
            if (!passShown && passAge >= PassEnd)
            {
                passShown = true;
                passAge = PassEnd;
                Far = 1;
                OpenPath(passNews);
                return;
            }
            Far = Smooth(go) * (1 - home);
            float shut = Smooth(Mathf.Clamp01(passAge / 0.3f)) * (1 - home) * (1 - slide);
            passTop.anchoredPosition = new Vector2(0, 170 - 120 * shut);
            passLow.anchoredPosition = new Vector2(0, -170 + 120 * shut);
            if (passSheet != null) passSheet.anchoredPosition = new Vector2(0, passTall * (slide - 0.5f - home));
            if (home < 1) return;
            Object.Destroy(pass);
            pass = null;
            passSheet = null;
            Far = 0;
            HideWorldUi(false);
        }

        /// <summary>Пока лист открыт, камера плывёт над дорогой в глубь земли, всё медленнее.</summary>
        public float PassGlide { get { return 11 * (1 - Mathf.Exp(-passIn * 0.11f)); } }

        /// <summary>Лист прочитан: он уезжает, камера возвращается к отряду.</summary>
        void LeavePassage()
        {
            if (passSheet == null || passLeft) return;
            Click();
            passLeft = true;
            Opened = null;
        }
    }
}
