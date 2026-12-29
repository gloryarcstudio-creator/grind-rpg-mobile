using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Брошенного в руке больше нет. Кольца Вихря и горшок поджигателя висят на своих костях Hold.R и Hold.L (held() в art/hero_defs.py),
    /// и пока вещь летит, боец одет в ту же сетку без неё. Горшок потом достают из корзины, а кольца возвращаются сами, см. Fx ниже.
    /// </summary>
    public partial class Actor
    {
        /// <summary>Какие руки бросают в этом клипе (1 — правая, 2 — левая, 3 — обе) и в какой доле клипа в них снова есть что бросать.</summary>
        static readonly Dictionary<string, Vector2> throws = new Dictionary<string, Vector2>
        {
            { "Sling", new Vector2(1, 1) }, { "Skim", new Vector2(2, 1) }, { "Twirl", new Vector2(3, 1) }, { "Gale", new Vector2(3, 1) },
            { "Lob", new Vector2(1, 0.90f) }, { "Bowl", new Vector2(1, 0.90f) },
        };

        /// <summary>Чего сейчас нет в руках: те же 1 и 2.</summary>
        int absent;
        /// <summary>За какими вещами следит тот, кто их бросил: они вернутся, когда долетят.</summary>
        int flying;
        Clip thrown;

        /// <summary>Какими руками бросает удар, который боец сейчас показывает. 0 — ничего не бросает.</summary>
        public int Throwing { get { Vector2 t; return act != null && !actFlinch && throws.TryGetValue(act.Name, out t) ? (int)t.x : 0; } }

        /// <summary>Вещи улетели из рук и вернутся по команде Catch.</summary>
        public void Loose(int hands) { flying |= hands; Empty(absent | hands); }

        /// <summary>Ждут ли ещё эту вещь. Новый замах начинается с полными руками, тогда ловить уже нечего.</summary>
        public bool Awaits(int hand) { return (flying & hand) != 0 && !dying; }

        public void Catch(int hand) { flying &= ~hand; Empty(absent & ~hand); }

        void Empty(int hands)
        {
            if (absent == hands) return;
            absent = hands;
            Fit();
        }

        /// <summary>Следит за руками: свой бросок пустеет сам, а к новому замаху в них опять всё на месте.</summary>
        void Handle()
        {
            Vector2 t;
            bool throwing = act != null && !actFlinch && throws.TryGetValue(act.Name, out t);
            if (!throwing) { thrown = null; if (absent != 0) Empty(flying); return; }
            throws.TryGetValue(act.Name, out t);
            bool before = actTime < actHit;
            if (before) { flying = 0; thrown = null; Empty(0); return; }
            if (t.y >= 1) return; // кольца отпускает тот, кто следит за их полётом
            Empty(actTime < act.Time * t.y ? (int)t.x : 0);
        }
    }

    public partial class Fx
    {
        /// <summary>Кольцо Вихря, которое летит само: второе из пары по дуге к цели, а потом каждое обратно в руку.</summary>
        class Chakram
        {
            public MeshRenderer Look, Tail;
            public Actor By;
            public int Hand;
            public Vector3 From, To, Was;
            /// <summary>Сколько ещё ждать, пока настоящий снаряд долетит, сколько лететь туда и сколько обратно.</summary>
            public float Wait, Out, Back, Age, Side;
        }

        readonly List<Chakram> discs = new List<Chakram>();
        const float DiscOut = 14, DiscBack = 17, DiscHigh = 1.15f;

        /// <summary>Вихрь бросил кольца. to — куда, seen — летит ли каждое кольцо настоящим снарядом, тогда туда их рисуют Shots.</summary>
        public void Boomerang(Actor by, V2 from, V2 to, bool seen)
        {
            int hands = by.Throwing;
            if (hands == 0) return;
            by.Loose(hands);
            float far = (to - from).Len, time = Mathf.Clamp(far / DiscOut, 0.08f, 0.55f);
            for (int hand = 0; hand < 2; hand++)
            {
                if ((hands & 1 << hand) == 0) continue;
                Chakram d = discs.Find(x => x.By == null);
                if (d == null)
                {
                    discs.Add(d = new Chakram { Look = Gfx.Make("ring back", Models.Shot("vikhr"), Gfx.Lit, root), Tail = NewTail() });
                    d.Look.gameObject.SetActive(false);
                }
                bool own = hands == 3 && hand == 1 && !seen;
                d.By = by; d.Hand = hand; d.Age = 0;
                d.Wait = own ? 0 : time;
                d.Out = own ? time : 0;
                d.Back = Mathf.Clamp(far / DiscBack, 0.18f, 0.42f);
                d.From = d.Was = by.Palm(hand);
                d.To = Gfx.W(to, DiscHigh);
                d.Side = (hand == 0 ? 1 : -1) * Mathf.Clamp(far * 0.2f, 0.25f, 1.1f);
            }
        }

        void Discs(float dt)
        {
            foreach (var d in discs)
            {
                if (d.By == null) continue;
                d.Age += dt;
                bool ends = !d.By.Awaits(1 << d.Hand) || d.By.Go == null || !d.By.Go.activeInHierarchy;
                float back = d.Age - d.Wait - d.Out;
                if (!ends && back >= d.Back) { d.By.Catch(1 << d.Hand); ends = true; }
                bool shown = !ends && d.Age >= d.Wait;
                if (d.Look.gameObject.activeSelf != shown) { d.Look.gameObject.SetActive(shown); d.Tail.gameObject.SetActive(shown); }
                if (ends) { d.By = null; continue; }
                if (!shown) continue;
                bool away = back < 0;
                Vector3 a = away ? d.From : d.To, b = away ? d.To : d.By.Palm(d.Hand);
                float k = away ? 1 + back / d.Out : back / d.Back;
                if (!away) k = k * (0.65f + 0.35f * k); // у цели разворачивается, к руке разгоняется
                Vector3 way = b - a, across = new Vector3(way.z, 0, way.x * -1).normalized;
                Vector3 at = Vector3.Lerp(a, b, k) + across * (d.Side * Mathf.Sin(k * Mathf.PI));
                Vector3 step = at - d.Was;
                d.Was = at;
                d.Look.transform.position = at;
                d.Look.transform.rotation = Quaternion.Euler(0, Time.unscaledTime * 1100, 0);
                d.Look.transform.localScale = Vector3.one * (away ? 1 : Mathf.Lerp(1, 0.72f, k)); // в руке кольцо меньше летящего
                if (step.sqrMagnitude < 0.0001f) continue;
                d.Tail.transform.position = at;
                d.Tail.transform.rotation = Quaternion.Euler(0, Mathf.Atan2(step.x, step.z) * Mathf.Rad2Deg, 0);
                d.Tail.transform.localScale = new Vector3(0.5f, 0.5f, 1.1f);
                Gfx.Color(d.Tail, Fade(ShotColor("vikhr"), 0.42f), Color.clear);
            }
        }
    }
}
