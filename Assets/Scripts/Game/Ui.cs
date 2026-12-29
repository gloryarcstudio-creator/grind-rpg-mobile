using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Короткие помощники для сборки интерфейса из кода. Единицы — пиксели макета шириной 720.</summary>
    public static class Ui
    {
        /// <summary>Таким оттенком нарисован портрет того, кого ещё нет: видно, кто это, и видно, что он не с нами.</summary>
        public static readonly Color Absent = new Color(0.42f, 0.46f, 0.6f, 1);
        public static readonly Color Ink = MeshKit.Hex(0x1B2430), Panel = MeshKit.Hex(0x26384A), Card = MeshKit.Hex(0x34495E), Cream = MeshKit.Hex(0xFFF3DC),
            Ember = MeshKit.Hex(0xFF8A2B), Gold = MeshKit.Hex(0xFFC247), Green = MeshKit.Hex(0x7BE36A), Leaf = MeshKit.Hex(0x62C46A), Red = MeshKit.Hex(0xFF5A4D), Blue = MeshKit.Hex(0x3F86D8), Grey = MeshKit.Hex(0x5B6B7C);

        static readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
        static Font font;
        static Material plate;

        public static Sprite Icon(string name)
        {
            Sprite s;
            if (sprites.TryGetValue(name, out s)) return s;
            var t = Resources.Load<Texture2D>("Icons/" + name);
            Vector4 border = name == "panel" ? new Vector4(42, 42, 42, 42) : Vector4.zero;
            s = Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0.5f, 0.5f), 100, 0, SpriteMeshType.FullRect, border);
            sprites[name] = s;
            return s;
        }

        public static string StatIcon(Stat s)
        {
            switch (s)
            {
                case Stat.Hp: return "heart";
                case Stat.Regen: return "regen";
                case Stat.Melee: return "melee";
                case Stat.Ranged: return "ranged";
                case Stat.Magic: return "magic";
                case Stat.Armor: return "armor";
                case Stat.Cover: return "cover";
                case Stat.Ward: return "ward";
                case Stat.Crit: return "chance";
                case Stat.Edge: return "edge";
                default: return "speed";
            }
        }

        public static string TypeIcon(DamageType t) { return t == DamageType.Melee ? "melee" : t == DamageType.Ranged ? "ranged" : "magic"; }
        /// <summary>То же оружие светлым рисунком: его красят в цвет силы удара.</summary>
        public static string BlowIcon(DamageType t) { return t == DamageType.Melee ? "blow_melee" : t == DamageType.Ranged ? "blow_ranged" : "blow_magic"; }
        /// <summary>Стрелка у знака оружия: во сколько раз этот вид удара сильнее или слабее обычного.</summary>
        public static string EdgeIcon(float times) { return times >= 1.9f ? "mighty" : times > 1 ? "strong" : "feeble"; }

        public static string ArmorIcon(DamageType t) { return StatIcon(t == DamageType.Melee ? Stat.Armor : t == DamageType.Ranged ? Stat.Cover : Stat.Ward); }

        public static Color RarityColor(Rarity r) { return r == Rarity.Common ? MeshKit.Hex(0x5F87A8) : r == Rarity.Uncommon ? MeshKit.Hex(0x4FA35A) : r == Rarity.Rare ? MeshKit.Hex(0xE08A2E) : r == Rarity.Epic ? MeshKit.Hex(0x9A5BE0) : r == Rarity.Mythic ? MeshKit.Hex(0xC4342E) : MeshKit.Hex(0x129FA6); }

        static readonly string[] Thousands = { "К", "М", "Б", "Т", "Кв", "Кн", "Ск", "Сп" };

        /// <summary>1234 → 1,2К. Дробь остаётся только там, где она важна.</summary>
        public static string Num(float v) { return Lang.Dot(Short(v)); }

        /// <summary>Было и стало. Если после округления числа одинаковые, оба пишутся подробнее, а если и тогда — остаётся одно новое.</summary>
        public static void Pair(float was, float now, out string a, out string b)
        {
            a = Num(was); b = Num(now);
            if (a != b) return;
            a = Lang.Dot(Short(was, true)); b = Lang.Dot(Short(now, true));
            if (a == b) { a = ""; b = Num(now); }
        }

        static string Short(float v, bool fine = false)
        {
            if (v >= 1000)
            {
                // В дальних кругах числа растут без конца: тысячи, миллионы, миллиарды, триллионы и дальше
                int k = 0;
                while ((v >= 1000 || k > 0 && v >= 999.5f) && k < Thousands.Length) { v /= 1000; k++; } // 999,9 тысячи пишется как миллион
                return v.ToString(v < 10 ? fine ? "0.##" : "0.#" : fine ? "0.#" : "0") + Lang.T(Thousands)[k - 1];
            }
            return v < 10 ? v.ToString("0.##") : v.ToString(fine ? "0.#" : "0");
        }

        public static string Amount(Stat s, float v) { return "+" + Value(s, v); }

        /// <summary>Число характеристики с её единицей. Скорость считается от начальной, шанс и сила удара записаны долями.</summary>
        public static string Value(Stat s, float v)
        {
            if (s == Stat.Speed) v /= Content.StartSpeed;
            return Content.Steady(s) ? Hud.Percent(Mathf.Round(v * 1000) / 1000) : Num(v) + (s == Stat.Regen ? Lang.T("/с") : "");
        }

        /// <summary>Примерная ширина строки в нашем шрифте.</summary>
        public static float Wide(string s, float size)
        {
            float w = 0;
            foreach (char c in s) w += c == ' ' ? 0.21f : c == ',' || c == '›' || c == '-' || c == '!' ? 0.32f : c == '1' ? 0.53f : 0.67f;
            return w * size;
        }

        public static string Clock(float seconds)
        {
            int s = Mathf.CeilToInt(seconds);
            return s >= 60 ? s / 60 + ":" + (s % 60).ToString("00") : s + Lang.T(" с");
        }

        /// <summary>anchor — точка родителя (0..1), к которой привязан центр элемента.</summary>
        public static RectTransform Node(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform));
            var r = (RectTransform)go.transform;
            r.SetParent(parent, false);
            r.anchorMin = r.anchorMax = anchor;
            r.pivot = new Vector2(0.5f, 0.5f);
            r.anchoredPosition = pos;
            r.sizeDelta = size;
            return r;
        }

        /// <summary>Прозрачность всей ветки. Второй раз тот же объект её не получает.</summary>
        public static CanvasGroup Veil(GameObject what)
        {
            var look = what.GetComponent<CanvasGroup>();
            return look != null ? look : what.AddComponent<CanvasGroup>();
        }

        public static RectTransform Fill(string name, Transform parent)
        {
            var r = Node(name, parent, Vector2.zero, Vector2.zero, Vector2.zero);
            r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one;
            r.offsetMin = Vector2.zero; r.offsetMax = Vector2.zero;
            return r;
        }

        public static Image Pic(string sprite, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color color, float corner = 1f)
        {
            var img = Node(sprite, parent, anchor, pos, size).gameObject.AddComponent<Image>();
            img.sprite = Icon(sprite);
            img.color = color;
            img.raycastTarget = false;
            if (sprite == "panel" || sprite == "circle")
            {
                if (plate == null) plate = Gfx.Load("EmberPlate");
                img.material = plate; // свет сверху и светлая грань
            }
            if (sprite == "panel")
            {
                img.type = Image.Type.Sliced;
                img.pixelsPerUnitMultiplier = corner;
            }
            return img;
        }

        public static Image Icn(string sprite, Transform parent, Vector2 anchor, Vector2 pos, float size) { return Pic(sprite, parent, anchor, pos, new Vector2(size, size), Color.white); }

        /// <summary>Мельче надписей в игре нет: на обычном телефоне это чуть больше одиннадцати точек, как советуют для экранов в руке.</summary>
        public const int Least = 21;
        /// <summary>С этого размера надпись считается заголовком: буквы у неё объёмные.</summary>
        public const int Grand = 36;

        public static Text Label(string text, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, int fontSize, Color color, TextAnchor align = TextAnchor.MiddleCenter, bool outline = true)
        {
            if (font == null) font = Resources.Load<Font>("Fonts/Rubik-ExtraBold");
            Text t = Node("text", parent, anchor, pos, size).gameObject.AddComponent<EvenText>();
            t.font = font;
            t.fontSize = Mathf.Max(Least, fontSize);
            t.text = text;
            t.color = color;
            t.alignment = align;
            t.raycastTarget = false;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            if (outline && fontSize >= Grand) t.gameObject.AddComponent<Relief>();
            else if (outline)
            {
                var o = t.gameObject.AddComponent<Outline>();
                o.effectColor = new Color(Ink.r, Ink.g, Ink.b, 0.95f);
                o.effectDistance = new Vector2(2, -2);
            }
            return t;
        }

        /// <summary>Место кончилось, и слова всё-таки мельче обычного. Только для длинных имён: сначала попробуй другое место или фразу короче.</summary>
        public static Text Tiny(Text t, int size) { t.fontSize = size; return t; }

        public static Button Btn(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color color, UnityAction click, string sprite = "panel")
        {
            var lip = Pic(sprite, parent, anchor, pos + new Vector2(0, -5), size, MeshKit.Shade(color, 0.6f), 2f);
            lip.gameObject.name = name;
            lip.raycastTarget = true;
            var face = Pic(sprite, lip.transform, new Vector2(0.5f, 0.5f), new Vector2(0, 5), size, color, 2f);
            face.gameObject.name = "face";
            var b = lip.gameObject.AddComponent<Button>();
            b.targetGraphic = face;
            b.onClick.AddListener(click);
            lip.gameObject.AddComponent<Squash>().Face = face.rectTransform;
            return b;
        }

        public static void SetFace(Button b, Color color)
        {
            b.GetComponent<Image>().color = MeshKit.Shade(color, 0.6f);
            b.targetGraphic.color = color;
        }
    }
}
