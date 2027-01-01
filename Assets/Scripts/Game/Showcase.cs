using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Витрина лавки: объёмные картинки наборов (их рисует art/goods.py), ленты с заголовками
    /// и то, что видно после покупки: кристаллы летят в кошелёк, набор подпрыгивает, над ним всплывает прибавка.
    /// </summary>
    public partial class Hud
    {
        /// <summary>Летящий значок или всплывающее число.</summary>
        class Flyer { public RectTransform Rect; public Vector2 From, Mid, To; public float In, Time, Turn; public Text Text; public bool Coin; }
        class Twinkle { public Transform Star; public float At, Pace; }

        readonly List<Flyer> flyers = new List<Flyer>();
        readonly List<Twinkle> twinkles = new List<Twinkle>();
        readonly Transform[] packPics = new Transform[Content.Packs.Length];
        Text purse;
        Transform purseGem, popped;
        float purseShown, purseRate, purseWait, pursePop, popAt;

        static string PackIcon(Stat s) { return s == Stat.Melee ? "pack_melee" : s == Stat.Ranged ? "pack_ranged" : s == Stat.Magic ? "pack_magic" : s == Stat.Hp ? "pack_hp" : "pack_regen"; }

        /// <summary>Цвет товара в лавке: удар синий, выстрел янтарный, магия лиловая, здоровье алое, лечение зелёное.</summary>
        static Color WareOf(Stat s) { return MeshKit.Hex(s == Stat.Melee ? 0x4F86C8 : s == Stat.Ranged ? 0xC98A35 : s == Stat.Magic ? 0x8A52D0 : s == Stat.Hp ? 0xD0405A : 0x3FA45B); }
        static Color GlowOf(Stat s) { return MeshKit.Hex(s == Stat.Melee ? 0x9CC4EE : s == Stat.Ranged ? 0xF0C070 : s == Stat.Magic ? 0xB07CF0 : s == Stat.Hp ? 0xFF6A78 : 0x6FE08A); }

        /// <summary>Кошелёк в углу окна. Число в нём не скачет, а набегает.</summary>
        void SetPurse(Transform box)
        {
            flyers.Clear();
            twinkles.Clear();
            parades.Clear();
            popped = null;
            for (int i = 0; i < packPics.Length; i++) packPics[i] = null;
            purseGem = Ui.Icn("crystal", box, new Vector2(0, 1), new Vector2(38, -44), 42).transform;
            purse = Ui.Label(Ui.Num(world.Crystals), box, new Vector2(0, 1), new Vector2(120, -44), new Vector2(120, 44), 28, Color.white, TextAnchor.MiddleLeft);
            purseShown = world.Crystals;
            purseWait = pursePop = 0;
        }

        /// <summary>Лента с загнутыми концами, как у вывески.</summary>
        static void Ribbon(Transform box, string title, Color color, float y)
        {
            Vector2 top = new Vector2(0.5f, 1);
            for (int side = -1; side <= 1; side += 2)
            {
                var tail = Ui.Pic("tail", box, top, new Vector2(side * 279, y - 9), new Vector2(66, 42), MeshKit.Shade(color, 0.78f));
                if (side > 0) tail.rectTransform.localScale = new Vector3(-1, 1, 1);
            }
            var face = Ui.Pic("panel", box, top, new Vector2(0, y), new Vector2(534, 44), color, 6f);
            Ui.Pic("panel", face.transform, new Vector2(0.5f, 1), new Vector2(0, -9), new Vector2(526, 12), new Color(1, 1, 1, 0.16f), 6f);
            Ui.Label(title, face.transform, C, Vector2.zero, new Vector2(500, 40), 26, Color.white);
        }

        /// <summary>Картинка набора: мягкий свет позади, сама вещь и несколько бликов.</summary>
        Transform Goods(string icon, Transform card, Vector2 anchor, Vector2 pos, float size, Color light, int stars)
        {
            if (!icon.StartsWith("pack_")) icon = "pack_" + icon;
            light.a = 0.5f;
            Ui.Pic("glow", card, anchor, pos, new Vector2(size * 1.3f, size * 1.3f), light);
            Transform pic = Ui.Icn(icon, card, anchor, pos, size).transform;
            for (int i = 0; i < stars; i++)
            {
                // Места бликов у каждой картинки свои, но от раза к разу одни и те же
                float a = i * 2.4f + pos.x * 0.013f + size, r = size * (0.14f + 0.09f * (i % 3));
                var star = Ui.Icn("twinkle", pic, C, new Vector2(Mathf.Cos(a) * r, Mathf.Sin(a) * r * 0.7f - size * 0.02f), size * 0.17f).transform;
                star.localScale = Vector3.zero;
                twinkles.Add(new Twinkle { Star = star, At = i * 0.83f + (pos.y + pos.x) * 0.011f, Pace = 2.6f + i % 3 * 0.7f });
            }
            return pic;
        }

        void Pop(Transform pic) { if (popped != null) popped.localScale = Vector3.one; popped = pic; popAt = 1; }

        /// <summary>Набор силы куплен: картинка подпрыгивает, над ней всплывает прибавка.</summary>
        void Praise(Transform pic, string gain, Color color)
        {
            Pop(pic);
            Transform card = pic.parent, box = card.parent;
            card.SetAsLastSibling(); // число не прячется под соседними карточками
            Vector2 at = ((RectTransform)pic).anchoredPosition + new Vector2(0, 10);
            var text = Ui.Label(gain, card, new Vector2(0.5f, 1), at, new Vector2(200, 50), 38, Color.Lerp(color, Color.white, 0.45f));
            flyers.Add(new Flyer { Rect = text.rectTransform, Text = text, From = at, Mid = at + new Vector2(0, 62), To = at + new Vector2(0, 78), Time = 0.95f });
            for (int i = 0; i < 7; i++)
            {
                float a = i * 0.9f + 0.4f;
                var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                var star = Ui.Icn("twinkle", card, new Vector2(0.5f, 1), at, 30);
                star.color = Color.Lerp(color, Color.white, 0.5f);
                flyers.Add(new Flyer { Rect = star.rectTransform, From = at + d * 14, Mid = at + d * 62, To = at + d * 74, Time = 0.45f + (i % 3) * 0.08f, Turn = 160 });
            }
        }

        /// <summary>Оплаченный набор кристаллов: они сыплются с картинки в кошелёк, и число набегает.</summary>
        public void Bought(PackDef pack)
        {
            Refresh();
            Thank();
            int n = System.Array.IndexOf(Content.Packs, pack);
            if (purse == null || n < 0 || packPics[n] == null) return;
            Transform pic = packPics[n], card = pic.parent;
            Pop(pic);
            purseWait = 0.62f;
            Shower("crystal", card.parent, card, pic, new Vector2(-292, -44), 8 + n * 3, 44);
        }

        /// <summary>Значки взлетают с картинки на карточке и летят по дуге к точке окна. Все места — от середины верхнего края окна.</summary>
        void Shower(string icon, Transform box, Transform card, Transform pic, Vector2 to, int count, float size)
        {
            Vector2 half = new Vector2(0, ((RectTransform)card).sizeDelta.y * 0.5f), from = ((RectTransform)card).anchoredPosition + half + ((RectTransform)pic).anchoredPosition;
            for (int i = 0; i < count; i++)
            {
                float a = i * 2.4f, r = 26 + i % 4 * 13;
                Vector2 start = from + new Vector2(Mathf.Cos(a) * r, Mathf.Sin(a) * r * 0.6f);
                var rect = Ui.Icn(icon, box, new Vector2(0.5f, 1), start, size).rectTransform;
                rect.localScale = Vector3.zero;
                flyers.Add(new Flyer { Rect = rect, From = start, Mid = start + new Vector2(Mathf.Cos(a) * 90, 70 + i % 3 * 34), To = to, In = i * 0.035f, Time = 0.62f + i % 3 * 0.05f, Turn = (i % 2 * 2 - 1) * 200, Coin = true });
            }
        }

        void TickShop(float dt, float time)
        {
            TickParades(dt);
            if (flyers.Count == 0 && twinkles.Count == 0 && purse == null) return;
            if (window == null && vipSheet == null) { flyers.Clear(); twinkles.Clear(); purse = null; popped = null; return; }

            if (purse != null)
            {
                float left = world.Crystals - purseShown;
                if (purseWait > 0) purseWait -= dt;
                else if (left != 0)
                {
                    // Доход набегает заметно, трата почти сразу
                    purseRate = Mathf.Max(purseRate, Mathf.Abs(left) / (left > 0 ? 0.8f : 0.2f));
                    purseShown = Mathf.MoveTowards(purseShown, world.Crystals, purseRate * dt);
                    purse.text = Ui.Num(Mathf.Round(purseShown));
                }
                else purseRate = 0;
                pursePop = Mathf.MoveTowards(pursePop, 0, dt * 6);
                purseGem.localScale = Vector3.one * (1 + pursePop * 0.3f);
            }

            if (popped != null)
            {
                popAt = Mathf.MoveTowards(popAt, 0, dt * 2.4f);
                float s = Mathf.Sin(popAt * Mathf.PI * 3) * popAt * 0.2f;
                popped.localScale = new Vector3(1 - s * 0.7f, 1 + s, 1);
                if (popAt <= 0) { popped.localScale = Vector3.one; popped = null; }
            }

            for (int i = 0; i < twinkles.Count; i++)
            {
                Twinkle t = twinkles[i];
                if (t.Star == null) continue;
                float k = Mathf.Repeat(time + t.At, t.Pace) / 0.7f; // вспышка короткая, между ними пауза
                t.Star.localScale = Vector3.one * (k < 1 ? Mathf.Sin(k * Mathf.PI) : 0);
                t.Star.localRotation = Quaternion.Euler(0, 0, k < 1 ? k * 50 : 0);
            }

            for (int i = flyers.Count - 1; i >= 0; i--)
            {
                Flyer f = flyers[i];
                if (f.Rect == null) { flyers.RemoveAt(i); continue; }
                if (f.In > 0) { f.In -= dt; continue; }
                f.In -= dt;
                float k = Mathf.Clamp01(-f.In / f.Time), q = f.Coin ? k * k * (3 - 2 * k) : 1 - (1 - k) * (1 - k);
                f.Rect.anchoredPosition = Vector2.Lerp(Vector2.Lerp(f.From, f.Mid, q), Vector2.Lerp(f.Mid, f.To, q), q);
                f.Rect.localScale = Vector3.one * (f.Text != null ? 1 + Mathf.Max(0, 0.25f - k) * 1.6f : f.Coin ? Mathf.Min(1, k * 6) * (1 - 0.35f * k) : 1 - k * k);
                f.Rect.localRotation = Quaternion.Euler(0, 0, f.Turn * k);
                if (f.Text != null) { Color c = f.Text.color; c.a = Mathf.Clamp01((1 - k) * 3); f.Text.color = c; }
                if (k < 1) continue;
                if (f.Coin) pursePop = 1;
                Object.Destroy(f.Rect.gameObject);
                flyers.RemoveAt(i);
            }
        }
    }
}
