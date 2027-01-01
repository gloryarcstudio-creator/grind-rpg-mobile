using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Окно настроек: строки с переключателями, выбор языка, графики и частоты кадров.</summary>
    public partial class Hud
    {
        class Switch { public Image Bed; public RectTransform Knob; public System.Func<bool> On; public float At; }

        const float SwitchWay = 23;
        // Звук и отклик одного цвета, картинка и язык другого
        static readonly Color SoundTone = MeshKit.Hex(0x3F74B8), ViewTone = MeshKit.Hex(0x7C55B8);
        readonly System.Collections.Generic.List<Switch> switches = new System.Collections.Generic.List<Switch>();

        /// <summary>Строка настройки. press пустой, если нажимают не саму строку, а то, что на ней лежит.</summary>
        static Transform SettingRow(Transform box, int i, string name, string icon, string text, UnityAction press)
        {
            Color tone = i < 3 ? SoundTone : ViewTone;
            Vector2 at = new Vector2(0, -138 - i * 84), size = new Vector2(620, 76);
            Transform row = press == null ? Ui.Lux(box, new Vector2(0.5f, 1), at, size, 2f, tone) : Ui.LuxBtn(name, box, new Vector2(0.5f, 1), at, size, tone, press, 2f).targetGraphic.transform;
            Ui.Icn(icon, row, new Vector2(0, 0.5f), new Vector2(48, 0), 50);
            Ui.Label(text, row, new Vector2(0, 0.5f), new Vector2(90 + 140, 0), new Vector2(280, 50), 26, Color.white, TextAnchor.MiddleLeft);
            return row;
        }

        void SwitchRow(Transform box, int i, string name, string icon, string text, System.Func<bool> on, UnityAction press)
        {
            Transform row = SettingRow(box, i, name, icon, text, () => { press(); Click(); });
            Image bed = Ui.Pic("panel", row, new Vector2(1, 0.5f), new Vector2(-70, 0), new Vector2(98, 48), Ui.Grey, 2.6f);
            var knob = Ui.Pic("circle", bed.transform, C, Vector2.zero, new Vector2(42, 42), Color.white).rectTransform;
            switches.Add(new Switch { Bed = bed, Knob = knob, On = on, At = on() ? 1 : 0 });
        }

        static Button RowButton(Transform row, string name, float x, float wide, Color color, UnityAction press, int size, out Text text)
        {
            Button b = Ui.Btn(name, row, new Vector2(1, 0.5f), new Vector2(x, 2), new Vector2(wide, 58), color, press);
            text = Ui.Label("", b.targetGraphic.transform, C, Vector2.zero, new Vector2(wide - 12, 46), size, Color.white);
            return b;
        }

        public void OpenSettings()
        {
            Transform box = Open(Lang.T("Настройки"), Purchases.Test ? 908 : 780);
            Opened = "settings";
            Vector2 top = new Vector2(0.5f, 1);
            switches.Clear();
            SwitchRow(box, 0, "music", "music", Lang.T("Музыка"), () => MusicOn, () => MusicOn = OnMusic());
            SwitchRow(box, 1, "sound", "sound", Lang.T("Звуки"), () => SoundOn, () => SoundOn = OnSounds());
            SwitchRow(box, 2, "buzz", "buzz", Lang.T("Вибрация"), () => Phone.BuzzOn, () => Phone.SetBuzz(!Phone.BuzzOn));

            Text tongue, look, word;
            RowButton(SettingRow(box, 3, null, "globe", Lang.T("Язык"), null), "language", -134, 236, Ui.Blue, () => { Click(); if (OnLanguage != null) OnLanguage(); }, 25, out tongue);
            tongue.text = Lang.Names[Lang.Index];
            RowButton(SettingRow(box, 4, null, "eye", Lang.T("Графика"), null), "look", -134, 236, Ui.Blue, () => { Quality.Next(); Click(); Refresh(); }, 23, out look);
            Transform speed = SettingRow(box, 5, null, "speed", Lang.T("Кадров в секунду"), null);
            var rates = new Button[Quality.Rates.Length];
            for (int i = 0; i < rates.Length; i++)
            {
                int rate = Quality.Rates[i];
                rates[i] = RowButton(speed, "fps " + rate, -54 - (rates.Length - 1 - i) * 80, 76, Ui.Grey, () => { Quality.SetRate(rate); Click(); Refresh(); }, 25, out word);
                word.text = "" + rate;
            }

            var links = new[] { Lang.T("Конфиденциальность"), Lang.T("Условия игры") };
            for (int i = 0; i < links.Length; i++)
            {
                string url = i == 0 ? Phone.PrivacyUrl : Phone.TermsUrl;
                Small(box, i == 0 ? "privacy" : "terms", links[i], new Vector2(i * 314 - 157, -642), 306, Ui.Cream, () =>
                {
                    Click();
                    if (!Phone.Page(url)) Toast("lock", Lang.T("Страницы пока нет"), Lang.T("Адрес вписывают перед выпуском игры"));
                });
            }
            Text resetText = Small(box, "reset", "", new Vector2(0, -718), 620, ResetInk, () =>
            {
                if (confirmReset) { Close(); if (OnReset != null) OnReset(); return; }
                confirmReset = true;
                Refresh();
            });
            Button reset = resetText.transform.parent.parent.GetComponent<Button>(), fast = null;
            if (Purchases.Test)
            {
                Ui.Label(Lang.T("Для проверки, в выпуске этих кнопок не будет"), box, top, new Vector2(0, -786), new Vector2(560, 30), 18, Ui.Cream, TextAnchor.MiddleCenter, false);
                Small(box, "vip reset", Lang.T("Обнулить VIP"), new Vector2(-209, -842), 202, Ui.Cream, () => { Click(); if (OnVipReset != null) OnVipReset(); });
                fast = Small(box, "fast", Lang.T("Быстрый рост"), new Vector2(0, -842), 202, Ui.Cream, () => { Click(); if (OnFast != null) OnFast(); Refresh(); }).transform.parent.parent.GetComponent<Button>();
                Small(box, "checkup", Lang.T("Проверить игру"), new Vector2(209, -842), 202, Ui.Cream, () => { Click(); if (OnCheckup != null) OnCheckup(); });
            }
            refreshWindow = () =>
            {
                if (fast != null) Ui.SetFace(fast, world.Fast ? Ui.Ember : Ui.Card);
                for (int i = 0; i < rates.Length; i++) Ui.SetFace(rates[i], Quality.Rate == Quality.Rates[i] ? Ui.Ember : Ui.Grey);
                look.text = Quality.Name;
                Ui.SetFace(reset, confirmReset ? Ui.Red : Ui.Card);
                resetText.color = confirmReset ? Color.white : ResetInk;
                resetText.text = confirmReset ? Lang.T("Точно? Сотрётся всё, кроме VIP") : Lang.T("Начать заново");
            };
            refreshWindow();
            TickSettings(0);
        }

        static readonly Color ResetInk = MeshKit.Hex(0xFFA79E);

        static Text Small(Transform box, string name, string text, Vector2 at, float wide, Color ink, UnityAction press)
        {
            Button b = Ui.Btn(name, box, new Vector2(0.5f, 1), at, new Vector2(wide, 64), Ui.Card, press);
            return Ui.Label(text, b.targetGraphic.transform, C, Vector2.zero, new Vector2(wide - 14, 50), 21, ink);
        }

        /// <summary>Кружок переключателя едет на своё место.</summary>
        void TickSettings(float dt)
        {
            if (Opened != "settings") return;
            foreach (var s in switches)
            {
                s.At = Mathf.MoveTowards(s.At, s.On() ? 1 : 0, dt * 7);
                s.Knob.anchoredPosition = new Vector2(Mathf.Lerp(-SwitchWay, SwitchWay, s.At), 0);
                s.Bed.color = Color.Lerp(Ui.Grey, Ui.Leaf, s.At);
            }
        }
    }
}
