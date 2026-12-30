using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Вывеска сундука в лавке: рисованные герои по пояс (bust_X делает art/busts.py) стоят втроём перед картиной hall_N
    /// (art/halls.py) и по очереди выходят вперёд. За открытыми идут те, кого приведёт следующий босс: они в тени и под замком.
    /// </summary>
    public partial class Hud
    {
        class Parade
        {
            public List<HeroDef> Who;
            public int Ready, Front = -1;
            public Image[] Busts;
            public Image[] Locks;
            public Image Plate;
            public Text Name;
            public float Age, From; // From — с кого начинается очередь: на двух вывесках впереди стоят разные
        }

        const float ParadeStay = 2.6f, ParadeMove = 0.6f, ParadeX = 417, ParadeFoot = -272, ParadeStep = 105, ParadeBig = 254, ParadeSmall = 206;

        /// <summary>Кому живописи ещё нет: на вывески они не выходят, а в известиях стоит прежний портрет.</summary>
        static readonly string[] unpainted = { "veresk", "sever" };
        static bool Painted(HeroDef h) { return System.Array.IndexOf(unpainted, h.Id) < 0; }

        readonly List<Parade> parades = new List<Parade>();

        void Line(Transform card, Chest kind)
        {
            var p = new Parade { Who = new List<HeroDef>() };
            foreach (var h in Inside(kind)) if (Painted(h)) p.Who.Add(h);
            p.Ready = p.Who.Count;
            HeroDef next = null;
            if (kind != Chest.Elite) foreach (var h in Content.Heroes) if (next == null && !world.HeroOpen(h)) next = h;
            if (next != null) foreach (var h in Content.Heroes) if (h.Boss == next.Boss && Painted(h)) p.Who.Add(h);
            int n = p.Who.Count;
            if (n == 0) return;
            Vector2 corner = new Vector2(0, 1);
            Transform row = Ui.Node("parade", card, corner, Vector2.zero, Vector2.zero);
            p.Busts = new Image[n];
            p.Locks = new Image[n];
            for (int i = 0; i < n; i++)
            {
                p.Busts[i] = Ui.Icn("bust_" + p.Who[i].Id, row, C, Vector2.zero, ParadeBig);
                if (i >= p.Ready) p.Locks[i] = Ui.Icn("lock", p.Busts[i].transform, C, new Vector2(0, -52), 58);
            }
            p.Plate = Ui.Pic("panel", card, corner, new Vector2(ParadeX, -252), new Vector2(180, 36), Ui.Ink, 3f);
            p.Name = Ui.Label("", p.Plate.transform, C, new Vector2(0, 1), new Vector2(300, 34), 23, Color.white);
            p.From = parades.Count * 2 % n;
            parades.Add(p);
            Stand(p, p.From);
        }

        /// <summary>shift — кто сейчас впереди, дробная часть означает, что двое меняются местами.</summary>
        void Stand(Parade p, float shift)
        {
            int n = p.Who.Count, front = 0;
            if (n == 2) shift = 0.5f; // двое стоят рядом, меняться им незачем
            float best = 9;
            for (int i = 0; i < n; i++)
            {
                float d = i - shift;
                d -= Mathf.Floor(d / n + 0.5f) * n;
                float far = Mathf.Abs(d);
                bool seen = far < 1.5f;
                if (p.Busts[i].gameObject.activeSelf != seen) p.Busts[i].gameObject.SetActive(seen);
                if (!seen) continue;
                if (far < best - 0.001f) { best = far; front = i; }
                float size = Mathf.Lerp(ParadeBig, ParadeSmall, far), light = Mathf.Lerp(1, 0.74f, far), fade = Mathf.Clamp01((1.5f - far) / 0.4f);
                bool shut = i >= p.Ready;
                RectTransform r = p.Busts[i].rectTransform;
                r.sizeDelta = new Vector2(size, size);
                r.anchoredPosition = new Vector2(ParadeX + d * ParadeStep, ParadeFoot + size * 0.5f);
                p.Busts[i].color = shut ? new Color(0.30f * light, 0.32f * light, 0.46f * light, fade) : new Color(light, light, light, fade);
                if (p.Locks[i] != null) p.Locks[i].color = new Color(1, 1, 1, fade);
            }
            if (front == p.Front) return;
            p.Front = front;
            p.Busts[front].transform.SetAsLastSibling();
            HeroDef h = p.Who[front];
            string text = front < p.Ready ? h.Name : Lang.T("После ") + Content.Enemy(h.Boss).Of;
            if (n == 2) text = p.Ready == 2 ? p.Who[0].Name + " + " + p.Who[1].Name : p.Who[0].Name;
            p.Name.text = text;
            p.Name.color = front < p.Ready || n == 2 ? Color.white : Ui.Cream;
            p.Plate.rectTransform.sizeDelta = new Vector2(Ui.Wide(text, 23) + 44, 36);
            Color tone = Ui.RarityColor(h.Rarity);
            p.Plate.color = front < p.Ready ? new Color(tone.r * 0.62f, tone.g * 0.62f, tone.b * 0.62f, 0.94f) : Ui.Ink;
        }

        void TickParades(float dt)
        {
            if (parades.Count == 0) return;
            if (window == null || Opened != "shop") { parades.Clear(); return; }
            for (int i = 0; i < parades.Count; i++)
            {
                Parade p = parades[i];
                if (Flow.Still || p.Who.Count < 3) continue;
                p.Age += dt;
                // Вывески меняются не разом: вторая на полшага позже
                float t = Mathf.Max(0, p.Age - i * (ParadeStay + ParadeMove) * 0.5f), turn = t / (ParadeStay + ParadeMove), whole = Mathf.Floor(turn);
                float k = Mathf.Clamp01(((turn - whole) * (ParadeStay + ParadeMove) - ParadeStay) / ParadeMove);
                Stand(p, (p.From + whole + k * k * (3 - 2 * k)) % p.Who.Count);
            }
        }
    }
}
