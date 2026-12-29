using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Дар Древа в окне: эмалевое дно, оправа с гнездом на каждый уровень и значок дара. Выращенный уровень вставляет в гнездо камень,
    /// у полностью раскрытого дара оправа и камни золотые. Картинки рисует art/gifts.py, там же место гнёзд.
    /// </summary>
    public class Gift
    {
        /// <summary>Размер, под который всё расставлено; сам дар растёт и сжимается через Body.localScale.</summary>
        public const float Size = 140;
        const float Socket = Size * 72 / 192, Track = Size * 0.5f * 79.42f / 96;
        static readonly Vector2 C = new Vector2(0.5f, 0.5f);
        static readonly Color cold = new Color(0.5f, 0.54f, 0.7f, 1), quiet = new Color(0.72f, 0.72f, 0.78f, 1), faint = new Color(0.55f, 0.6f, 0.78f, 0.75f);

        public readonly RectTransform Body;
        readonly Image bed, rim, icon;
        readonly Image[] gems = new Image[10];
        int max = -1, level = -1, branch = -1;

        public Gift(Transform parent, Vector2 anchor, Vector2 pos, float size)
        {
            Body = Ui.Node("gift", parent, anchor, pos, new Vector2(Size, Size));
            Body.localScale = Vector3.one * (size / Size);
            bed = Ui.Icn("gift_bedx", Body, C, Vector2.zero, Size * 0.77f);
            rim = Ui.Icn("gift_rim5", Body, C, Vector2.zero, Size);
            icon = Ui.Icn("crit", Body, C, Vector2.zero, Size * 0.515f);
        }

        public void Show(int boon, string face, int at, bool open)
        {
            BoonDef d = Content.Boons[boon];
            int limb = boon / Content.BoonsInBranch;
            bool full = at == d.Max;
            icon.sprite = Ui.Icon(face);
            icon.color = open ? Color.white : faint;
            bed.sprite = Ui.Icon(open ? "gift_bed" + limb : "gift_bedx");
            bed.color = open && at == 0 ? quiet : Color.white;
            rim.sprite = Ui.Icon((full ? "gift_gold" : "gift_rim") + d.Max);
            rim.color = open ? Color.white : cold;
            if (max == d.Max && level == at && branch == limb) return;
            for (int i = 0; i < gems.Length; i++)
            {
                if (i >= at) { if (gems[i] != null) gems[i].gameObject.SetActive(false); continue; }
                if (gems[i] == null) { gems[i] = Ui.Icn("gift_gemg_5", Body, C, Vector2.zero, Socket); icon.transform.SetAsLastSibling(); }
                float a = i * Mathf.PI * 2 / d.Max;
                gems[i].gameObject.SetActive(true);
                gems[i].sprite = Ui.Icon("gift_gem" + (full ? "g" : limb.ToString()) + "_" + d.Max);
                gems[i].rectTransform.anchoredPosition = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * Track;
                gems[i].transform.localRotation = Quaternion.Euler(0, 0, -a * Mathf.Rad2Deg);
                gems[i].transform.localScale = Vector3.one;
            }
            max = d.Max;
            level = at;
            branch = limb;
        }

        /// <summary>Последний камень только что вставили: он вспухает и садится в гнездо.</summary>
        public void Pulse(float flash)
        {
            if (level > 0) gems[level - 1].transform.localScale = Vector3.one * (1 + flash * 0.9f);
        }
    }
}
