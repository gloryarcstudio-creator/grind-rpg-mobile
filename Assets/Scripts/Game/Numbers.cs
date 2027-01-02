using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Цифры и надписи над полем. Следит за порядком: новые числа поднимают прежние, а не ложатся поверх,
    /// и никто не заслоняет полоску отряда. Прибавки навсегда складываются справа под ней, раны и лечение слева.
    /// </summary>
    public class Numbers
    {
        class Pop
        {
            public RectTransform Root; public Text Text; public Image Icon;
            public Vector3 World;
            public Enemy On; public DamageType Type; public bool Crit, Burn, Fresh;
            /// <summary>Число удара: взлетает над полоской врага. Beside — враг ниже отряда, и число идёт сбоку от своих. Rush — над врагом уже три новых, пора гаснуть.</summary>
            public bool Blow, Beside, Rush;
            /// <summary>Откуда взлетает, считая от точки World на экране.</summary>
            public Vector2 From;
            public float Value, Life, Max, Size, Half, Side, Climb, Up, Aside, Seen, Old;
            public Color Tint;
        }
        /// <summary>Строка под полоской отряда. Пока видна, новые прибавки складываются в неё.</summary>
        class Row
        {
            public RectTransform Root; public Text Text; public Image Icon;
            public float Value, Life, Age, Kick, Y, Half; public bool Left;
        }
        struct Block { public float X, Y, Half, Tall; }

        const int Most = 26;
        /// <summary>Размер букв, как их рисует шрифт. Надписи считались под мелкие буквы, поэтому их множитель пересчитывается.</summary>
        const int Print = 38;
        const float Small = 26f / Print, Tall = Print * 0.54f;
        /// <summary>Насколько взлетает число удара и насколько обычная надпись.</summary>
        const float BlowClimb = 88, WordClimb = 54;
        /// <summary>Удары одного вида, попавшие в одного врага почти разом, складываются в одно число.</summary>
        const float Together = 0.14f, Highest = 190;
        /// <summary>Сильные удары по одному врагу складываются дольше: отряд бьёт почти разом, и четыре золотых числа закрывали бы бой.</summary>
        const float CritTogether = 0.3f, CritCrowd = 0.5f;
        /// <summary>Сильный удар вдвое больше обычного для этого отряда пишется в полный размер, слабый заметно мельче.</summary>
        const float Heavy = 2, Light = 0.72f;
        /// <summary>Сколько золотых чисел живёт на экране разом. Лишние, самые старые, гаснут быстрее.</summary>
        const int MostGold = 2;
        /// <summary>Сколько жизни остаётся у числа, которое сменило новое: хватает, чтобы растаять, а не пропасть.</summary>
        const float Parting = 0.4f;
        /// <summary>В большой свалке числа складываются дольше и пишутся мельче: иначе за ними не видно боя. 0 — врагов мало, 1 — толпа.</summary>
        float crowd;
        /// <summary>Каким сейчас бывает обычный удар отряда.</summary>
        float usual;
        const float RowLife = 1.6f, WoundLife = 0.9f, RowStep = 30, WoundSize = 1.2f;
        /// <summary>Раны складываются не дольше этого, иначе в долгом бою число росло бы без конца.</summary>
        const float WoundSum = 1;
        static readonly Vector2 C = new Vector2(0.5f, 0.5f);

        readonly Bars bars;
        readonly Transform high, near;
        readonly List<Pop> live = new List<Pop>();
        readonly Stack<Pop> free = new Stack<Pop>();
        readonly Row[] gains = new Row[System.Enum.GetValues(typeof(Stat)).Length];
        readonly Row wound, cure;
        readonly List<Row> right = new List<Row>(), left = new List<Row>();
        readonly List<Block> taken = new List<Block>();

        /// <summary>high — слой чисел над врагами, near — слой у полоски отряда, он выше.</summary>
        public Numbers(Bars bars, Transform high, Transform near)
        {
            this.bars = bars; this.high = high; this.near = near;
            for (int i = 0; i < Most; i++) free.Push(NewPop());
            for (int i = 0; i < gains.Length; i++) { gains[i] = NewRow(false); gains[i].Icon.sprite = Ui.Icon(Ui.StatIcon((Stat)i)); gains[i].Text.color = Ui.Green; }
            wound = NewRow(true); wound.Text.color = MeshKit.Hex(0xFF6B70);
            cure = NewRow(true); cure.Text.color = Ui.Green; cure.Icon.sprite = Ui.Icon("regen");
        }

        Pop NewPop()
        {
            var p = new Pop { Root = Ui.Node("pop", high, Vector2.zero, Vector2.zero, new Vector2(280, 50)) };
            p.Icon = Ui.Icn("melee", p.Root, C, Vector2.zero, Print);
            p.Text = Ui.Label("", p.Root, C, Vector2.zero, new Vector2(320, 50), Print, Color.white, TextAnchor.MiddleLeft);
            p.Root.gameObject.SetActive(false);
            return p;
        }

        Row NewRow(bool onLeft)
        {
            var r = new Row { Left = onLeft, Root = Ui.Node("row", near, Vector2.zero, Vector2.zero, new Vector2(200, 30)) };
            r.Icon = Ui.Icn("heart", r.Root, C, new Vector2(onLeft ? -14 : 14, 0), 28);
            r.Text = Ui.Label("", r.Root, C, new Vector2(onLeft ? -131 : 131, 0), new Vector2(200, 30), 25, Color.white, onLeft ? TextAnchor.MiddleRight : TextAnchor.MiddleLeft);
            r.Root.gameObject.SetActive(false);
            return r;
        }

        // ---------- Числа над врагами ----------
        /// <summary>Цвет знака оружия: удар в слабое место и удар, который враг почти не чувствует.</summary>
        static readonly Color Strong = MeshKit.Hex(0x6BF053), Feeble = MeshKit.Hex(0xFFB93D), Dull = MeshKit.Hex(0xC9CED6);

        /// <summary>
        /// away — с какой стороны от отряда стоит враг: число уходит туда же, прочь от своих.
        /// edge — во сколько раз этот вид удара сильнее обычного против такого врага.
        /// </summary>
        public void Damage(Enemy e, Vector3 at, float away, float value, DamageType type, bool crit, float edge)
        {
            if (!crit && bars.Slim(e)) return; // в свалке обычные числа только у того, кого бьёт ведущий: у остальных хватает белого куска на полоске
            Pop p = Same(e, type, crit, false);
            if (p == null && !crit && crowd > 0.5f) p = Any(e); // одному врагу хватит одного обычного числа
            usual = usual <= 0 ? value : Mathf.Lerp(usual, value, 0.06f);
            if (p != null)
            {
                p.Value += value;
                if (crit) { p.Size = Mathf.Max(p.Size, Gold(p.Value)); p.Life = Mathf.Max(p.Life, p.Max * 0.75f); }
                Write(p, Ui.Num(p.Value), true);
                return;
            }
            float side = Mathf.Abs(away) < 0.35f ? (Random.value < 0.5f ? -1 : 1) : Mathf.Sign(away);
            Yield(e, crit);
            if (crit)
            {
                int gold = 0;
                for (int i = live.Count - 1; i >= 0; i--) if (live[i].Crit && ++gold >= MostGold) live[i].Rush = true;
            }
            p = Take(at, crit ? 0.95f : 0.75f, crit ? Gold(value) : Mathf.Lerp(1, 0.7f, crowd));
            p.On = e; p.Type = type; p.Crit = crit; p.Value = value; p.Side = side; p.Blow = true;
            p.Climb = Mathf.Lerp(BlowClimb, 50, crowd);
            Vector2 roof;
            p.From = bars.Roof(e, out roof) ? roof - bars.ToUi(at) : new Vector2(side * (30 + Random.value * 30), 24); // у хозяина полоса наверху экрана: числа расходятся в обе стороны от него
            p.Icon.sprite = Ui.Icon(crit ? "crit" : Ui.BlowIcon(type));
            if (!crit && edge > 1) { p.Tint = Strong; p.Size *= 1.1f; }
            else if (!crit && edge < 1) { p.Tint = Feeble; p.Size *= 0.88f; }
            p.Text.color = crit ? Ui.Gold : edge < 1 ? Dull : Color.white;
            Write(p, Ui.Num(value), true);
        }

        /// <summary>
        /// Новое число сменяет прежнее такое же, как в роликах: над врагом одно обычное и одно золотое, а не столбик.
        /// У хозяина места больше, и обычных там два: видно, чьё оружие его берёт.
        /// </summary>
        void Yield(Enemy e, bool crit)
        {
            int keep = !crit && e.Def.Boss ? 1 : 0;
            for (int i = live.Count - 1; i >= 0; i--)
            {
                Pop p = live[i];
                if (!p.Blow || p.On != e || p.Crit != crit || keep-- > 0) continue;
                p.Rush = true; p.Life = Mathf.Min(p.Life, p.Max * Parting);
            }
        }

        /// <summary>Размер золотого числа: по нему видно, чей удар был главным.</summary>
        float Gold(float value) { return 1.3f * Mathf.Lerp(1, 0.7f, crowd) * Mathf.Lerp(Light, 1, (value / Mathf.Max(1, usual) - 0.5f) / (Heavy - 0.5f)); }

        /// <summary>Огонь жжёт понемногу и часто: пока число видно, урон складывается в нём.</summary>
        public void Burn(Enemy e, Vector3 at, float value)
        {
            if (crowd > 0.5f) return; // огонь и так виден на самом враге
            Pop p = Same(e, DamageType.Magic, false, true);
            if (p != null) { p.Value += value; p.Life = Mathf.Max(p.Life, p.Max * 0.6f); Write(p, Ui.Num(p.Value), false); return; }
            p = Take(at, 0.6f, 0.68f * Small);
            p.On = e; p.Type = DamageType.Magic; p.Burn = true; p.Value = value;
            p.Text.color = new Color(1f, 0.6f, 0.2f, 1f);
            Write(p, Ui.Num(value), false);
        }

        public void Say(Vector3 at, string text, Color color, string icon, float size, float life)
        {
            Pop p = Take(at, life, size * Small);
            if (icon != null) p.Icon.sprite = Ui.Icon(icon);
            p.Text.color = color;
            Write(p, text, icon != null);
        }

        Pop Same(Enemy e, DamageType type, bool crit, bool burn)
        {
            for (int i = live.Count - 1; i >= 0; i--)
            {
                Pop p = live[i];
                if (p.On == e && !p.Rush && p.Type == type && p.Crit == crit && p.Burn == burn && (burn || p.Old < (crit ? Mathf.Lerp(CritTogether, CritCrowd, crowd) : Mathf.Lerp(Together, 0.34f, crowd)))) return p;
            }
            return null;
        }

        /// <summary>Свежее обычное число над этим врагом, каким бы оружием его ни ударили.</summary>
        Pop Any(Enemy e)
        {
            for (int i = live.Count - 1; i >= 0; i--) if (live[i].On == e && !live[i].Rush && !live[i].Burn && !live[i].Crit && live[i].Max - live[i].Life < 0.34f) return live[i];
            return null;
        }

        Pop Take(Vector3 at, float life, float size)
        {
            Pop p;
            if (free.Count > 0) p = free.Pop();
            else { p = live[0]; live.RemoveAt(0); }
            p.World = at; p.Life = p.Max = life; p.Size = size; p.Old = 0;
            p.On = null; p.Burn = p.Crit = p.Blow = p.Beside = p.Rush = false; p.Side = 0; p.From = Vector2.zero; p.Climb = WordClimb; p.Fresh = true; p.Tint = Color.white;
            p.Root.gameObject.SetActive(true);
            p.Root.SetAsLastSibling();
            live.Add(p);
            return p;
        }

        /// <summary>Значок и текст вместе стоят по центру.</summary>
        static void Write(Pop p, string text, bool icon)
        {
            float wide = Ui.Wide(text, Print), all = wide + (icon ? Print + 5 : 0);
            p.Text.text = text;
            p.Half = all * 0.5f;
            p.Icon.gameObject.SetActive(icon);
            p.Icon.rectTransform.anchoredPosition = new Vector2(Print * 0.5f - p.Half, 0);
            p.Text.rectTransform.anchoredPosition = new Vector2(p.Half - wide + 160, 0);
        }

        // ---------- Строки у полоски отряда ----------
        /// <summary>Прибавка навсегда.</summary>
        public void Gain(Stat stat, float value)
        {
            Row r = gains[(int)stat];
            Add(r, value, RowLife);
            Set(r, Ui.Amount(stat, r.Value), true);
        }

        /// <summary>Отряд ранен. shield — значок брони, которая сняла часть удара.</summary>
        public void Hurt(float value, string shield)
        {
            Add(wound, value, WoundLife);
            if (shield != null) wound.Icon.sprite = Ui.Icon(shield);
            Set(wound, "-" + Ui.Num(wound.Value), shield != null);
        }

        public void Cure(float value)
        {
            Add(cure, value, WoundLife);
            Set(cure, "+" + Ui.Num(cure.Value), true);
        }

        void Add(Row r, float value, float life)
        {
            var list = r.Left ? left : right;
            if (r.Life <= 0)
            {
                r.Value = r.Age = 0; r.Y = RowStep * list.Count;
                list.Add(r);
                r.Root.gameObject.SetActive(true);
            }
            if (r.Left && r.Age > WoundSum) r.Value = r.Age = 0;
            r.Value += value; r.Life = life; r.Kick = 1;
        }

        static void Set(Row r, string text, bool icon)
        {
            r.Text.text = text;
            r.Icon.gameObject.SetActive(icon);
            float shift = icon ? 31 : 2;
            r.Text.rectTransform.anchoredPosition = new Vector2(r.Left ? -shift - 100 : shift + 100, 0);
            r.Half = (Ui.Wide(text, 25) + shift) * (r.Left ? WoundSize : 1) * 0.5f;
        }

        /// <summary>Сколько строк справа и слева под полоской отряда и как далеко они тянутся.</summary>
        public int Right { get { return right.Count; } }
        public int Left { get { return left.Count; } }
        /// <summary>На сколько строки отстоят от середины ведущего: ближе они ложились ему на плечи.</summary>
        public const float Near = 46;
        public float Reach(bool onLeft)
        {
            float far = 0;
            foreach (var r in onLeft ? left : right) far = Mathf.Max(far, Near + r.Half * 2);
            return far;
        }

        /// <summary>На этом месте сейчас летит число или стоит строка прибавки.</summary>
        public bool Over(float x0, float y0, float x1, float y1)
        {
            foreach (var b in taken) if (x0 < b.X + b.Half && x1 > b.X - b.Half && y0 < b.Y + b.Tall && y1 > b.Y - b.Tall) return true;
            return false;
        }

        /// <summary>На сколько строки справа и слева придвинуты к отряду, чтобы не уйти под кнопку у края экрана.</summary>
        public float SlideRight, SlideLeft;
        const float SlideMost = 100;

        float Slide(bool onLeft, Vector2 own, float now, float dt)
        {
            int rows = onLeft ? left.Count : right.Count;
            float to = 0, reach = Reach(onLeft), top = own.y - 17, x0 = onLeft ? own.x - reach : own.x + Near - 2, x1 = onLeft ? own.x - Near + 2 : own.x + reach;
            if (rows > 0 && bars.Taken.Aside(x0, top - rows * RowStep, x1, top, bars.Wide, SlideMost, out to) && (onLeft ? to < 0 : to > 0)) to = 0; // от отряда не отходят
            return Mathf.MoveTowards(now, to, dt * 420);
        }

        /// <summary>own — где сейчас полоска отряда, crown — место над макушкой ведущего, others — сколько над полем полосок врагов, foes — сколько врагов дерётся.</summary>
        public void Tick(float dt, Vector2 own, Vector2 crown, int others, int foes)
        {
            crowd = Mathf.MoveTowards(crowd, Mathf.Clamp01((foes - 3) / 3f), dt * 2);
            taken.Clear();
            taken.Add(new Block { X = own.x, Y = own.y, Half = 72 * Bars.OwnSize, Tall = 16 * Bars.OwnSize });
            SlideRight = Slide(false, own, SlideRight, dt);
            SlideLeft = Slide(true, own, SlideLeft, dt);
            Rows(right, dt, own + new Vector2(Near + SlideRight, -35));
            Rows(left, dt, own + new Vector2(-Near + SlideLeft, -35));

            for (int i = 0; i < others; i++)
            {
                Block b;
                bars.Room(i, out b.X, out b.Y, out b.Half, out b.Tall);
                taken.Add(b);
            }

            // От новых к старым: новое число стоит, где появилось, прежнее уступает ему место
            int solid = taken.Count;
            for (int i = live.Count - 1; i >= 0; i--)
            {
                Pop p = live[i];
                p.Old += dt;
                p.Life -= dt * (p.Rush ? 2.5f : 1);
                if (p.Life <= 0) { p.Root.gameObject.SetActive(false); p.On = null; live.RemoveAt(i); free.Push(p); continue; }
                float k = 1 - p.Life / p.Max, half = p.Half * p.Size + 3, tall = Tall * p.Size;
                Vector2 at = bars.ToUi(p.World) + p.From;
                if (p.Blow) at.y += tall + 2;
                // Враг ниже отряда: число взлетело бы прямо по своим и по их полоске, поэтому идёт сбоку, с той стороны, где враг
                float reach = half + Mathf.Max(74 * Bars.OwnSize, Reach(p.Side < 0) + 4);
                bool below = at.y < crown.y + 16 * Bars.OwnSize + tall && at.y + p.Climb > crown.y - 150 && Mathf.Abs(at.x - own.x) < reach;
                if (p.Fresh) p.Beside = p.Blow && below;
                float aside = 0;
                if (p.Beside || !p.Blow && Mathf.Abs(at.x - own.x) < half + 74 * Bars.OwnSize && at.y < own.y + 18 * Bars.OwnSize + tall && at.y > own.y - 40)
                {
                    float side = p.Side != 0 ? p.Side : at.x < own.x ? -1 : 1;
                    if (Mathf.Abs(at.x - own.x) < reach || (at.x - own.x) * side < 0) aside = own.x + side * reach - at.x;
                }
                // Под кнопкой числа не прочесть: удар отступает от неё вбок, остальные надписи гаснут. У края экрана все отходят внутрь
                float wide = bars.Wide, shift = 0;
                bool clear = true;
                if (at.x > -40 && at.x < wide + 40)
                {
                    float x = at.x + aside;
                    if (p.Blow) clear = bars.Taken.Aside(x - half, at.y - tall, x + half, at.y + tall, wide, 210, out shift);
                    if (!p.Blow || !clear) shift = Mathf.Clamp(x, half + 4, wide - half - 4) - x;
                }
                p.Aside = p.Fresh ? aside + shift : Mathf.MoveTowards(p.Aside, aside + shift, dt * 420);
                at.x += p.Aside;
                // Над числом чужая полоска: оно взлетает только до неё. Полоска уже на его месте: встаёт над ней
                float climb = p.Climb, up = 0;
                if (p.Blow)
                    for (int j = 0; j < solid; j++)
                    {
                        Block b = taken[j];
                        float gap = b.Y - b.Tall - tall - at.y;
                        if (gap >= 0 && Mathf.Abs(at.x - b.X) < half + b.Half) climb = Mathf.Min(climb, gap);
                    }
                float rise = climb * (1 - k) * (1 - k);
                at.y += climb * (1 - (1 - k) * (1 - k));
                for (int pass = 0; pass < 3; pass++)
                    foreach (var b in taken)
                        if (Mathf.Abs(at.x - b.X) < half + b.Half && at.y + up - b.Y < tall + b.Tall && b.Y - at.y - (p.Blow ? up : Mathf.Max(up, rise)) < tall + b.Tall) up = b.Y + b.Tall + tall + 0.5f - at.y;
                bool full = up > Highest; // над врагом целая башня из полосок: лучше без числа, чем число поверх них
                up = Mathf.Min(up, Highest);
                p.Up = p.Fresh ? up : Mathf.MoveTowards(p.Up, up, dt * (p.Blow ? 760 : 420));
                at.y += p.Up;
                float seen = full || bars.Taken.Covers(at.x - half, at.y - tall, at.x + half, at.y + tall) ? 0 : 1;
                p.Seen = p.Fresh ? seen : Mathf.MoveTowards(p.Seen, seen, dt * 8);
                p.Fresh = false;
                if (!full) taken.Add(new Block { X = at.x, Y = at.y, Half = half, Tall = tall });
                p.Root.anchoredPosition = at;
                // Удар виден с первого же кадра крупно и сразу садится в свой размер, надпись вырастает
                float grow = p.Blow ? Mathf.Lerp(1.4f, 1, Mathf.Clamp01(k / 0.16f)) : k < 0.15f ? Mathf.Lerp(0.5f, 1.25f, k / 0.15f) : Mathf.Lerp(1.25f, 1f, Mathf.Clamp01((k - 0.15f) * 6));
                p.Root.localScale = Vector3.one * (p.Size * grow);
                float a = Mathf.Clamp01((1 - k) * (p.Blow ? 2.4f : 3)) * p.Seen;
                Color c = p.Text.color; c.a = a; p.Text.color = c;
                p.Tint.a = a; p.Icon.color = p.Tint;
            }
        }

        void Rows(List<Row> list, float dt, Vector2 from)
        {
            for (int i = 0; i < list.Count; i++)
            {
                Row r = list[i];
                r.Life -= dt;
                r.Age += dt;
                if (r.Life <= 0) { r.Root.gameObject.SetActive(false); list.RemoveAt(i--); continue; }
                r.Kick = Mathf.Max(0, r.Kick - dt * (r.Left ? 5 : 3));
                r.Y = Mathf.MoveTowards(r.Y, i * RowStep, dt * 220);
                Vector2 at = from - new Vector2(0, r.Y);
                r.Root.anchoredPosition = at;
                r.Root.localScale = Vector3.one * (r.Left ? WoundSize * (1 + Mathf.Sin(r.Kick * Mathf.PI) * 0.22f) : 1.12f + r.Kick * r.Kick * 0.9f); // прибавка навсегда появляется крупно
                float a = Mathf.Clamp01(r.Life * 4);
                Color c = r.Text.color; c.a = a; r.Text.color = c;
                r.Icon.color = new Color(1, 1, 1, a);
                taken.Add(new Block { X = at.x + (r.Left ? -r.Half : r.Half), Y = at.y, Half = r.Half + 4, Tall = 14 });
            }
        }
    }
}
