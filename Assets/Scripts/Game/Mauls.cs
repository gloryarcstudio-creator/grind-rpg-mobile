using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Чем бьют враги: у волка смыкаются клыки, медведь оставляет следы когтей, рога и копыта дают вспышку, оружие чертит дугу,
    /// кулак голема поднимает землю, жало брызжет ядом. Стрелы торчат в герое, заклинания расцветают своей стихией.
    /// Приёмы боссов рисуют BossFx, WrathFx, FormFx и HabitFx, здесь только обычные удары.
    /// </summary>
    public partial class Fx
    {
        enum Way { Fangs, Claw, Horn, Sting, Blade, Fist }

        static Way WayOf(Body b)
        {
            switch (b)
            {
                case Body.Wolf: case Body.Hound: case Body.Lizard: case Body.Dragon: case Body.Salamander: return Way.Fangs;
                case Body.Bear: case Body.Yeti: case Body.Owl: case Body.Bird: case Body.Ghost: return Way.Claw;
                case Body.Scorpion: case Body.King: case Body.Cactus: case Body.Hedgehog: return Way.Sting;
                case Body.Golem: case Body.Beetle: case Body.Turtle: case Body.Mummy: case Body.FrostLord: case Body.Brute: case Body.Smith: case Body.GraveGuard: return Way.Fist;
                case Body.Imp: case Body.Stoker: case Body.Bandit: case Body.Robber: case Body.Chief: case Body.Raider: case Body.Goblin: case Body.Zealot: case Body.Skeleton: case Body.Butcher: return Way.Blade;
                default: return Way.Horn;
            }
        }

        /// <summary>Цвет удара: огненные звери бьют рыжим, снежные голубым, мёртвые зелёным, ядовитые ядом, остальные красным.</summary>
        static Color Wrath(EnemyDef d)
        {
            switch (d.Body)
            {
                case Body.Hound: case Body.Salamander: case Body.Cinder: case Body.Stoker: case Body.Dragon: case Body.Pyro: case Body.Smith: return new Color(1f, 0.62f, 0.22f, 1);
                case Body.Spirit: case Body.Yeti: case Body.FrostLord: return new Color(0.68f, 0.92f, 1f, 1);
                case Body.Skeleton: case Body.BoneArcher: case Body.BoneMage: case Body.GraveGuard: case Body.Ghost: case Body.Butcher: case Body.Necro: return new Color(0.55f, 1f, 0.72f, 1);
                case Body.Scorpion: case Body.King: case Body.Cactus: return new Color(0.72f, 1f, 0.36f, 1);
                default: return d.Land == 2 ? new Color(0.68f, 0.92f, 1f, 1) : d.Land == 4 ? new Color(1f, 0.62f, 0.22f, 1) : new Color(1f, 0.50f, 0.40f, 1);
            }
        }

        struct Swung { public Enemy By; public V2 Dir; public float In; }
        readonly List<Swung> swung = new List<Swung>();

        /// <summary>Враг замахнулся: дуга пройдёт в миг удара, даже если отряд успел отскочить. armed — в руке оружие, за ним и так тянется лента.</summary>
        public void Swing(Enemy by, V2 dir, float toHit, bool armed)
        {
            if (armed || by.Def.Shoots || by.Def.Pots > 0) return;
            Way way = WayOf(by.Def.Body);
            if (way == Way.Blade || way == Way.Fist || way == Way.Claw && by.Def.Radius > 0.6f) swung.Add(new Swung { By = by, Dir = dir, In = toHit - 0.04f });
        }

        void Swings(float dt)
        {
            for (int i = swung.Count - 1; i >= 0; i--)
            {
                Swung s = swung[i];
                s.In -= dt;
                if (s.In > 0) { swung[i] = s; continue; }
                swung.RemoveAt(i);
                if (!s.By.Alive || s.By.Frozen > 0) continue;
                float size = Mathf.Clamp(0.62f + s.By.Def.Radius * 0.55f, 0.75f, 1.9f);
                Color c = Wrath(s.By.Def);
                Slash(s.By.Pos + s.Dir * (s.By.Def.Radius * 0.4f), s.Dir, new Color(c.r, c.g, c.b, 0.8f), size, R < 0.5f);
            }
        }

        /// <summary>Обычный удар или выстрел врага дошёл до героя.</summary>
        public void Maul(Enemy by, Actor body, V2 at)
        {
            V2 dir = (at - by.Pos).Norm;
            float big = by.Def.Boss ? 1.5f : Mathf.Clamp(0.72f + by.Def.Radius * 0.35f, 0.8f, 1.2f), tall = body.Tall;
            Vector3 mid = Gfx.W(at - dir * 0.15f, Mathf.Min(1.6f, tall * 0.58f));
            Color c = Wrath(by.Def);
            if (by.Def.Shoots || by.Def.Pots > 0) { Pierce(by, body, at, dir, mid, big); return; }
            switch (WayOf(by.Def.Body))
            {
                case Way.Fangs:
                    Bite(mid, 0.80f * big, Color.Lerp(Color.white, c, 0.22f));
                    Sparks(mid, dir, c, 6);
                    break;
                case Way.Claw:
                    Trace(Bloom.Claw, mid, 0.74f * big, R < 0.5f ? 40 : 140, c, 0.26f);
                    Sparks(mid, dir, c, 5);
                    break;
                case Way.Sting:
                    Trace(Bloom.Horn, mid, 0.55f * big, R * 90, c, 0.2f);
                    for (int i = 7; i > 0; i--) Bits.Emit(Particles.Glow, Particles.Pose.Camera, mid, Around(1f + R * 1.4f, 1.2f + R * 1.8f), 0.5f + R * 0.3f, 0.13f + R * 0.08f, 0.03f, c, Fade(c, 0.6f), false, 7, 0.6f);
                    break;
                case Way.Fist:
                    Trace(Bloom.Horn, mid, 0.72f * big, R * 90, c, 0.2f);
                    Grow(Bloom.Rock, at, 0.62f * big, 0.62f * big, 0.5f, 0);
                    Dust(Gfx.W(at, 0.1f), new Color(0.75f, 0.66f, 0.55f, 1), 5, 1.4f, 0.6f);
                    break;
                case Way.Blade:
                    Cut(mid, 0.68f * big, R < 0.5f ? 48 : -48, c);
                    Sparks(mid, dir, c, 5);
                    break;
                default:
                    Trace(Bloom.Horn, mid, 0.70f * big, R * 90, c, 0.22f);
                    Dust(Gfx.W(at, 0.1f), new Color(0.80f, 0.72f, 0.60f, 1), 4, 1.3f, 0.5f);
                    break;
            }
        }

        /// <summary>Попадание снаряда: стрела застревает, волшебство расцветает стихией вокруг героя.</summary>
        void Pierce(Enemy by, Actor body, V2 at, V2 dir, Vector3 mid, float big)
        {
            Color c = ShotColor(by.Def.Id);
            Trace(Bloom.Horn, mid, 0.5f * big, R * 90, c, 0.2f);
            switch (by.Def.Body)
            {
                case Body.Bowman: case Body.Robber: case Body.Hunter: case Body.BoneArcher: case Body.ImpArcher: case Body.Cactus:
                    Stick(by.Def.Id, null, at, 0.4f, body, dir, 1.4f);
                    Sparks(mid, dir, c, 4);
                    break;
                case Body.Spirit: case Body.FrostLord:
                    Grow(Bloom.Ice, at, 0.62f * big, 0.72f * big, 0.5f, 0);
                    Dust(Gfx.W(at, 0.15f), new Color(0.85f, 0.95f, 1f, 1), 4, 1.3f, 0.6f);
                    break;
                case Body.Cinder: case Body.Salamander: case Body.Pyro: case Body.Dragon: Grow(Bloom.Flame, at, 0.60f * big, 0.80f * big, 0.42f, 40); break;
                case Body.Ghost: case Body.BoneMage: case Body.Necro: Grow(Bloom.Soul, at, 0.62f * big, 0.80f * big, 0.45f, 420); break;
                case Body.Djinn: Grow(Bloom.Swirl, at, 0.62f * big, 0.9f * big, 0.45f, -620); break;
                default: Sparks(mid, dir, c, 6); break;
            }
        }

        /// <summary>Верхняя и нижняя челюсть сходятся на том, кого укусили.</summary>
        void Bite(Vector3 at, float size, Color bone)
        {
            float tip = -14 + R * 28;
            Trace(Bloom.Fangs, at, size, tip, bone, 0.26f);
            Trace(Bloom.Fangs, at, size * 0.82f, tip + 180, bone, 0.26f);
        }

        void Sparks(Vector3 at, V2 dir, Color c, int n)
        {
            Vector3 way = new Vector3(dir.x, 0, dir.y);
            for (int i = 0; i < n; i++) Bits.Emit(Particles.Spark, Particles.Pose.Along, at, way * (1 + R * 2) + Around(1.2f, 0.8f + R * 1.4f), 0.24f + R * 0.16f, 0.2f, 0.04f, Color.white, Fade(c, 0.6f), true, 3);
        }

        /// <summary>Клыки сходятся и держат, вспышка от рогов раскрывается и тает.</summary>
        void Snap(Blow b, float k)
        {
            if (b.Kind == Bloom.Fangs)
            {
                // раскрыты, щёлкают, держат два кадра и схлопываются в линию
                float shut = Mathf.Clamp01(k / 0.42f), gone = 1 - Mathf.Clamp01((k - 0.70f) / 0.30f), gap = 0.72f * (1 - shut * shut) - 0.06f;
                b.T.rotation = b.Tilt;
                b.T.position = b.At + b.Tilt * new Vector3(0, gap * b.Wide, 0);
                b.T.localScale = new Vector3(b.Wide * (0.8f + 0.2f * shut), b.Wide * Mathf.Max(0.02f, gone), b.Wide);
                return;
            }
            float open = Mathf.Clamp01(k * 3), thin = 1 - Mathf.Clamp01((k - 0.35f) / 0.65f);
            b.T.rotation = b.Tilt;
            b.T.localScale = Vector3.one * (b.Wide * (0.35f + 0.65f * open) * (0.25f + 0.75f * thin));
        }
    }
}
