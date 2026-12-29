using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Удары великанов и здоровяков: у голема, йети, Хозяина Стужи, громилы, мясника и прочих свои движения (art/brutes.py, art/hulks.py),
    /// и кулак, секира или дубина правда доходят до земли.
    /// Здесь то, что при этом делается с землёй. Место берётся у самой руки или лезвия, поэтому след всегда там, куда пришёлся удар.
    /// </summary>
    public partial class Fx
    {
        struct Heft { public Enemy By; public Actor Body; public V2 Dir; public float In; }
        readonly List<Heft> hefts = new List<Heft>();

        /// <summary>Земля вздрогнула: где, как широко легла трава и как сильно качнуть камеру.</summary>
        public System.Action<V2, float, float> Pounded;

        /// <summary>Великан замахнулся: через toHit секунд удар дойдёт до земли.</summary>
        public void Heave(Enemy by, Actor body, V2 dir, float toHit)
        {
            if (by.Def.Body == Ember.Core.Body.Necro && by.Def.Shoots) Call(by, dir, toHit);
            if (body != null && Grounded(body.Doing)) hefts.Add(new Heft { By = by, Body = body, Dir = dir, In = toHit });
        }

        /// <summary>Герой замахнулся: молот, большой меч, копьё сверху и посох тоже доходят до земли.</summary>
        public void Smite(Actor body, V2 dir, float toHit) { if (Dents(body.Doing)) hefts.Add(new Heft { Body = body, Dir = dir, In = toHit }); }

        static bool Dents(string move)
        {
            switch (move)
            {
                case "Crack": case "Sunder": case "Swoop": case "Thunder":
                case "Spike": case "Hail": case "Sow": case "Eruption": return true; // посох: навершием или древком
                default: return false;
            }
        }

        static bool Grounded(string move)
        {
            switch (move)
            {
                case "Crush": case "Backhand": case "Rake": case "Clasp": case "Cleave": case "Reap":
                case "Hack": case "Clobber": case "Anvil": case "Stoke": case "Mace": case "Yank": case "Backhack": case "Punt": case "Pendulum": case "Carve": case "Paw": return true;
                default: return false;
            }
        }

        void Hefts(float dt)
        {
            for (int i = hefts.Count - 1; i >= 0; i--)
            {
                Heft b = hefts[i];
                b.In -= dt;
                if (b.In > 0) { hefts[i] = b; continue; }
                hefts.RemoveAt(i);
                if (b.By == null) { if (Dents(b.Body.Doing)) Smote(b); }
                else if (b.By.Alive && !b.Body.Frozen && Grounded(b.Body.Doing)) Land(b);
            }
        }

        /// <summary>След от оружия героя: комья и пыль, а от прыжка с молотом ещё и вставшие плиты. Камера не вздрагивает: такие удары идут каждую секунду.</summary>
        void Smote(Heft b)
        {
            string move = b.Body.Doing;
            V2 at = Reach(b.Body, 0, move == "Hail" || move == "Sow" ? 0 : 0.9f);
            bool all = move == "Thunder";
            if (move == "Spike" || move == "Hail") Shine(at, move == "Hail" ? 9 : 4, 2.2f);
            else if (move == "Eruption") Sparked(at);
            if (all) Sprout("big_dent", at, Quaternion.Euler(0, R * 360, 0), 0, 0.85f, 0.6f);
            Clods(at, all ? 0.7f : 0.3f, all ? 9 : 4, all ? 5 : 3.2f);
            Dust(Gfx.W(at, 0.1f), GameRoot.DustColor(at), all ? 7 : 3, all ? 2.6f : 1.5f, all ? 1f : 0.6f);
            Pounded(at, all ? 1.1f : 0.5f, all ? 0.18f : 0);
        }

        void Land(Heft b)
        {
            float big = b.By.Def.Scale * b.Body.Grown;
            V2 way = new V2(b.Dir.y, -b.Dir.x); // вправо от того, кто бьёт
            switch (b.Body.Doing)
            {
                case "Crush":
                    V2 at = Reach(b.Body, 0, 1);
                    Sprout("big_dent", at, Quaternion.Euler(0, R * 360, 0), 0, 0.72f * big, 0.6f);
                    Clods(at, 0.6f * big, 8, 5);
                    Dust(Gfx.W(at, 0.1f), GameRoot.DustColor(at), 7, 2.8f, 1.1f);
                    Pounded(at, 0.95f * big, 0.3f);
                    break;
                case "Backhand":
                    Swept(b.By.Pos + b.Dir * (b.By.Def.Radius + 0.35f), b.Dir, way * -1, false);
                    Pounded(b.By.Pos + b.Dir * (b.By.Def.Radius + 0.7f), 0.9f * big, 0.12f);
                    break;
                case "Rake":
                case "Clasp":
                    at = Reach(b.Body, 0, 1);
                    Clods(at, 0.4f * big, 5, 3.6f);
                    Dust(Gfx.W(at, 0.15f), GameRoot.DustColor(at), 4, 2, 0.7f);
                    Pounded(at, 0.7f * big, 0.08f);
                    break;
                case "Cleave":
                    at = Reach(b.Body, 0, 0.72f);
                    for (int i = 0; i < 3; i++) Sprout("hit_ice", at + b.Dir * (0.75f * i) + way * ((i % 2 - 0.5f) * 0.35f), Quaternion.Euler(0, R * 360, 0), i * 0.05f, (0.95f - 0.17f * i) * big * 0.8f, ThornStand);
                    Clods(at, 0.55f * big, 8, 5);
                    Shine(at, 9, 3);
                    Pounded(at, 0.9f * big, 0.3f);
                    break;
                case "Reap":
                    at = b.By.Pos + b.Dir * (b.By.Def.Radius + 0.5f);
                    Swept(at, b.Dir, way * -1, false);
                    Shine(at, 7, 2.2f);
                    Pounded(at, 0.95f * big, 0.12f);
                    break;
                // Здоровяки, см. art/hulks.py: сверху оружие входит в землю, понизу сметает с неё пыль
                case "Clobber":
                case "Anvil":
                case "Stoke":
                    at = Reach(b.Body, 0, 0.92f);
                    Sprout("big_dent", at, Quaternion.Euler(0, R * 360, 0), 0, 0.46f * big, 0.45f);
                    Clods(at, 0.4f * big, 6, 4);
                    Dust(Gfx.W(at, 0.1f), GameRoot.DustColor(at), 5, 2.4f, 0.9f);
                    if (b.Body.Doing != "Clobber") Sparked(at);
                    Pounded(at, 0.6f * big, 0.2f);
                    break;
                case "Hack":
                case "Mace":
                case "Yank":
                    at = Reach(b.Body, b.Body.Doing == "Yank" ? 1 : 0, 0.9f);
                    Clods(at, 0.3f * big, 5, 3.4f);
                    Dust(Gfx.W(at, 0.12f), GameRoot.DustColor(at), 4, 1.8f, 0.7f);
                    Pounded(at, 0.5f * big, 0.08f);
                    break;
                case "Punt":
                case "Pendulum":
                case "Carve":
                    Swept(b.By.Pos + b.Dir * (b.By.Def.Radius + 0.3f), b.Dir, way * -1, false);
                    Pounded(b.By.Pos + b.Dir * (b.By.Def.Radius + 0.6f), 0.65f * big, 0.1f);
                    break;
                case "Backhack":
                case "Paw":
                    Swept(b.By.Pos + b.Dir * (b.By.Def.Radius + 0.3f), b.Dir, way, false);
                    Pounded(b.By.Pos + b.Dir * (b.By.Def.Radius + 0.6f), 0.6f * big, 0.08f);
                    break;
            }
        }

        /// <summary>Удар по площади. Голем и звери ломают землю, Хозяин Стужи вгоняет в неё секиру, и вокруг встаёт лёд, дракон прожигает, некромант вскрывает печать.</summary>
        public void Slammed(Enemy by, V2 at, float radius)
        {
            Body body = by != null ? by.Def.Body : Body.Bear;
            if (body == Body.FrostLord)
            {
                Sprout("big_frost", at, Quaternion.Euler(0, R * 360, 0), 0, radius / 3, 0.8f);
                Clods(at, radius * 0.5f, 12, 6);
                Shine(at, 16, 4.5f);
            }
            else if (body == Body.Necro) Knell(at, radius);
            else Upheave(at, radius, body == Body.Dragon);
        }

        /// <summary>Искры из-под раскалённого молота.</summary>
        void Sparked(V2 at)
        {
            for (int i = 0; i < 9; i++)
                Bits.Emit(Particles.Spark, Particles.Pose.Camera, Gfx.W(at, 0.2f), Around(2.2f + R * 2.4f, 2 + R * 2.5f), 0.35f + R * 0.3f, 0.22f, 0.03f, new Color(1f, 0.82f, 0.4f, 1f), new Color(1f, 0.35f, 0.08f, 0), true, 10, 0.6f);
        }

        /// <summary>Ледяные блёстки брызжут вверх.</summary>
        void Shine(V2 at, int count, float up)
        {
            for (int i = 0; i < count; i++)
                Bits.Emit(Particles.Spark, Particles.Pose.Camera, Gfx.W(at, 0.3f), Around(2 + R * 2, up * (0.5f + R * 0.6f)), 0.45f + R * 0.35f, 0.3f, 0.04f, new Color(0.78f, 0.95f, 1f, 0.95f), new Color(0.45f, 0.8f, 1f, 0), true, 9, 0.8f);
        }

        /// <summary>Где на земле сейчас кулак или лезвие: along — доля от запястья до острия.</summary>
        static V2 Reach(Actor body, int hand, float along)
        {
            Vector3 root, tip;
            if (!body.Blade(hand, out root, out tip)) return new V2(body.Go.transform.position.x, body.Go.transform.position.z);
            Vector3 p = root + (tip - root) * along;
            return new V2(p.x, p.z);
        }
    }
}
