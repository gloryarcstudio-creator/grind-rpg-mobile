using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Заказы посёлка. У доски открывается окно с тремя листками, а пока отряд ходит по этой земле, справа видно,
    /// сколько осталось. Нажатие на листок или на табличку ведёт к ближайшему зверю, и так до конца заказа.
    /// </summary>
    public partial class Hud
    {
        class OrderChip
        {
            public Button Root;
            public Image Rim, Face, Done;
            public Text Count;
            public float Size, Gone;
            public int Land = -1, Told = -1;
            public bool Paid;
        }

        static readonly Color Paper = MeshKit.Hex(0xEADCB4), PaperDark = MeshKit.Hex(0xD6C08C), PaperInk = MeshKit.Hex(0x3A2A1E), Seal = MeshKit.Hex(0xB8322A), Planks = MeshKit.Hex(0x6B4830), Gap = MeshKit.Hex(0x4A3020);
        const float OrderChipAt = -254, OrderChipStep = 58;

        readonly OrderChip[] orderChips = new OrderChip[Content.BoardSlots];
        int chase = -1;
        Enemy chased;

        void BuildOrders()
        {
            for (int i = 0; i < orderChips.Length; i++)
            {
                int slot = i;
                var c = orderChips[i] = new OrderChip();
                c.Root = Ui.Btn("order " + i, safe, new Vector2(1, 1), Vector2.zero, new Vector2(124, 50), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.88f), () => { Click(); Chase(c.Land, slot, chase == c.Land * Content.BoardSlots + slot); });
                Transform t = c.Root.targetGraphic.transform;
                c.Rim = Ui.Pic("panel", t, new Vector2(0, 0.5f), new Vector2(27, 0), new Vector2(48, 48), Ui.Gold, 3f);
                Ui.Pic("panel", t, new Vector2(0, 0.5f), new Vector2(27, 0), new Vector2(42, 42), i == Content.BeastSlot ? Seal : PaperDark, 3.4f);
                c.Face = Ui.Icn("board", t, new Vector2(0, 0.5f), new Vector2(27, 0), 42);
                c.Count = Ui.Label("", t, C, new Vector2(24, 0), new Vector2(76, 36), 21, Color.white);
                c.Done = Ui.Icn("check", t, C, new Vector2(24, 0), 34);
                c.Done.color = Ui.Green;
                c.Root.gameObject.SetActive(false);
            }
        }

        void TickOrders(float dt)
        {
            Follow();
            int land = Core.Map.ZoneOf(world.Pos);
            bool all = !Scene && !world.InTower && !world.Dead && !world.IsTitan && !DuelShown && !TitleShown && land >= 0 && land < Content.Hamlets.Length && world.BoardRead(land);
            float y = OrderChipAt;
            for (int i = 0; i < orderChips.Length; i++)
            {
                OrderChip c = orderChips[i];
                bool paid = all && world.OrderPaid(land, i);
                if (all && c.Land != land) { c.Land = land; c.Told = -1; c.Gone = 0; c.Paid = paid; }
                if (paid && !c.Paid) c.Gone = 2.2f; // только что выполнен: галочка, потом табличка уходит
                if (all) c.Paid = paid;
                c.Gone -= dt;
                c.Size = Mathf.MoveTowards(c.Size, all && (!paid || c.Gone > 0) ? 1 : 0, dt * 5);
                if (c.Root.gameObject.activeSelf != c.Size > 0) c.Root.gameObject.SetActive(c.Size > 0);
                if (c.Size <= 0) continue;
                ((RectTransform)c.Root.transform).anchoredPosition = new Vector2(-68, y);
                c.Root.transform.localScale = Vector3.one * c.Size;
                y -= OrderChipStep * c.Size;
                if (!all) continue;
                Order o = world.OrderAt(land, i);
                bool led = chase == land * Content.BoardSlots + i;
                if (c.Rim.enabled != led) c.Rim.enabled = led;
                Enemy beast = o.Beast ? world.BeastOf(land) : null;
                // У разыскиваемого вместо счёта расстояние до него
                int now = paid ? -2 : !o.Beast ? world.OrderWon(land, i) : beast == null ? -3 : beast.Alive ? Mathf.RoundToInt(V2.Dist(beast.Pos, world.Pos)) : -4 - Mathf.CeilToInt(beast.RespawnLeft);
                if (now == c.Told) continue;
                if (c.Told == -1) c.Face.sprite = Ui.Icon("who_" + o.Prey.Id);
                c.Told = now;
                c.Done.gameObject.SetActive(paid);
                c.Count.text = paid ? "" : !o.Beast ? now + "/" + o.Need : beast == null ? Lang.T("завтра") : beast.Alive ? now + Lang.T(" м") : Ui.Clock(beast.RespawnLeft);
            }
        }

        /// <summary>Ведёт к зверю из заказа. Повторное нажатие отменяет.</summary>
        void Chase(int land, int slot, bool stop)
        {
            chase = -1;
            if (chased != null && Seek == chased) Seek = null;
            chased = null;
            if (stop) return;
            Order o = world.OrderAt(land, slot);
            Enemy prey = world.OrderPrey(land, slot);
            if (prey == null || !prey.Alive)
            {
                if (OnSound != null) OnSound("no");
                Toast("clock", o.Beast ? o.Name : o.Prey.Name, prey == null ? Lang.T("Вернётся завтра") : Lang.T("Вернётся через ") + Ui.Clock(prey.RespawnLeft));
                return;
            }
            chase = land * Content.BoardSlots + slot;
            Flag = null;
            Seek = chased = prey;
        }

        /// <summary>Зверь побеждён, а заказ ещё нет: дорожка ведёт к следующему.</summary>
        void Follow()
        {
            if (chase < 0) return;
            int land = chase / Content.BoardSlots, slot = chase % Content.BoardSlots;
            if (Flag.HasValue || Seek != null && Seek != chased || world.OrderPaid(land, slot)) { if (Seek == chased) Seek = null; chase = -1; chased = null; return; }
            if (chased != null && chased.Alive && Seek == chased) return;
            Enemy next = world.OrderPrey(land, slot);
            chased = next != null && next.Alive ? next : null;
            Seek = chased;
        }

        // ---------- Окно доски ----------
        public void OpenBoard(int land)
        {
            Transform box = Open(Content.Hamlets[land].Name, 776, "board");
            Opened = "board";
            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0);
            Transform wood = Ui.Pic("panel", box, top, new Vector2(0, -352), new Vector2(640, 540), Planks, 2f).transform;
            for (int i = 1; i < 5; i++) Ui.Pic("panel", wood, top, new Vector2(0, -108 * i), new Vector2(632, 5), Gap, 12f);
            for (int side = -1; side <= 1; side += 2) for (int i = 0; i < 5; i++) Ui.Pic("circle", wood, top, new Vector2(side * 306, -54 - 108 * i), new Vector2(12, 12), Gap);
            for (int i = 0; i < Content.BoardSlots; i++) Sheet(wood, land, i);

            Transform thanks = Ui.Pic("panel", box, low, new Vector2(0, 104), new Vector2(628, 62), Ui.Card, 2f).transform;
            bool clean = world.OrdersLeft(land) == 0;
            Ui.Icn("tent", thanks, new Vector2(0, 0.5f), new Vector2(38, 1), 50);
            Ui.Label(clean ? Lang.T("Посёлок отблагодарил отряд") : Lang.T("За все три листка: двойных побед +") + Content.BoardRest, thanks, C, new Vector2(-8, 0), new Vector2(436, 44), 21, clean ? Ui.Cream : Ui.Gold, TextAnchor.MiddleLeft);
            Ui.Label(Content.BoardSlots - world.OrdersLeft(land) + "/" + Content.BoardSlots, thanks, new Vector2(1, 0.5f), new Vector2(-46, 0), new Vector2(76, 44), 27, clean ? Ui.Green : Color.white);
            Text day = Ui.Label("", box, low, new Vector2(0, 42), new Vector2(620, 34), 19, Ui.Cream, TextAnchor.MiddleCenter, false);
            refreshWindow = () => day.text = Lang.T("Новые листки через ") + Hours(DayLeft);
            refreshWindow();
        }

        /// <summary>Листок: кого искать, сколько уже сделано и что за это дадут.</summary>
        void Sheet(Transform wood, int land, int slot)
        {
            Order o = world.OrderAt(land, slot);
            bool paid = world.OrderPaid(land, slot);
            RectTransform page = Ui.Pic("panel", wood, C, new Vector2((slot - 1) * 206, slot == 1 ? -5 : 3), new Vector2(198, 502), paid ? Color.Lerp(Paper, PaperDark, 0.6f) : Paper, 4f).rectTransform;
            page.localRotation = Quaternion.Euler(0, 0, slot == 0 ? 1.1f : slot == 1 ? -0.7f : 0.9f);
            Vector2 top = new Vector2(0.5f, 1);
            Ui.Label(o.Beast ? Lang.T("РОЗЫСК") : Lang.T("ОХОТА"), page, top, new Vector2(0, -42), new Vector2(190, 38), o.Beast ? 30 : 26, o.Beast ? Seal : PaperInk, TextAnchor.MiddleCenter, false);
            Ui.Pic("circle", page, top, new Vector2(0, -13), new Vector2(20, 20), Ui.Ink);
            Ui.Pic("circle", page, top, new Vector2(-1, -12), new Vector2(14, 14), o.Beast ? Ui.Red : Ui.Grey);
            Transform photo = Ui.Pic("panel", page, top, new Vector2(0, -138), new Vector2(168, 146), o.Beast ? Seal : PaperInk, 3f).transform;
            Transform back = Ui.Pic("panel", photo, C, Vector2.zero, new Vector2(158, 136), o.Beast ? MeshKit.Hex(0xE0B27A) : PaperDark, 3.2f).transform;
            Image face = Ui.Icn("who_" + o.Prey.Id, back, C, Vector2.zero, 130);
            if (paid) face.color = new Color(1, 1, 1, 0.55f);
            string name = o.Beast ? o.Name : o.Prey.Name;
            Ui.Tiny(Ui.Label(name, page, top, new Vector2(0, -232), new Vector2(194, 34), 24, PaperInk, TextAnchor.MiddleCenter, false), Mathf.Min(24, Mathf.FloorToInt(306f / name.Length)));
            string sub = o.Beast ? o.Prey.Name : Lang.T("Победить: ") + o.Need;
            Ui.Tiny(Ui.Label(sub, page, top, new Vector2(0, -258), new Vector2(194, 28), 21, PaperInk, TextAnchor.MiddleCenter, false), Mathf.Min(21, Mathf.FloorToInt(306f / sub.Length)));
            if (o.Beast) Ui.Label(Lang.T("Втрое крепче, бьёт больнее"), page, top, new Vector2(0, -295), new Vector2(190, 50), 21, Seal, TextAnchor.MiddleCenter, false);
            else
            {
                float k = Mathf.Clamp01(world.OrderWon(land, slot) / (float)o.Need);
                Ui.Pic("panel", page, top, new Vector2(0, -293), new Vector2(168, 28), PaperInk, 3.6f);
                if (k > 0.04f)
                {
                    RectTransform fill = Ui.Pic("panel", page, top, new Vector2(-81, -293), new Vector2(162 * k, 22), MeshKit.Hex(0x45B04F), 4.4f).rectTransform;
                    fill.pivot = new Vector2(0, 0.5f);
                }
                Ui.Label(world.OrderWon(land, slot) + Lang.T(" из ") + o.Need, page, top, new Vector2(0, -293), new Vector2(160, 28), 18, Color.white);
            }
            Fee(page, -340, Ui.StatIcon(o.Stat), Ui.Amount(o.Stat, o.Amount));
            Fee(page, -382, "crystal", "+" + o.Crystals);
            if (paid)
            {
                Transform stamp = Ui.Pic("panel", page, top, new Vector2(0, -446), new Vector2(184, 54), MeshKit.Hex(0x2F8A3B), 2.4f).transform;
                stamp.localRotation = Quaternion.Euler(0, 0, 7);
                Ui.Pic("panel", stamp, C, Vector2.zero, new Vector2(176, 46), Paper, 2.7f);
                Ui.Label(Lang.T("ВЫПОЛНЕНО"), stamp, C, Vector2.zero, new Vector2(172, 40), 22, MeshKit.Hex(0x2F8A3B), TextAnchor.MiddleCenter, false);
                return;
            }
            Enemy prey = world.OrderPrey(land, slot);
            if (prey != null && prey.Alive)
            {
                Button go = Ui.Btn("hunt " + slot, page, top, new Vector2(0, -446), new Vector2(168, 58), o.Beast ? Ui.Red : Ui.Blue, () => { Click(); Close(); Chase(land, slot, false); });
                Ui.Label(Lang.T("Найти"), go.targetGraphic.transform, C, Vector2.zero, new Vector2(160, 46), 24, Color.white);
            }
            else Ui.Label(prey == null ? Lang.T("Вернётся\nзавтра") : Lang.T("Вернётся\nчерез ") + Ui.Clock(prey.RespawnLeft), page, top, new Vector2(0, -446), new Vector2(180, 60), 18, PaperInk, TextAnchor.MiddleCenter, false);
        }

        static void Fee(Transform page, float y, string icon, string text)
        {
            var top = new Vector2(0.5f, 1);
            Ui.Pic("panel", page, top, new Vector2(0, y), new Vector2(168, 38), PaperDark, 3.4f);
            Ui.Icn(icon, page, top, new Vector2(-58, y), 34);
            Ui.Label(text, page, top, new Vector2(16, y), new Vector2(116, 34), 22, PaperInk, TextAnchor.MiddleCenter, false);
        }
    }
}
