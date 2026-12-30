using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Эволюция героев на экране: заряд приёма под портретами, строка в окне героя и праздник.</summary>
    public partial class Hud
    {
        /// <summary>Праздник не звезды, а эволюции. Число больше любой звезды.</summary>
        public const int Ascent = 100;

        readonly GameObject[] chargeBack = new GameObject[Content.MaxSlots];
        readonly Image[] chargeFill = new Image[Content.MaxSlots], chargeMark = new Image[Content.MaxSlots];
        readonly float[] chargeShown = new float[Content.MaxSlots];

        static readonly Color ChargeCold = MeshKit.Hex(0xE8632B), ChargeFull = MeshKit.Hex(0xFFE066);

        /// <summary>Полоска под портретом: сколько приёма уже накоплено.</summary>
        void BuildCharge(int i)
        {
            var at = slots[i].GetComponent<RectTransform>().anchoredPosition;
            Image back = Ui.Pic("panel", safe, new Vector2(0, 0), at + new Vector2(0, -44), new Vector2(76, 15), Ui.Ink, 6f);
            chargeBack[i] = back.gameObject;
            chargeFill[i] = Ui.Pic("panel", back.transform, new Vector2(0, 0.5f), new Vector2(3, 0), new Vector2(0, 9), ChargeCold, 9f);
            chargeFill[i].rectTransform.pivot = new Vector2(0, 0.5f);
            chargeMark[i] = Ui.Icn("evolve", slots[i].targetGraphic.transform, new Vector2(1, 1), new Vector2(-10, -9), 34);
            back.gameObject.SetActive(false);
            chargeMark[i].gameObject.SetActive(false);
        }

        /// <summary>Табличка с портретом и именем приёма. На экране их не больше двух, новая встаёт сверху.</summary>
        class Shout { public RectTransform Root; public Image Rim, Face; public Text Name; public float Age = 9; }
        readonly Shout[] shouts = new Shout[2];
        const float ShoutTime = 1.7f;

        /// <summary>Герой выкрикивает имя приёма.</summary>
        public void CallOut(HeroDef h, Color color)
        {
            Shout s = shouts[0].Age > shouts[1].Age ? shouts[0] : shouts[1];
            s.Age = 0;
            s.Rim.color = color;
            s.Face.sprite = Ui.Icon("hero_" + h.Id);
            s.Name.text = h.CrownName;
            s.Root.gameObject.SetActive(true);
        }

        void BuildShouts()
        {
            for (int i = 0; i < shouts.Length; i++)
            {
                var s = new Shout();
                s.Rim = Ui.Pic("panel", safe, new Vector2(0, 0), new Vector2(0, 226 + i * 66), new Vector2(330, 56), Color.white, 2.4f);
                s.Root = s.Rim.rectTransform;
                s.Root.pivot = new Vector2(0, 0.5f);
                Ui.Pic("kit_well", s.Root, C, Vector2.zero, new Vector2(323, 49), Color.white, 2.6f);
                s.Face = Ui.Icn("evolve", s.Root, new Vector2(0, 0.5f), new Vector2(38, 5), 66);
                s.Name = Ui.Label("", s.Root, C, new Vector2(32, 0), new Vector2(240, 44), 25, Color.white, TextAnchor.MiddleLeft);
                s.Root.gameObject.SetActive(false);
                shouts[i] = s;
            }
        }

        void TickShouts(float dt)
        {
            foreach (var s in shouts)
            {
                if (s.Age > ShoutTime) continue;
                s.Age += dt;
                if (s.Age > ShoutTime || WindowOpen) { s.Age = 9; s.Root.gameObject.SetActive(false); continue; }
                float come = Mathf.Clamp01(s.Age / 0.16f), go = Mathf.Clamp01((s.Age - ShoutTime + 0.25f) / 0.25f);
                s.Root.anchoredPosition = new Vector2(Mathf.Lerp(-350, 10, come * (2 - come)) - 360 * go * go, s.Root.anchoredPosition.y);
                s.Face.rectTransform.localScale = Vector3.one * (1 + 0.35f * Mathf.Sin(Mathf.Clamp01(s.Age / 0.3f) * Mathf.PI));
            }
        }

        void TickCharge(float dt, float time)
        {
            TickShouts(dt);
            for (int i = 0; i < slots.Length; i++)
            {
                int at = i == slots.Length - 1 ? world.Slots : i;
                bool used = (i < slots.Length - 1 ? i < world.Slots : world.Perks.Slots > 0) && at < world.Team.Count;
                Unit u = null;
                if (used) foreach (var p in world.Party) if (p.Hero.Id == world.Team[at]) u = p;
                bool on = u != null && world.Ascended(u.Hero);
                if (chargeBack[i].activeSelf != on) { chargeBack[i].SetActive(on); chargeMark[i].gameObject.SetActive(on); }
                if (!on) continue;
                chargeShown[i] = u.Charge < chargeShown[i] ? u.Charge : Mathf.MoveTowards(chargeShown[i], u.Charge, dt * 0.8f);
                bool full = u.Charge >= 1;
                float pulse = 0.5f + 0.5f * Mathf.Sin(time * 8);
                chargeFill[i].rectTransform.sizeDelta = new Vector2(70 * chargeShown[i], 9);
                chargeFill[i].color = full ? Color.Lerp(ChargeFull, Color.white, pulse * 0.6f) : ChargeCold;
                chargeMark[i].rectTransform.localScale = Vector3.one * (full ? 1.08f + 0.14f * pulse : 1);
            }
        }
    }
}
