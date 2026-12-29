using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Предложение с таймером слева на экране: награда за просмотр ролика. И значок ярости, пока она действует.</summary>
    public partial class Hud
    {
        const float OfferBar = 88;
        RectTransform offer, offerFill, wrathChip, wrathFill;
        Image offerIcon, offerRim;
        Text offerText, wrathText;
        float wrathSize;
        int wrathTold;

        void BuildOffer()
        {
            var o = Ui.Btn("offer", safe, new Vector2(0, 0.5f), new Vector2(66, -70), new Vector2(108, 118), Ui.Panel, TakeOffer);
            offer = (RectTransform)o.transform;
            Transform of = o.targetGraphic.transform;
            offerRim = Ui.Pic("panel", of, C, new Vector2(0, 16), new Vector2(72, 72), Color.white, 2.6f);
            offerIcon = Ui.Icn("heart", of, C, new Vector2(0, 16), 60);
            Ui.Icn("play", of, new Vector2(1, 1), new Vector2(-12, -10), 40);
            offerText = Ui.Label("", of, C, new Vector2(0, -27), new Vector2(110, 30), 23, Ui.Cream);
            Ui.Pic("panel", of, new Vector2(0.5f, 0), new Vector2(0, 11), new Vector2(OfferBar, 10), Ui.Ink, 8f);
            offerFill = Ui.Pic("panel", of, new Vector2(0, 0), new Vector2(10, 11), new Vector2(OfferBar, 10), Ui.Green, 8f).rectTransform;
            offerFill.pivot = new Vector2(0, 0.5f);
            offer.gameObject.SetActive(false);

            wrathChip = Ui.Pic("panel", safe, new Vector2(1, 1), Vector2.zero, new Vector2(ChipWide, 48), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.85f), 2.6f).rectTransform;
            Ui.Icn("wrath", wrathChip, new Vector2(0, 0.5f), new Vector2(24, 4), 36);
            wrathText = Ui.Label("", wrathChip, C, new Vector2(17, 4), new Vector2(64, 32), 21, Color.white);
            wrathFill = Ui.Pic("panel", wrathChip, new Vector2(0, 0), new Vector2(10, 7), new Vector2(ChipBar, 5), Ui.Ember, 12f).rectTransform;
            wrathFill.pivot = new Vector2(0, 0.5f);
            wrathChip.gameObject.SetActive(false);
        }

        static string OfferIcon(OfferKind kind) { return kind == OfferKind.Wrath ? "wrath" : kind == OfferKind.Double ? "tent" : "crystal"; }

        void TickOffer(float time)
        {
            bool on = world.OfferActive && !world.Dead;
            if (offer.gameObject.activeSelf != on) offer.gameObject.SetActive(on);
            if (!on) return;
            bool copy = world.Offer == OfferKind.Copy, stat = world.Offer == OfferKind.Stat;
            offerRim.gameObject.SetActive(copy);
            if (copy) offerRim.color = Ui.RarityColor(Content.Hero(world.OfferHero).Rarity);
            offerIcon.sprite = Ui.Icon(copy ? "hero_" + world.OfferHero : stat ? Ui.StatIcon(world.OfferStat) : OfferIcon(world.Offer));
            offerIcon.rectTransform.sizeDelta = Vector2.one * (copy ? 66 : 60);
            offerText.text = stat ? Ui.Amount(world.OfferStat, world.OfferAmount) : world.Offer == OfferKind.Wrath ? "×" + (int)world.OfferAmount : "+" + (int)world.OfferAmount;
            offerFill.sizeDelta = new Vector2(OfferBar * Mathf.Clamp01(world.OfferLeft / Content.OfferLasts), 10);
            offer.localScale = Vector3.one * (1 + Mathf.Sin(time * 4) * 0.025f);
        }

        /// <summary>Награда за ролик получена: её записывают сразу, а не вместе с очередным сохранением.</summary>
        public System.Action OnEarned;

        void TakeOffer()
        {
            // Здесь подключается реклама за награду: вызвать TakeOffer после успешного показа.
            world.TakeOffer();
            if (OnEarned != null) OnEarned();
            Click();
        }

        /// <summary>Что получено за просмотр. Прибавку, кристаллы и героя видно и так, а про временную помощь скажем словами.</summary>
        public void OfferNews(OfferKind kind, float amount)
        {
            if (kind == OfferKind.Wrath) Toast("wrath", Lang.T("Ярость!"), Lang.T("Удары отряда вдвое сильнее целую минуту"));
            else if (kind == OfferKind.Double) Toast("tent", Lang.T("Двойные награды"), Lang.T("Побед с двойной прибавкой: ") + (int)amount);
            else if (kind == OfferKind.Crystals) Toast("crystal", Lang.T("Кристаллы: +") + (int)amount, Lang.T("Подарок за просмотр"));
        }

        /// <summary>Ярость стоит в одном ряду с благословениями. Возвращает следующее свободное место.</summary>
        float TickWrath(float dt, float x)
        {
            bool on = world.Wrath > 0;
            wrathSize = Mathf.MoveTowards(wrathSize, on ? 1 : 0, dt * 5);
            if (wrathChip.gameObject.activeSelf != wrathSize > 0) wrathChip.gameObject.SetActive(wrathSize > 0);
            if (wrathSize <= 0) return x;
            float beat = on && world.Wrath < 10 ? 1 + Mathf.Abs(Mathf.Sin(world.Wrath * 3)) * 0.09f : 1;
            wrathChip.localScale = Vector3.one * (wrathSize * beat);
            wrathChip.anchoredPosition = new Vector2(x, -198);
            wrathFill.sizeDelta = new Vector2(Mathf.Max(5, ChipBar * world.Wrath / Content.WrathTime), 5);
            int now = Mathf.CeilToInt(world.Wrath);
            if (now != wrathTold) { wrathTold = now; wrathText.text = Ui.Clock(now); }
            return x - (ChipWide + 6) * wrathSize;
        }
    }
}
