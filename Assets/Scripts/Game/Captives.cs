using System;
using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Пленники в клетках. Пока отряд далеко или на клетке замок, герой сидит на полу без оружия, обняв колени.
    /// Подошёл отряд: вскакивает, дёргает прутья и машет рукой наружу. Клетку сломали: выпрыгивает уже с оружием,
    /// новый герой радуется, пока его не представят, а второй такой же бежит к отряду и сливается со своим двойником.
    /// Клипы Pine и Plead делает art/captives.py, сами клетки ломает Thicket.
    /// </summary>
    public class Captives
    {
        enum Way { Held, Out, Home, Gone }

        class Captive
        {
            public Enemy Cage;
            public Actor Walls, Body;
            public Transform Chain;
            public Clip Pine, Plead;
            public Way Way;
            /// <summary>Такого героя ещё не было: его сейчас представят.</summary>
            public bool Fresh, Judged;
            /// <summary>Up — насколько он уже у прутьев, Beat — время клипа Plead, Age — сколько секунд он на свободе.</summary>
            public float Up, Beat, Age;
            public V2 At, From, To, Dir;
            public string Id { get { return Cage.Def.Hero; } }
        }

        /// <summary>С какого расстояния пленник замечает отряд.</summary>
        const float Notices = 7f;
        const float Size = 0.86f, Floor = 0.13f, HopTime = 0.46f, RunSpeed = 7f;
        /// <summary>Где сидит и где стоит, держась за прутья: вниз по экрану от середины клетки. Хват в клипе рассчитан на это.</summary>
        const float SitsAt = 0.24f, StandsAt = -0.36f;
        /// <summary>Когда в клипе Plead он дёргает прутья на себя.</summary>
        static readonly float[] pulls = { 0.17f, 0.51f, 0.85f };

        readonly World world;
        readonly Fx fx;
        readonly Sfx sfx;
        readonly Transform stage;
        readonly Func<string, bool> awaits;
        readonly List<Captive> all = new List<Captive>();
        /// <summary>Освобождённый добежал до своих.</summary>
        public Action<V2> OnJoin;

        /// <summary>awaits отвечает, ждёт ли герой своего выхода на постамент.</summary>
        public Captives(World world, Fx fx, Sfx sfx, Transform stage, Func<string, bool> awaits) { this.world = world; this.fx = fx; this.sfx = sfx; this.stage = stage; this.awaits = awaits; }

        /// <summary>Клетку поставили на сцену: в ней кто-то сидит.</summary>
        public void Settle(Enemy e, Actor walls)
        {
            Look look = Models.Hero(e.Def.Hero);
            var c = new Captive { Cage = e, Walls = walls, Body = new Actor(look, Size, stage, "captive"), Pine = look.Model.Clips.Get("Pine"), Plead = look.Model.Clips.Get("Plead") };
            if (world.Locked(e)) { c.Chain = Gfx.Make("lock", Models.Lock, Gfx.Lit, stage).transform; c.Chain.position = Gfx.W(e.Pos); }
            Jail(c);
            all.Add(c);
        }

        void Jail(Captive c)
        {
            c.Way = Way.Held;
            c.Up = c.Beat = c.Age = 0;
            c.Judged = c.Fresh = false;
            c.Body.Dress(c.Body.Look.Captive, null);
            c.Body.Floor = Floor;
        }

        Captive Of(Enemy e) { foreach (var c in all) if (c.Cage == e) return c; return null; }

        /// <summary>По клетке ударили. Отлетел кусок решётки: пленник подпрыгивает от радости.</summary>
        public void Struck(Enemy e, int off)
        {
            Captive c = Of(e);
            if (c == null || off <= 0 || e.Hp <= 0) return;
            c.Body.Hop(0.3f, 0.2f);
            c.Body.Smile(0.6f);
        }

        /// <summary>Клетки больше нет.</summary>
        public void Free(Enemy e)
        {
            Captive c = Of(e);
            if (c == null || c.Way != Way.Held) return;
            c.Way = Way.Out;
            c.Age = 0;
            c.Judged = false;
            c.From = c.To = c.At;
        }

        /// <summary>Герой ещё у клетки и сам бежит к отряду.</summary>
        public bool Comes(string id) { foreach (var c in all) if ((c.Way == Way.Out || c.Way == Way.Home) && c.Id == id) return true; return false; }

        /// <summary>Нового героя уже записали в отряд, но он пока стоит у клетки.</summary>
        public bool Lingers(string id) { foreach (var c in all) if (c.Way == Way.Out && c.Id == id && New(id)) return true; return false; }

        bool New(string id) { return world.CopiesOf(id) <= 1 && awaits(id); }

        public void Tick(float dt, float time, V2 eye, Spots spots)
        {
            foreach (var c in all)
            {
                if (c.Way == Way.Gone)
                {
                    if (!c.Cage.Alive) continue;
                    c.Body.Reborn(true);
                    Jail(c);
                }
                if (c.Way == Way.Held) Hold(c, dt, time, eye);
                else if (c.Way == Way.Out) Leap(c, dt, time, spots);
                else Join(c, dt, time, spots);
            }
        }

        void Hold(Captive c, float dt, float time, V2 eye)
        {
            Enemy e = c.Cage;
            bool shown = e.Alive && c.Walls.Go.activeSelf && Mathf.Abs(e.Pos.x - eye.x) < 11, locked = world.Locked(e);
            if (c.Body.Go.activeSelf != shown) c.Body.Go.SetActive(shown);
            if (c.Chain != null)
            {
                if (c.Chain.gameObject.activeSelf != (shown && locked)) c.Chain.gameObject.SetActive(shown && locked);
                if (!locked)
                {
                    if (shown) { fx.Burst(Gfx.W(e.Pos, 1.2f), MeshKit.Hex(0xE8A33A), 14, 4f, 0.16f); sfx.Play("snap", e.Pos, 1.4f); }
                    UnityEngine.Object.Destroy(c.Chain.gameObject);
                    c.Chain = null;
                }
            }
            if (!shown) { c.Up = c.Beat = 0; return; }
            bool sees = !locked && !world.Dead && V2.Dist(e.Pos, world.Pos) < Notices;
            c.Up = Mathf.MoveTowards(c.Up, sees ? 1 : 0, dt * 3.2f);
            float u = c.Up * c.Up * (3 - 2 * c.Up), was = c.Beat;
            c.At = e.Pos + new V2(0, Mathf.Lerp(SitsAt, StandsAt, u));
            c.Beat = sees ? c.Beat + dt : 0;
            if (sees && c.Plead != null)
                foreach (float at in pulls)
                    if (Mathf.Repeat(was, c.Plead.Time) < at && Mathf.Repeat(c.Beat, c.Plead.Time) >= at) c.Walls.Kick(new V2(0, 0.06f)); // клетка ходит ходуном
            c.Body.Tick(dt, c.At, new V2(0, -1), false, 0, time, true, sees ? c.Plead : c.Pine);
        }

        void Leap(Captive c, float dt, float time, Spots spots)
        {
            if (!c.Judged)
            {
                c.Judged = true;
                c.Fresh = New(c.Id);
                c.To = c.Fresh ? Clear(c.Cage.Pos, c.Id) : Toward(c.Cage.Pos, Goal(c));
                c.Dir = (c.To - c.From).Norm;
                if (!c.Body.Go.activeSelf) { c.Way = Way.Gone; return; } // клетку сломали там, где её не видно
                c.Body.Dress(c.Body.Look.Dressed, null);
                c.Body.Hop(HopTime, 0.85f);
                c.Body.Cheer();
                c.Body.Smile(1.6f);
                fx.Rise(Gfx.W(c.From, 0.5f), new Color(1f, 0.9f, 0.55f, 1f), 14, 0.5f);
            }
            float was = c.Age;
            c.Age += dt;
            float k = Mathf.Clamp01(c.Age / HopTime);
            c.At = c.From + (c.To - c.From) * k;
            c.Body.Floor = Floor * (1 - k);
            if (was < HopTime && c.Age >= HopTime)
            {
                fx.Dust(Gfx.W(c.At, 0.1f), GameRoot.DustColor(c.At), 6, 1.5f, 0.7f);
                sfx.Play("land", c.At, 1.25f, 0.45f);
            }
            if (c.Age >= HopTime)
            {
                V2 to = c.Fresh ? new V2(0, -1) : Goal(c) - c.At;
                if (to.SqrLen > 0.01f) c.Dir = to.Norm;
                if (c.Fresh && !awaits(c.Id)) { Leave(c); return; } // его уже представляют
                if (!c.Fresh && c.Age > HopTime + 0.35f) c.Way = Way.Home;
            }
            c.Body.Tick(dt, c.At, c.Dir, false, 0, time, false, c.Body.Stand);
            spots.Add(c.At, 0.55f);
        }

        void Join(Captive c, float dt, float time, Spots spots)
        {
            c.Age += dt;
            V2 to = Goal(c) - c.At;
            float left = to.Len;
            if (left < 0.75f || left > 25 || c.Age > 5 || world.Dead)
            {
                if (left < 0.75f && OnJoin != null) OnJoin(Goal(c));
                Leave(c);
                return;
            }
            c.Dir = to.Norm;
            c.At = c.At + c.Dir * Mathf.Min(left, RunSpeed * dt);
            c.Body.Tick(dt, c.At, c.Dir, true, RunSpeed, time, false);
            spots.Add(c.At, 0.55f);
        }

        static void Leave(Captive c) { c.Way = Way.Gone; c.Body.Go.SetActive(false); }

        /// <summary>К кому бежит: к такому же герою, если он в отряде, иначе к ведущему.</summary>
        V2 Goal(Captive c)
        {
            foreach (var u in world.Party) if (u.Hero.Id == c.Id) return u.Pos;
            return world.Pos;
        }

        static V2 Toward(V2 from, V2 to) { V2 way = to - from; return from + way.Norm * Mathf.Clamp(way.Len - 0.8f, 0.4f, 1.5f); }

        /// <summary>Куда выпрыгнуть, чтобы его было видно и чтобы не встать кому-то на ноги: лучше прямо к камере, иначе вбок, подальше от края карты.</summary>
        V2 Clear(V2 from, string id)
        {
            V2 best = from;
            float most = -1;
            for (int i = -1; i <= 1; i++)
            {
                V2 at = from + (i == 0 ? new V2(0, -1.6f) : new V2(1.4f * i, -1.1f));
                float room = 0.9f, extra = i == 0 ? 0.3f : i * from.x < 0 ? 0.15f : 0;
                foreach (var u in world.Party) if (u.Hero.Id != id && V2.Dist(u.Pos, at) < room) room = V2.Dist(u.Pos, at);
                if (room + extra > most) { most = room + extra; best = at; }
            }
            return best;
        }
    }
}
