using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Табличка со словами над говорящим: выскакивает, держится и сворачивается.</summary>
    public class Speech
    {
        const float Wide = 372, Tall = 84;
        /// <summary>Насколько середина хвостика вынесена за край таблички.</summary>
        const float TailOut = 10;
        readonly Bars bars;
        readonly RectTransform box, tail;
        readonly Text words;
        /// <summary>Насколько табличка поднята над обычным местом и стоит ли она под ногами говорящего.</summary>
        float lift, turned;
        bool below;
        /// <summary>Насколько табличка спряталась под новостью у верхнего края.</summary>
        float shut;

        public Speech(Bars bars)
        {
            this.bars = bars;
            var c = new Vector2(0.5f, 0.5f);
            box = Ui.Node("words", bars.Words, Vector2.zero, Vector2.zero, new Vector2(Wide, 84));
            // Хвостик рисуется после таблички и закрывает кусок её канта, поэтому кант обходит его кругом
            Ui.Pic("hud_plate", box, c, Vector2.zero, new Vector2(Wide, 84), Color.white, 1.8f);
            tail = Ui.Pic("hud_tail", box, new Vector2(0.5f, 0), new Vector2(0, -TailOut), new Vector2(30, 30), Color.white).rectTransform;
            words = Ui.Label("", box, c, new Vector2(0, 1), new Vector2(Wide - 34, 76), 20, Ui.Cream, TextAnchor.MiddleCenter, false);
            box.gameObject.SetActive(false);
        }

        public void Show(bool on) { if (box.gameObject.activeSelf != on) box.gameObject.SetActive(on); }

        /// <summary>head — место над головой на экране, feet — у ног, t — сколько секунд уже говорит, life — сколько всего.</summary>
        public void Say(string line, Vector2 head, Vector2 feet, float t, float life)
        {
            if (words.text != line) words.text = line;
            float dt = Time.unscaledDeltaTime, up = head.y + 82, down = feet.y - 66;
            // Табличка не закрывает ни отряд, ни его полоску: если надо подняться совсем немного, она поднимается, иначе встаёт под ноги говорящему
            float over = Clear(head.x, up, 1), less = Clear(head.x, down, -1);
            bool first = t < 0.05f, under = down - less - Tall * 0.5f > 210 && less < 130;
            if (first || turned > 0.6f)
            {
                bool want = below ? !(over <= 0 && Clear(head.x, up - 24, 1) <= 0) && under : over > 44 && under;
                if (first || want != below) { below = want; turned = first ? 1 : 0; lift = below ? less : over; }
            }
            turned += dt;
            lift = Mathf.MoveTowards(lift, below ? less : over, dt * 420);
            float pop = t < 0.18f ? Mathf.Lerp(0.4f, 1.05f, t / 0.18f) : t > life - 0.15f ? Mathf.Clamp01((life - t) / 0.15f) : Mathf.Lerp(0.5f, 1, turned / 0.15f);
            float y = below ? down - lift : up + lift, x = Along(head.x, y);
            shut = Mathf.MoveTowards(shut, bars.NewsEdge > 0 && y + Tall * 0.5f > bars.NewsEdge ? 1 : 0, dt * 7);
            box.localScale = Vector3.one * Mathf.Max(0.01f, pop * (1 - shut));
            box.anchoredPosition = new Vector2(x, y);
            if (shut < 1) bars.Taken.Add(x, y, Wide, Tall);
            tail.localRotation = Quaternion.Euler(0, 0, below ? 180 : 0);
            tail.anchorMin = tail.anchorMax = new Vector2(0.5f, below ? 1 : 0);
            tail.anchoredPosition = new Vector2(Mathf.Clamp(head.x - x, 44 - Wide * 0.5f, Wide * 0.5f - 44), below ? TailOut : -TailOut);
        }

        /// <summary>Табличка не выходит за край экрана и не заходит под кнопки, которые стоят столбиками по бокам в средней части экрана, а хвостик всё равно показывает на говорящего.</summary>
        float Along(float x, float y)
        {
            float side = Mathf.Lerp(8, 108, (0.19f - Mathf.Abs(y / bars.High - 0.46f)) / 0.05f);
            return Mathf.Clamp(x, Wide * 0.5f + side, bars.Wide - Wide * 0.5f - side);
        }

        /// <summary>На сколько поднять (way = 1) или опустить (-1) табличку, чтобы она никого из отряда не закрывала.</summary>
        float Clear(float at, float y, int way)
        {
            float x = Along(at, y), from = y;
            for (int again = 0; again < 4; again++)
                foreach (var c in bars.Crew)
                    if (x - Wide * 0.5f < c.z && x + Wide * 0.5f > c.x && y - Tall * 0.5f < c.w && y + Tall * 0.5f > c.y) y = way > 0 ? c.w + Tall * 0.5f + 4 : c.y - Tall * 0.5f - 4;
            return (y - from) * way;
        }
    }
}
