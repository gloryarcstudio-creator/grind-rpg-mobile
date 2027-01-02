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
        public static readonly Color Ink = MeshKit.Hex(0x15131D), Panel = MeshKit.Hex(0x2B2A3C), Card = MeshKit.Hex(0x3D3B54), Cream = MeshKit.Hex(0xFFF1D8),
            Ember = MeshKit.Hex(0xFF8A2B), Gold = MeshKit.Hex(0xFFC247), Green = MeshKit.Hex(0x7BE36A), Leaf = MeshKit.Hex(0x62C46A), Go = MeshKit.Hex(0x45B04F), Red = MeshKit.Hex(0xE0443E), Blue = MeshKit.Hex(0x3E78C8), Grey = MeshKit.Hex(0x625F78);

        static readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
        static Font caps, plain;
        static Material plate;

        public static Sprite Icon(string name)
        {
            Sprite s;
            if (sprites.TryGetValue(name, out s)) return s;
            var t = Resources.Load<Texture2D>("Icons/" + name);
            float edge = name == "window" ? 96 : name == "panel" ? 42 : name == "chart" ? 56 : name == "hud_pill" ? 47 : name == "hud_dot" || name == "hud_orb" || name == "hud_orbit" || name == "hud_tail" || name == "hud_titan" || name == "hud_bare" ? 0 : name.StartsWith("hud_", System.StringComparison.Ordinal) || name.StartsWith("kit_", System.StringComparison.Ordinal) ? 42 : name == "plaque" ? 36 : name.StartsWith("cell_", System.StringComparison.Ordinal) ? 30 : 0;
            Vector4 border = new Vector4(edge, edge, edge, edge);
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
        public static float Wide(string s, float size) { return EvenText.Span(s, size) * 1.03f; }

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

        /// <summary>Просто цвет без картинки: занавес, затемнение. Краска табличек ему не нужна, иначе цвет уйдёт.</summary>
        public const string Flat = "";
        public static Image Pic(string sprite, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color color, float corner = 1f)
        {
            var img = Node(sprite == Flat ? "flat" : sprite, parent, anchor, pos, size).gameObject.AddComponent<Image>();
            if (sprite != Flat) img.sprite = Icon(sprite);
            img.color = color;
            img.raycastTarget = false;
            if (sprite == "panel" || sprite == "circle")
            {
                if (plate == null) plate = Gfx.Load("EmberPlate");
                img.material = plate; // объём и грани, цвет даёт код
            }
            if (img.sprite != null && img.sprite.border.x > 0)
            {
                img.type = Image.Type.Sliced;
                img.pixelsPerUnitMultiplier = corner;
            }
            return img;
        }

        /// <summary>Окно: бронзовая рама с накладками по углам и мягкой тенью вокруг. Возвращает место внутри, size тоже про него.</summary>
        public static RectTransform Window(Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, out Image rim, bool titled = true)
        {
            rim = Pic("window", parent, anchor, pos, size + new Vector2(40, 40), Color.white);
            rim.raycastTarget = true;
            var box = Node("box", rim.transform, new Vector2(0.5f, 0.5f), Vector2.zero, size);
            if (titled) Pic("rule", box, new Vector2(0.5f, 1), new Vector2(0, -75), new Vector2(Mathf.Min(size.x - 130, 520), 32), Color.white);
            return box;
        }

        /// <summary>Карточка в цвет редкости: окрашенное нутро, светлый узор и бронзовая рама. Цвет меняют через Ui.Tone. Картинки: lux() в art/frames.py.</summary>
        public static Image Lux(Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, float corner = 1.6f)
        {
            Image fill = Pic("kit_tint", parent, anchor, pos, size, Color.white, corner);
            var mid = new Vector2(0.5f, 0.5f);
            float rim = 14 / corner;
            Pic("lace", fill.transform, mid, Vector2.zero, size - new Vector2(rim, rim), Color.white);
            Pic("kit_hem", fill.transform, mid, Vector2.zero, size, Color.white, corner);
            return fill;
        }

        /// <summary>Та же карточка, цвет которой больше не меняется.</summary>
        public static Transform Lux(Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, float corner, Color tone)
        {
            Image fill = Lux(parent, anchor, pos, size, corner);
            Tone(fill, tone);
            return fill.transform;
        }

        /// <summary>Нарисованный босс во всю высоту карточки: голова слева, вправо картина тает. Ложится под раму карточки, поэтому звать сразу после Ui.Lux. Рисует art/lairs.py.</summary>
        public static Image Lair(string boss, Transform card, float tall, float edge = 5)
        {
            var size = new Vector2(tall * 560 / 312, tall);
            Image look = Pic("lair_" + boss, card, new Vector2(0, 0.5f), new Vector2(edge + size.x * 0.5f, 0), size, Color.white);
            look.transform.SetSiblingIndex(Mathf.Max(0, card.childCount - 2)); // рама карточки рисуется последней: картина ложится прямо под неё
            return look;
        }

        /// <summary>Цвет известия по его рисунку: кристаллы бирюзовые, души синие, клады золотые, бой красный.</summary>
        public static Color Topic(string icon)
        {
            switch (icon)
            {
                case "crystal": case "portal": return MeshKit.Hex(0x2A9BA0);
                case "soul": return MeshKit.Hex(0x3F78C8);
                case "tree": return MeshKit.Hex(0x3F9E78);
                case "tower": return MeshKit.Hex(0x6A76B4);
                case "star": case "chest": case "daily": case "gear_hoard": case "crown": case "quest": return MeshKit.Hex(0xB98A2E);
                case "fire": case "melee": case "skull": case "paw": case "titan": return MeshKit.Hex(0xB94A38);
                case "heart": return MeshKit.Hex(0xD0405A);
                case "tent": case "board": return MeshKit.Hex(0x9A6A3A);
                default: return MeshKit.Hex(0x4C7FB0);
            }
        }

        /// <summary>Цвет карточки Lux: закрытое остаётся тусклым.</summary>
        public static void Tone(Image lux, Color c, bool own = true)
        {
            float gray = c.r * 0.3f + c.g * 0.59f + c.b * 0.11f, keep = own ? 1 : 0.35f, deep = own ? 0.66f : 0.5f;
            lux.color = new Color((gray + (c.r - gray) * keep) * deep, (gray + (c.g - gray) * keep) * deep, (gray + (c.b - gray) * keep) * deep + 0.03f, 1);
        }

        /// <summary>Плитка-кнопка в цвет: та же карточка Lux, но её нажимают. Выбранную и обычную различает LuxFace.</summary>
        public static Button LuxBtn(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color tone, UnityAction click, float corner = 1.9f)
        {
            Button b = Btn(name, parent, anchor, pos, size, tone, click, "kit_tint", corner);
            Transform face = b.targetGraphic.transform;
            var mid = new Vector2(0.5f, 0.5f);
            float rim = 14 / corner;
            Pic("lace", face, mid, Vector2.zero, size - new Vector2(rim, rim), Color.white).gameObject.name = "lace";
            Pic("kit_hem", face, mid, Vector2.zero, size, Color.white, corner).gameObject.name = "hem";
            LuxFace(b, tone, false);
            return b;
        }

        static readonly Color HemRest = new Color(0.66f, 0.66f, 0.72f, 1);

        /// <summary>lit: плитка выбрана, она ярче и в светлой раме.</summary>
        public static void LuxFace(Button b, Color tone, bool lit)
        {
            var face = (Image)b.targetGraphic;
            float deep = lit ? 1 : 0.58f;
            face.color = new Color(tone.r * deep, tone.g * deep, tone.b * deep + 0.03f, 1);
            b.GetComponent<Image>().color = lit ? Gold : MeshKit.Shade(tone, 0.28f);
            face.transform.Find("hem").GetComponent<Image>().color = lit ? Color.white : HemRest;
        }

        public static Image Icn(string sprite, Transform parent, Vector2 anchor, Vector2 pos, float size) { return Pic(sprite, parent, anchor, pos, new Vector2(size, size), Color.white); }

        /// <summary>Знак в бронзовом кружке на углу портрета: каким оружием бьёт герой. Возвращает сам знак.</summary>
        public static Image Badge(string icon, Transform parent, Vector2 anchor, Vector2 pos, float size)
        {
            return Icn(icon, Icn("medal", parent, anchor, pos, size).transform, new Vector2(0.5f, 0.5f), new Vector2(0, size * 0.01f), size * 0.7f);
        }

        /// <summary>Мельче надписей в игре нет: на обычном телефоне это чуть больше одиннадцати точек, как советуют для экранов в руке.</summary>
        public const int Least = 21;
        /// <summary>Портрет героя: hero_ — квадрат в раме по редкости, face_ — кружок для карты и мелких мест. Раму рисует art/faces.py, подкладка под портрет не нужна.</summary>
        public static bool Portrait(string icon) { return icon != null && icon.StartsWith("hero_", System.StringComparison.Ordinal); }

        static readonly string[] framed = { "hero_", "pet_", "boss_", "who_", "folk_", "titan" };
        /// <summary>Картинка уже в своей раме: подкладка и клетка ей не нужны. Рисуют art/faces.py, foes.py, neighbours.py.</summary>
        public static bool Framed(string icon)
        {
            if (icon == null) return false;
            for (int i = 0; i < framed.Length; i++) if (icon.StartsWith(framed[i], System.StringComparison.Ordinal)) return true;
            return false;
        }

        /// <summary>С этого размера надпись набрана капителью. Ту же границу знает face() в host.js и EvenText.</summary>
        public const int Loud = 27;
        /// <summary>С этого размера надпись считается заголовком: буквы у неё объёмные.</summary>
        public const int Grand = 36;

        public static Text Label(string text, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, int fontSize, Color color, TextAnchor align = TextAnchor.MiddleCenter, bool outline = true)
        {
            if (caps == null) { caps = Resources.Load<Font>("Fonts/EmberCaps"); plain = Resources.Load<Font>("Fonts/EmberText"); }
            Text t = Node("text", parent, anchor, pos, size).gameObject.AddComponent<EvenText>();
            t.fontSize = Mathf.Max(Least, fontSize);
            t.font = t.fontSize >= Loud ? caps : plain;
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
                o.effectDistance = new Vector2(1.6f, -1.6f);
            }
            return t;
        }

        /// <summary>Место кончилось, и слова всё-таки мельче обычного. Только для длинных имён: сначала попробуй другое место или фразу короче.</summary>
        public static Text Tiny(Text t, int size) { Size(t, size); return t; }

        /// <summary>Новый кегль: вместе с ним меняется и набор, капитель или обычные буквы.</summary>
        public static void Size(Text t, int size) { if (t.fontSize == size) return; t.fontSize = size; t.font = size >= Loud ? caps : plain; }

        public static Button Btn(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color color, UnityAction click, string sprite = "button", float thick = 2f)
        {
            bool kit = sprite == "button";
            if (kit) sprite = "kit_key";
            var lip = Pic(sprite, parent, anchor, pos + new Vector2(0, -5), size, MeshKit.Shade(color, 0.6f), thick);
            lip.gameObject.name = name;
            lip.raycastTarget = true;
            var face = Pic(sprite, lip.transform, new Vector2(0.5f, 0.5f), new Vector2(0, 5), size, color, thick);
            face.gameObject.name = "face";
            var b = lip.gameObject.AddComponent<Button>();
            b.targetGraphic = face;
            b.onClick.AddListener(click);
            var press = lip.gameObject.AddComponent<Squash>();
            press.Face = face.rectTransform;
            press.Kit = kit;
            press.Main = kit && size.y >= MainFrom && !name.StartsWith("tab ", System.StringComparison.Ordinal);
            if (kit) Suit(press, lip, face, color);
            int rank = System.Array.IndexOf(Cells, sprite) - 1;
            if (rank >= Dear) press.Shine = Glint.On(face, 7, 4, 0.6f);
            return b;
        }

        /// <summary>Кнопка без подложки: один значок поверх поля и мягкая тень под ним, чтобы он читался и на снегу. Возвращает кнопку, значок лежит в targetGraphic.</summary>
        public static Button Bare(string name, Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, UnityAction click)
        {
            Button b = Btn(name, parent, anchor, pos, size, Color.white, click, "hud_bare");
            b.GetComponent<Image>().color = Color.white;
            b.targetGraphic.color = Color.clear;
            return b;
        }

        /// <summary>С этой высоты кнопка может быть главной в окне. Ниже золотая кайма съела бы надпись.</summary>
        const float MainFrom = 60;
        /// <summary>С этой редкости по клеткам и портретам бежит блик: эпическая и выше.</summary>
        public const int Dear = (int)Rarity.Epic;
        static bool Calls(Color c) { return Same(c, Ember) || Same(c, Green) || Same(c, Leaf) || Same(c, Go); }
        static bool Same(Color a, Color b) { return Mathf.Abs(a.r - b.r) + Mathf.Abs(a.g - b.g) + Mathf.Abs(a.b - b.b) < 0.02f; }

        // Кнопки рисует art/frames.py: у каждого цвета своя картинка, краска в коде только выбирает её
        static readonly Color[] Tones = { Ink, Card, Panel, Blue, Go, Green, Leaf, Ember, Grey, Red, Gold, MeshKit.Hex(0x8F5BD0), MeshKit.Hex(0x263142) };
        static readonly string[] Suits = { "kit_well", "kit_key", "kit_key", "kit_blue", "kit_green", "kit_green", "kit_green", "kit_ember", "kit_grey", "kit_red", "kit_gold", "kit_violet", "kit_key" };
        static readonly Color Worn = new Color(0.52f, 0.62f, 0.76f, 1); // последний цвет: дело сделано или ещё закрыто

        /// <summary>Одевает кнопку в картинку её цвета. Ту, что стоит нажать (оранжевую или зелёную), в золотую раму с гвоздиками, и по ней бежит блик.</summary>
        static void Suit(Squash b, Image lip, Image face, Color color)
        {
            int k = Tones.Length - 1;
            while (k >= 0 && !Same(color, Tones[k])) k--;
            bool call = b.Main && Calls(color);
            lip.sprite = face.sprite = Icon(k < 0 ? "kit_key" : !call ? Suits[k] : Same(color, Ember) ? "kit_ember2" : "kit_green2");
            face.color = k < 0 ? color : k == Tones.Length - 1 ? Worn : Color.white;
            lip.color = MeshKit.Shade(face.color, 0.5f);
            if (call && b.Shine == null)
            {
                float thick = face.pixelsPerUnitMultiplier;
                b.Shine = Glint.On(face, 9 / thick, 13 / thick, 0.85f);
                b.Shine.transform.SetAsFirstSibling();
            }
            if (b.Shine != null) b.Shine.gameObject.SetActive(call);
        }

        static readonly string[] Cells = { "cell_off", "cell_0", "cell_1", "cell_2", "cell_3", "cell_4", "cell_5" };
        /// <summary>Клетка вещи или питомца в рамке своей редкости. rarity меньше нуля — пустая или закрытая. Рисует art/frames.py.</summary>
        public static string Cell(int rarity) { return Cells[rarity + 1]; }
        /// <summary>Кнопка, сделанная клеткой, меняет рамку.</summary>
        public static void SetCell(Button b, int rarity)
        {
            b.GetComponent<Image>().sprite = b.targetGraphic.GetComponent<Image>().sprite = Icon(Cell(rarity));
            var press = b.GetComponent<Squash>();
            if (press.Shine == null)
            {
                if (rarity < Dear) return;
                press.Shine = Glint.On(b.targetGraphic, 7, 4, 0.6f);
                press.Shine.transform.SetAsFirstSibling();
            }
            press.Shine.gameObject.SetActive(rarity >= Dear);
        }

        public static void SetFace(Button b, Color color)
        {
            var press = b.GetComponent<Squash>();
            if (press.Kit) { Suit(press, b.GetComponent<Image>(), (Image)b.targetGraphic, color); return; }
            b.GetComponent<Image>().color = MeshKit.Shade(color, 0.6f);
            b.targetGraphic.color = color;
        }
    }
}
