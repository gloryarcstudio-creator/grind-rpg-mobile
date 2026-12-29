using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Лечение у костра, как в роликах: по кругу медленно ходят пятна зелёного света, отовсюду всплывают зелёные плюсики,
    /// а когда здоровье полное, над каждым бойцом вспыхивает зелёное кольцо. В бою огонь не лечит, и ничего этого нет.
    /// </summary>
    public class Mending
    {
        /// <summary>За сколько секунд свет разгорается и гаснет, сколько плюсиков в секунду всплывает по кругу и над бойцом.</summary>
        const float In = 0.35f, Out = 0.8f, Wide = 13, Own = 4.5f, Reach = 3.1f;
        /// <summary>Поправить меньше этого — не повод праздновать: у костра постоянно подлечивают царапины.</summary>
        const float Worthy = 0.08f;
        public static readonly Color Green = MeshKit.Hex(0x6EFF5E);
        static readonly Color Edge = new Color(0.05f, 0.36f, 0.12f, 1f), Light = new Color(0.62f, 1f, 0.5f, 1f);

        readonly Particles bits;
        readonly MeshRenderer[] clouds = new MeshRenderer[2];
        float power, turn, wide, own, gained, last = 1;
        V2 fire;

        /// <summary>0 — огонь не лечит, 1 — лечит вовсю. Круг костра зеленеет вместе с этим.</summary>
        public float Power { get { return power; } }
        /// <summary>Отряд встал на ноги: здоровье полное, и лечить было что.</summary>
        public System.Action OnWhole, OnStart;

        public Mending(Transform root, Particles bits)
        {
            this.bits = bits;
            for (int i = 0; i < clouds.Length; i++)
            {
                clouds[i] = Gfx.Make("mending", Clouds(i), Gfx.Flat, root, false);
                clouds[i].gameObject.SetActive(false);
            }
        }

        /// <summary>Мягкие пятна света по кругу: у одного слоя их четыре, у другого три, и ходят слои навстречу друг другу.</summary>
        static Mesh Clouds(int layer)
        {
            var kit = new MeshKit();
            int count = layer == 0 ? 4 : 3;
            for (int i = 0; i < count; i++)
            {
                float a = (i + layer * 0.4f) * Mathf.PI * 2 / count, far = (layer == 0 ? 2.35f : 1.65f) + 0.35f * Mathf.Sin(i * 2.4f), size = 0.95f + 0.3f * Mathf.Sin(i * 1.7f + layer);
                var part = kit.At(new Vector3(Mathf.Cos(a) * far, 0, Mathf.Sin(a) * far), Quaternion.identity, 1);
                Color core = new Color(0.28f, 1f, 0.24f, 0.62f), mid = new Color(0.3f, 0.98f, 0.24f, 0.34f);
                part.Ring(0, size * 0.42f, 18, core, mid);
                part.Ring(size * 0.42f, size * 0.75f, 18, mid, new Color(0.34f, 0.95f, 0.26f, 0.1f));
                part.Ring(size * 0.75f, size * 1.15f, 18, new Color(0.34f, 0.95f, 0.26f, 0.1f), new Color(0.36f, 0.95f, 0.28f, 0));
            }
            return kit.Build("mending");
        }

        /// <summary>on — костёр прямо сейчас лечит, share — какая доля здоровья есть, crew — где стоят бойцы.</summary>
        public void Tick(float dt, float time, bool on, V2 at, float share, List<Unit> crew)
        {
            if (on)
            {
                if (power <= 0) { gained = 0; wide = own = 0; }
                if (gained <= 0 && share > last) { gained = 0.0001f; if (1 - last > Worthy && OnStart != null) OnStart(); }
                gained += Mathf.Max(0, share - last);
                fire = at;
            }
            else if (gained > 0)
            {
                if (share >= 0.999f && gained > Worthy) Whole(crew);
                gained = 0;
            }
            last = share;
            power = Mathf.MoveTowards(power, on ? 1 : 0, dt / (on ? In : Out));
            bool seen = power > 0;
            for (int i = 0; i < clouds.Length; i++)
            {
                if (clouds[i].gameObject.activeSelf != seen) clouds[i].gameObject.SetActive(seen);
                if (!seen) continue;
                clouds[i].transform.position = Gfx.W(fire, 0.1f + i * 0.02f);
                clouds[i].transform.localRotation = Quaternion.Euler(0, (i == 0 ? 1 : -1.3f) * turn, 0);
                Gfx.Color(clouds[i], new Color(1, 1, 1, power * (0.78f + 0.22f * Mathf.Sin(time * 3.1f + i * 2f))), Color.clear);
            }
            if (!seen) return;
            turn += dt * 46;
            if (!on) return;
            for (wide += dt * Wide; wide > 1; wide--)
            {
                float a = Random.value * Mathf.PI * 2, far = Reach * Mathf.Sqrt(0.12f + 0.88f * Random.value);
                Plus(Gfx.W(fire + new V2(Mathf.Cos(a), Mathf.Sin(a)) * far, 0.15f), 0.2f + Random.value * 0.12f, 0.75f + Random.value * 0.6f);
                bits.Emit(Particles.Glow, Particles.Pose.Camera, Gfx.W(fire + new V2(Mathf.Cos(a + 2), Mathf.Sin(a + 2)) * far, 0.1f), new Vector3(0, 0.9f + Random.value * 0.7f, 0), 1.1f, 0.13f, 0.05f, Light, new Color(Light.r, Light.g, Light.b, 0), true, 0, 0, 0, 0, 0.5f);
            }
            for (own += dt * Own; own > 1; own--)
                foreach (var u in crew)
                {
                    float side = (Random.value - 0.5f) * 1.1f;
                    Plus(Gfx.W(u.Pos, 0.5f + Random.value * 0.7f) + new Vector3(side, 0, -0.35f), 0.24f + Random.value * 0.1f, 1f + Random.value * 0.5f);
                }
        }

        /// <summary>Плюсик с тёмным краем: на жёлтой траве и на снегу виден одинаково.</summary>
        void Plus(Vector3 at, float size, float speed)
        {
            float life = 0.95f + Random.value * 0.35f, sway = (Random.value - 0.5f) * 0.6f;
            var up = new Vector3(sway, speed, 0);
            bits.Emit(Particles.Plus, Particles.Pose.Camera, at, up, life, size * 1.34f, size * 1.1f, new Color(Edge.r, Edge.g, Edge.b, 0.6f), new Color(Edge.r, Edge.g, Edge.b, 0), false, 0, 0.5f);
            bits.Emit(Particles.Plus, Particles.Pose.Camera, at + new Vector3(0, 0.01f, -0.02f), up, life, size, size * 0.85f, Green, new Color(Light.r, Light.g, Light.b, 0), false, 0, 0.5f);
        }

        void Whole(List<Unit> crew)
        {
            foreach (var u in crew)
            {
                Vector3 at = Gfx.W(u.Pos, 0.12f);
                bits.Emit(Particles.Ring, Particles.Pose.Ground, at, Vector3.zero, 0.55f, 0.5f, 2.5f, Green, new Color(Green.r, Green.g, Green.b, 0), false);
                for (int i = 0; i < 5; i++)
                {
                    float a = (i + Random.value * 0.5f) * Mathf.PI * 0.4f;
                    Plus(at + new Vector3(Mathf.Cos(a) * 0.45f, 0.3f + 0.12f * i, Mathf.Sin(a) * 0.45f), 0.26f, 1.7f + Random.value * 0.7f);
                }
            }
            if (OnWhole != null) OnWhole();
        }
    }
}
