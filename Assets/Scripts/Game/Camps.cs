using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Лагеря разбойников: костёр с котлом, знамя и табличка над ним. На табличке видно, сколько врагов осталось
    /// и сколько кристаллов за разгром. Разгромленный лагерь до завтра стоит со сломанным знаменем.
    /// </summary>
    public class Camps
    {
        class Camp
        {
            public Den Den;
            public GameObject Whole, Broken;
            public MeshRenderer Glow;
            public bool Down;
            /// <summary>Плавильня в лагере горы: из трубы идёт дым, пока есть кому топить.</summary>
            public Prop Kiln;
            /// <summary>Сколько дрожит знамя после крика и как ярко горит костёр.</summary>
            public float Shiver, Heat = 1, PuffIn;
        }

        const float Sees = 24, Reads = 12.5f;
        static readonly Vector2 C = new Vector2(0.5f, 0.5f);

        readonly World world;
        readonly Particles bits;
        readonly Bars bars;
        readonly Camp[] camps;
        readonly RectTransform plate, counts, ruined;
        readonly Text left, prize;
        readonly Image face;
        float plateSize, alert;
        int shown = -1, told = -1;

        /// <summary>Ближний горящий костёр лагеря: от него падает свет. Power ноль, если такого рядом нет.</summary>
        public Vector3 Light;
        public float Power;
        /// <summary>Каким светом горит ближний огонь: у нежити он зелёный.</summary>
        public Color Tone = Warm;
        static readonly Color Warm = new Color(0.85f, 0.43f, 0.16f, 1), Ghostly = new Color(0.24f, 0.8f, 0.42f, 1);
        bool ghostly, fiery;
        /// <summary>Пламя под котлом разбойников, в чаше культистов и в костяной чаше нежити.</summary>
        static readonly Bonfire.Shape Hung = new Bonfire.Shape(0.72f, 0.24f, 0, true, 0.06f), Bowl = new Bonfire.Shape(0.80f, 0.27f, 0, false, 0.66f), Bones = new Bonfire.Shape(0.78f, 0.24f, 0, false, 0.92f);
        readonly Bonfire warmFire, deadFire;

        public Camps(World world, Transform parent, Particles bits, Bars bars)
        {
            this.world = world; this.bits = bits; this.bars = bars;
            warmFire = new Bonfire(parent, bits);
            deadFire = new Bonfire(parent, bits, true);
            var halo = new MeshKit();
            halo.Ring(0f, 1f, 28, new Color(1f, 0.55f, 0.2f, 0.5f), new Color(1f, 0.45f, 0.15f, 0.2f));
            halo.Ring(1f, 2.6f, 28, new Color(1f, 0.45f, 0.15f, 0.2f), new Color(1f, 0.4f, 0.1f, 0f));
            Mesh haloMesh = halo.Build("camp halo");
            var cold = new MeshKit();
            cold.Ring(0f, 1f, 28, new Color(0.3f, 1f, 0.5f, 0.42f), new Color(0.2f, 0.9f, 0.5f, 0.17f));
            cold.Ring(1f, 2.6f, 28, new Color(0.2f, 0.9f, 0.5f, 0.17f), new Color(0.15f, 0.8f, 0.5f, 0f));
            Mesh coldMesh = cold.Build("camp halo cold");
            camps = new Camp[world.Map.Dens.Count];
            for (int i = 0; i < camps.Length; i++)
            {
                Den d = world.Map.Dens[i];
                var c = camps[i] = new Camp { Den = d };
                Gfx.Make("camp fire", Models.Env(d.Fiery ? "brazier1" : d.Undead ? "brazier2" : "brazier0").Mesh, Gfx.Lit, parent).transform.position = Gfx.W(d.Fire);
                c.Glow = Gfx.Make("camp halo", d.Undead ? coldMesh : haloMesh, Gfx.Shine, parent, false);
                c.Glow.transform.position = Gfx.W(d.Fire, 0.05f);
                c.Whole = Flag("standard" + Banners[d.Land], d, parent, i);
                c.Broken = Flag("standard" + (Banners[d.Land] + 1), d, parent, i);
                if (d.Fiery) foreach (var p in world.Map.Props) if (p.Kind == PropKind.Kiln && d.Has(p.A)) c.Kiln = p;
                V2 fall = d.Fire - d.Banner; // сломанное знамя падает внутрь лагеря, а не на частокол
                c.Broken.transform.rotation = Quaternion.Euler(0, Mathf.Atan2(fall.x, fall.y) * Mathf.Rad2Deg - 57, 0);
                c.Down = world.DenBroken(i);
                c.Heat = Lives(i) ? 1 : 0;
                Raise(c);
            }

            plate = Ui.Node("camp plate", bars.Root.transform, Vector2.zero, Vector2.zero, new Vector2(190, 58));
            face = Ui.Pic("panel", plate, C, Vector2.zero, new Vector2(190, 58), Ui.Ink, 2f);
            counts = Ui.Node("counts", plate, C, Vector2.zero, new Vector2(190, 58));
            Ui.Icn("skull", counts, C, new Vector2(-70, 0), 42);
            left = Ui.Label("", counts, C, new Vector2(-28, 0), new Vector2(50, 44), 30, Color.white);
            Ui.Icn("crystal", counts, C, new Vector2(20, 0), 38);
            prize = Ui.Label("", counts, C, new Vector2(62, 0), new Vector2(60, 44), 30, MeshKit.Hex(0x7DEBEE));
            ruined = Ui.Node("ruined", plate, C, Vector2.zero, new Vector2(190, 58));
            Ui.Icn("moon", ruined, C, new Vector2(-72, 0), 36);
            Ui.Label(Lang.T("Разгромлен"), ruined, C, new Vector2(18, 0), new Vector2(150, 40), 21, Ui.Cream);
            plate.gameObject.SetActive(false);
        }

        /// <summary>Номер знамени в каждой земле, следующий за ним — то же знамя, когда логово разгромлено.</summary>
        static readonly int[] Banners = { 0, 6, 8, 10, 2, 4 };

        static GameObject Flag(string model, Den d, Transform parent, int i)
        {
            MeshRenderer r = Gfx.Make(model, Models.Env(model).Mesh, Gfx.Firm, parent);
            r.transform.position = Gfx.W(d.Banner);
            r.transform.rotation = Quaternion.Euler(0, 180 + (MeshKit.Hash(i * 31 + 7) - 0.5f) * 40, 0); // полотнищем к камере
            if (model == "standard2") Scenery.Kindle("fire_pole", r.transform, Vector3.zero, Quaternion.identity, 1);
            return r.gameObject;
        }

        static void Raise(Camp c) { c.Whole.SetActive(!c.Down); c.Broken.SetActive(c.Down); }

        /// <summary>Костёр горит, пока в лагере есть кому его поддерживать.</summary>
        bool Lives(int i) { return world.DenLeft(i) > 0; }

        /// <summary>Тревога: знамя вздрагивает, над каждым вспыхивает восклицательный знак.</summary>
        public void Rouse(int i)
        {
            camps[i].Shiver = 1;
            foreach (int n in camps[i].Den.Men)
            {
                Enemy e = world.Enemies[n];
                if (e.Alive) bars.Say(Gfx.W(e.Pos, Models.Enemy(e.Def).Height * e.Def.Scale + 0.35f), "!", Ui.Red, null, 1.9f, 1f);
            }
        }

        /// <summary>Разгром: шест ломается на глазах.</summary>
        public void Fall(int i)
        {
            Camp c = camps[i];
            c.Down = true;
            Raise(c);
            Vector3 at = Gfx.W(c.Den.Banner);
            for (int n = 0; n < 22; n++)
            {
                float a = Random.value * Mathf.PI * 2, r = Random.value;
                bits.Emit(Particles.Puff, Particles.Pose.Camera, at + new Vector3(0, 0.3f + r * 1.4f, 0), new Vector3(Mathf.Cos(a) * 2f, 0.6f + r, Mathf.Sin(a) * 2f), 0.7f + r * 0.4f, 0.5f, 1.1f, new Color(0.62f, 0.52f, 0.4f, 0.5f), new Color(0.62f, 0.52f, 0.4f, 0f), false, 0, 1.6f);
            }
        }

        public void Tick(float dt, float time, Vector3 focus, bool scene)
        {
            int close = -1;
            float best = Reads * Reads, nearFire = 11f * 11f;
            Power = 0;
            for (int i = 0; i < camps.Length; i++)
            {
                Camp c = camps[i];
                float far = (Gfx.W(c.Den.Def.At) - focus).sqrMagnitude;
                bool near = far < Sees * Sees;
                if (c.Glow.gameObject.activeSelf != near) c.Glow.gameObject.SetActive(near);
                if (!near) continue;
                bool down = world.DenBroken(i);
                if (down != c.Down) { c.Down = down; Raise(c); } // настал новый день, знамя подняли снова
                c.Heat = Mathf.MoveTowards(c.Heat, Lives(i) ? 1 : 0, dt * 0.45f);
                float f = Mathf.Sin(time * 12 + i) * 0.08f + Mathf.Sin(time * 19.1f) * 0.06f;
                Gfx.Color(c.Glow, new Color(1, 1, 1, (0.62f + f) * c.Heat), Color.clear);
                if (c.Shiver > 0)
                {
                    c.Shiver = Mathf.Max(0, c.Shiver - dt * 1.3f);
                    c.Whole.transform.localScale = Vector3.one * (1 + Mathf.Sin(time * 34) * 0.05f * c.Shiver + c.Shiver * 0.08f);
                }
                if (c.Kiln != null && c.Heat > 0.05f) Smoke(dt, c);
                if (far < best) { best = far; close = i; }
                float fire = (Gfx.W(c.Den.Fire) - focus).sqrMagnitude;
                if (c.Heat > 0.05f && fire < nearFire) { nearFire = fire; Light = Gfx.W(c.Den.Fire, 0.9f); ghostly = c.Den.Undead; fiery = c.Den.Fiery; Tone = ghostly ? Ghostly : Warm; Power = c.Heat * (1 + f * 0.6f); }
            }
            Bonfire burns = Power <= 0 ? null : ghostly ? deadFire : warmFire, idle = burns == warmFire ? deadFire : warmFire;
            idle.Out();
            if (burns != null) burns.Burn(dt, time, Light + Vector3.down * 0.9f, ghostly ? Bones : fiery ? Bowl : Hung, Power);
            else deadFire.Out();
            Plate(dt, close, scene);
        }

        /// <summary>Дым и искры над трубой плавильни.</summary>
        void Smoke(float dt, Camp c)
        {
            c.PuffIn -= dt;
            if (c.PuffIn > 0) return;
            c.PuffIn = 0.13f;
            float r = Random.value, a = r * Mathf.PI * 2;
            Vector3 at = Gfx.W(c.Kiln.A, 2.8f) + new Vector3(Mathf.Cos(a) * 0.12f, 0, Mathf.Sin(a) * 0.12f);
            bits.Emit(Particles.Puff, Particles.Pose.Camera, at, new Vector3(0.35f + r * 0.2f, 1.1f + r * 0.4f, 0.1f), 1.9f, 0.4f, 1.6f, new Color(0.2f, 0.17f, 0.19f, 0.42f * c.Heat), new Color(0.3f, 0.27f, 0.29f, 0f), false, 0, 0, r * 6, 0.4f);
            if (r < 0.45f) bits.Emit(Particles.Spark, Particles.Pose.Along, at, new Vector3(Mathf.Cos(a) * 0.5f, 2.2f + r * 2, Mathf.Sin(a) * 0.5f), 0.7f, 0.16f, 0.04f, new Color(1f, 0.85f, 0.5f, 1f), new Color(1f, 0.35f, 0.08f, 0.5f), true, 2);
        }

        void Plate(float dt, int close, bool scene)
        {
            bool on = close >= 0 && !scene && !world.Dead && world.Duel == null;
            if (on && shown != close) { shown = close; told = -1; }
            plateSize = Mathf.MoveTowards(plateSize, on ? 1 : 0, dt * 5);
            if (plate.gameObject.activeSelf != plateSize > 0) plate.gameObject.SetActive(plateSize > 0);
            if (plateSize <= 0 || shown < 0) return;
            Camp c = camps[shown];
            int men = c.Down ? -2 : world.DenLeft(shown); // −2: разгромлен, числа уже не нужны
            if (told != men)
            {
                told = men;
                counts.gameObject.SetActive(!c.Down);
                ruined.gameObject.SetActive(c.Down);
                left.text = men.ToString();
                prize.text = c.Den.Def.Crystals.ToString();
            }
            Color ink = world.DenRoused(shown) && !c.Down ? new Color(0.5f, 0.1f, 0.1f, 0.94f) : new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.9f);
            face.color = ink;
            alert = Mathf.MoveTowards(alert, world.DenRoused(shown) ? 1 : 0, dt * 3); // в драке табличка меньше, чтобы не закрывать бойцов
            plate.localScale = Vector3.one * (plateSize * (0.9f - alert * 0.18f) * (1 + c.Shiver * 0.25f));
            bars.Place(plate, bars.ToUi(Gfx.W(c.Den.Banner, c.Down ? 1.5f : 3.75f)));
        }
    }
}
