using System;
using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Имена на большой карте. Каждое пробует места вокруг своей метки и занимает самое свободное, сначала важные.
    /// Кружки стай потом расходятся, чтобы не лечь на слово, а имена местностей достаются тому, что осталось.
    /// </summary>
    public partial class Hud
    {
        class Sign
        {
            public string Text;
            public Color Tone;
            /// <summary>Очередь: очаг, босс, башня, лагерь, местность.</summary>
            public int Rank;
            /// <summary>Чья это метка. У местности метки нет, есть только точка.</summary>
            public Pin Of;
            /// <summary>Точка, к которой имя относится, и где оно встало, в единицах листа.</summary>
            public Vector2 Home, Spot;
            /// <summary>Половина ширины слова.</summary>
            public float Wide;
            public Func<Card> Make;
        }

        const int SignSize = 21, SignRounds = 3;
        /// <summary>Половина высоты имени и сколько места ему нужно по вертикали рядом с другим именем.</summary>
        const float SignHalf = 12, SignRow = 25;
        /// <summary>Слово на слове хуже, чем слово на значке.</summary>
        const float SignOnSign = 6;
        /// <summary>Имя местности, закрытое сильнее этого, лучше не писать: его скажет карточка.</summary>
        const float SignLost = 0.25f;
        /// <summary>Сколько мест вокруг своей точки пробует название местности: семь в ряд, девять рядов.</summary>
        const int SpotRow = 7, SpotLines = 9;

        readonly List<Sign> signs = new List<Sign>();

        /// <summary>Подписывает метку. Где встанет слово, решится, когда на листе будут все значки.</summary>
        void Under(Pin p, string text, Color tone, int rank)
        {
            p.Rooted = true;
            signs.Add(new Sign { Text = text, Tone = tone, Rank = rank, Of = p, Wide = Ui.Wide(text, SignSize) * 0.5f, Make = p.Make });
        }

        /// <summary>Расставляет имена меток. from — с какой метки начинаются значки.</summary>
        void Names(int from)
        {
            foreach (var s in signs) s.Home = s.Spot = Lifted(s.Of);
            signs.Sort((a, b) => a.Rank != b.Rank ? a.Rank.CompareTo(b.Rank) : a.Home.y.CompareTo(b.Home.y));
            Settle(0, from);
        }

        /// <summary>Добавляет имена местностей. Что там дают, видно по кружкам стай.</summary>
        void Places(int from)
        {
            int first = signs.Count;
            foreach (var place in world.Map.Places)
            {
                Place p = place;
                if (!Map.Atlas.Seen(p.Def.At) || BossAt(p) != null || world.Map.Dens.Exists(d => d.Def.Name == p.Def.Name)) continue; // у лагеря своя метка
                var at = new Vector2(p.Def.At.x, p.Def.At.y) * Metre;
                signs.Add(new Sign { Text = p.Def.Name, Tone = Color.white, Rank = 4, Wide = Ui.Wide(p.Def.Name, SignSize) * 0.5f, Home = at, Spot = at, Make = () => PlaceCard(p) });
            }
            Settle(first, from);
            for (int i = signs.Count - 1; i >= first; i--)
            {
                Sign s = signs[i];
                if (Crowd(s, s.Spot, Within(s, from), signs.Count) > s.Wide * 2 * SignHalf * 2 * SignLost) signs.RemoveAt(i);
            }
        }

        /// <summary>Пишет все имена. Они лежат поверх значков: значок узнаётся и прикрытый, а слово нет.</summary>
        void Write()
        {
            foreach (var s in signs)
            {
                Pin pin = Put(new V2(s.Spot.x, s.Spot.y) * (1 / Metre), 22, 0, s.Make, sheetNames);
                pin.Half = SignHalf;
                pin.Broad = s.Wide - SignHalf;
                pin.Of = s.Of;
                Ui.Pic("plaque", pin.Look, C, Vector2.zero, new Vector2(s.Wide * 2 + 44, 40), Color.white, 2f); // тёмная дымка под словом: оно читается и на снегу, и на облаках
                Ui.Label(s.Text, pin.Look, C, Vector2.zero, new Vector2(s.Wide * 2 + 60, 28), SignSize, s.Tone);
            }
        }

        /// <summary>Имена выбирают места по очереди, а потом ещё раз: теперь каждое видит, где встали остальные.</summary>
        void Settle(int first, int from)
        {
            var near = new List<Pin>[signs.Count];
            for (int i = first; i < signs.Count; i++) near[i] = Within(signs[i], from);
            for (int round = 0; round < SignRounds; round++)
                for (int i = first; i < signs.Count; i++)
                {
                    Sign s = signs[i];
                    float least = 1e9f;
                    Vector2 best = s.Spot;
                    int tries = s.Of != null ? Sides : SpotRow * SpotLines;
                    for (int n = 0; n < tries && least > 0; n++)
                    {
                        Vector2 spot = s.Home + (s.Of != null ? Beside(s, n) : Around(n));
                        // Своё место лучше чужого: чем дальше имя ушло, тем труднее понять, о чём оно
                        float cost = (spot - s.Home - (s.Of != null ? Beside(s, 0) : Vector2.zero)).magnitude * 1.5f + Beyond(spot.x, s.Wide);
                        if (cost < least) cost += Crowd(s, spot, near[i], round == 0 ? i : signs.Count);
                        if (cost >= least) continue;
                        least = cost;
                        best = spot;
                    }
                    s.Spot = best;
                }
        }

        /// <summary>Какие значки имя может задеть, где бы оно ни встало.</summary>
        List<Pin> Within(Sign s, int from)
        {
            var near = new List<Pin>();
            for (int i = from; i < pins.Count; i++)
            {
                Pin o = pins[i];
                if (o == s.Of) continue;
                Vector2 d = Lifted(o) - s.Home;
                if (Mathf.Abs(d.x) < s.Wide * 2 + 110 + o.Half + o.Broad && Mathf.Abs(d.y) < 90 + o.Half) near.Add(o);
            }
            return near;
        }

        /// <summary>Сколько значков и слов закроет имя на этом месте. before — сколько первых имён уже стоят.</summary>
        float Crowd(Sign s, Vector2 spot, List<Pin> near, int before)
        {
            float over = 0;
            foreach (var o in near) over += Over(Lifted(o) - spot, s.Wide + o.Half + o.Broad, SignHalf + o.Half);
            for (int i = 0; i < before; i++) if (signs[i] != s) over += Over(signs[i].Spot - spot, s.Wide + signs[i].Wide + 6, SignRow) * SignOnSign;
            return over;
        }

        const int Sides = 18;

        /// <summary>Места вокруг значка: под ним, над ним, со сдвигом вбок и сбоку.</summary>
        static Vector2 Beside(Sign s, int n)
        {
            float drop = s.Of.Size * 0.5f + SignHalf, side = s.Of.Half + s.Wide + 5;
            if (n < 14) return new Vector2((n / 2 + 1) / 2 * (n / 2 % 2 == 0 ? 26 : -26), n % 2 == 0 ? -drop : drop);
            return new Vector2(n % 2 == 0 ? side : -side, n < 16 ? 0 : -14);
        }

        /// <summary>Места вокруг точки: сначала сама точка, потом всё дальше вверх, вниз и в стороны.</summary>
        static Vector2 Around(int n)
        {
            int col = n % SpotRow, row = n / SpotRow;
            return new Vector2((col + 1) / 2 * (col % 2 == 0 ? 30 : -30), (row + 1) / 2 * (row % 2 == 0 ? -17 : 17));
        }

        static Vector2 Lifted(Pin p) { return new Vector2(p.At.x * Metre, p.At.y * Metre + p.Lift); }

        /// <summary>Штраф имени, которое вылезает за край листа: x — его середина, half — половина ширины.</summary>
        static float Beyond(float x, float half) { return Mathf.Max(0, Mathf.Abs(x) + half + 6 - SheetWide * 0.5f) * 60; }

        /// <summary>Насколько перекрылись два прямоугольника: d — между серединами, wide и tall — сумма полуширин и полувысот.</summary>
        static float Over(Vector2 d, float wide, float tall) { return Mathf.Max(0, wide - Mathf.Abs(d.x)) * Mathf.Max(0, tall - Mathf.Abs(d.y)); }

        /// <summary>Куда кружку сойти со слова. d — от середины слова до середины кружка, wide — половина слова, round — радиус кружка.</summary>
        static Vector2 Off(Vector2 d, float wide, float round)
        {
            float x = Mathf.Clamp(d.x, -wide, wide), y = Mathf.Clamp(d.y, -SignHalf, SignHalf);
            var away = new Vector2(d.x - x, d.y - y);
            float far = away.magnitude;
            if (far >= round) return Vector2.zero;
            if (far > 0.5f) return away * ((round - far) / far);
            return new Vector2(0, d.y >= 0 ? SignHalf + round - d.y : -SignHalf - round - d.y);
        }
    }
}
