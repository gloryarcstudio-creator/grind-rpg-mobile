using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Прибавка за победу. Сила вылетает из врага вещью: сердце, меч, лук, посох, щит. Она кувыркается, подпрыгивает на земле и летит к отряду,
    /// и только там появляется надпись. Модели env/gain_* собирает art/gains.py, имена те же, что у значков.
    /// </summary>
    public class Gains
    {
        const int Most = 10;
        const float Gravity = 17, FlyTime = 0.34f, Size = 0.84f, Rest = 0.34f;

        class Token
        {
            public MeshRenderer Look; public MeshFilter Shape; public Transform T;
            public Vector3 At, V, From;
            public float Age, Wait, Fly, Squash, TraceIn, Value, Turn;
            public Stat Stat;
            public bool Busy, Home;
        }

        readonly Fx fx;
        readonly Token[] tokens = new Token[Most];
        int busy;

        /// <summary>Сила долетела до отряда.</summary>
        public System.Action<Stat, float> OnCaught;

        public Gains(Transform parent, Fx fx)
        {
            this.fx = fx;
            for (int i = 0; i < Most; i++)
            {
                var look = Gfx.Make("gain", null, Gfx.Lit, parent);
                tokens[i] = new Token { Look = look, Shape = look.GetComponent<MeshFilter>(), T = look.transform };
                look.gameObject.SetActive(false);
            }
        }

        /// <summary>Чем светится каждая сила: след, вспышка на отряде, искры.</summary>
        public static Color Glow(Stat s)
        {
            switch (s)
            {
                case Stat.Hp: return new Color(1f, 0.42f, 0.48f, 1);
                case Stat.Regen: return new Color(0.55f, 1f, 0.55f, 1);
                case Stat.Melee: return new Color(1f, 0.9f, 0.62f, 1);
                case Stat.Ranged: return new Color(1f, 0.72f, 0.36f, 1);
                case Stat.Magic: return new Color(0.74f, 0.52f, 1f, 1);
                case Stat.Armor: return new Color(0.5f, 0.78f, 1f, 1);
                case Stat.Cover: return new Color(0.56f, 1f, 0.52f, 1);
                case Stat.Ward: return new Color(0.78f, 0.6f, 1f, 1);
                case Stat.Crit: return new Color(1f, 0.44f, 0.24f, 1);
                case Stat.Edge: return new Color(1f, 0.58f, 0.32f, 1);
                default: return new Color(1f, 0.84f, 0.52f, 1);
            }
        }

        /// <summary>from — где пал враг, squad — где отряд. Если это одно место, вещь появляется над головой и падает в руки.</summary>
        public void Drop(V2 from, V2 squad, Stat stat, float value)
        {
            Token t = null;
            foreach (var x in tokens) if (!x.Busy) { t = x; break; }
            if (t == null)
            {
                foreach (var x in tokens) if (t == null || x.Age > t.Age) t = x; // мест нет: самая старая уже у отряда
                Catch(t);
            }
            V2 way = squad - from;
            float far = way.Len;
            bool own = far < 1;
            way = far > 0.01f ? way.Norm : new V2(0, -1);
            float aside = (Random.value - 0.5f) * 1.8f, closer = Mathf.Min(1.1f, far * 0.3f);
            t.Busy = true; t.Home = false;
            busy++;
            t.Stat = stat; t.Value = value;
            t.At = Gfx.W(from, own ? 1.7f : 0.7f);
            t.V = own ? new Vector3(0, 4, 0) : new Vector3(way.x * closer - way.y * aside, 6.4f, way.y * closer + way.x * aside);
            t.Age = t.Fly = t.Squash = t.TraceIn = 0;
            t.Turn = Random.value * 6;
            t.Wait = own ? 0.42f : Mathf.Max(0.5f, 0.98f - busy * 0.07f); // в свалке вещи не залёживаются
            t.Shape.sharedMesh = Models.Env("gain_" + Ui.StatIcon(stat)).Mesh;
            t.T.localScale = Vector3.one * 0.01f;
            t.Look.gameObject.SetActive(true);
            Color c = Glow(stat);
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, t.At, Vector3.zero, 0.3f, 1.5f, 0.3f, new Color(c.r, c.g, c.b, 0.9f), new Color(c.r, c.g, c.b, 0), true);
        }

        /// <summary>to — середина отряда.</summary>
        public void Tick(float dt, float time, Camera cam, Vector3 to)
        {
            if (busy == 0) return;
            foreach (var t in tokens) if (t.Busy) Move(t, dt, time, cam, to);
        }

        void Move(Token t, float dt, float time, Camera cam, Vector3 to)
        {
            t.Age += dt;
            Color c = Glow(t.Stat);
            if (!t.Home)
            {
                t.V.y -= Gravity * dt;
                t.At = t.At + t.V * dt;
                if (t.At.y < Rest && t.V.y < 0)
                {
                    t.At.y = Rest;
                    if (t.V.y < -3)
                    {
                        t.Squash = 1;
                        fx.Ring(new V2(t.At.x, t.At.z), new Color(c.r, c.g, c.b, 0.8f), 1.1f, 0.28f);
                    }
                    t.V = new Vector3(t.V.x * 0.4f, t.V.y < -2 ? -t.V.y * 0.46f : 0, t.V.z * 0.4f);
                }
                if (t.Age > t.Wait) { t.Home = true; t.From = t.At; }
            }
            else
            {
                t.Fly += dt / FlyTime;
                float k = Mathf.Clamp01(t.Fly);
                t.At = Vector3.Lerp(t.From, to, k * k) + new Vector3(0, Mathf.Sin(k * Mathf.PI) * 0.7f, 0);
                if (k >= 1 || (to - t.From).magnitude > 24) { Catch(t); return; }
            }
            // Мягкое сияние позади, чтобы вещь не терялась в траве
            fx.Bits.Emit(Particles.Glow, Particles.Pose.Camera, t.At + cam.transform.forward * 0.4f, Vector3.zero, 0.05f, 1.7f, 1.7f, new Color(c.r, c.g, c.b, 0.34f), new Color(c.r, c.g, c.b, 0.34f), true);
            t.TraceIn -= dt;
            if (t.TraceIn <= 0)
            {
                t.TraceIn = t.Home ? 0.018f : 0.07f;
                float a = Random.value * 6.3f, r = t.Home ? 0.08f : 0.42f;
                fx.Bits.Emit(t.Home || Random.value < 0.6f ? Particles.Glow : Particles.Star, Particles.Pose.Camera, t.At + cam.transform.rotation * new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, 0.1f), new Vector3(0, t.Home ? 0 : 0.8f, 0),
                    t.Home ? 0.3f : 0.42f, t.Home ? 0.5f : 0.16f, 0.03f, new Color(c.r, c.g, c.b, 0.85f), new Color(c.r, c.g, c.b, 0), true);
            }
            t.Squash = Mathf.Max(0, t.Squash - dt * 6);
            // Вылетает кубарем и к земле разворачивается лицом к камере
            float spin = Mathf.Max(0, 1 - t.Age / 0.55f), pop = Mathf.Clamp01(t.Age / 0.14f), flat = Mathf.Sin(t.Squash * Mathf.PI) * 0.26f;
            float size = Size * pop * (t.Home ? 1 - 0.5f * Mathf.Clamp01(t.Fly) : 1) * (1 + 0.25f * Mathf.Sin(pop * Mathf.PI));
            t.T.position = t.At;
            t.T.rotation = cam.transform.rotation * Quaternion.Euler(0, 180 + spin * spin * 620 + Mathf.Sin(time * 5 + t.Turn) * 24, Mathf.Sin(time * 3.4f + t.Turn) * 7);
            t.T.localScale = new Vector3(size * (1 + flat), size * (1 - flat), size);
            float blink = 0.03f + 0.09f * Mathf.Max(0, Mathf.Sin(t.Age * 11)) + (t.Home ? 0.25f * Mathf.Clamp01(t.Fly) : 0) + (1 - pop) * 0.6f;
            Gfx.Color(t.Look, Color.white, new Color(1, 1, 0.92f, blink));
        }

        void Catch(Token t)
        {
            t.Busy = false;
            busy--;
            t.Look.gameObject.SetActive(false);
            if (OnCaught != null) OnCaught(t.Stat, t.Value);
        }

        /// <summary>Отряд перенёсся: всё, что летело, уже у него.</summary>
        public void Clear() { foreach (var t in tokens) if (t.Busy) Catch(t); }
    }
}
