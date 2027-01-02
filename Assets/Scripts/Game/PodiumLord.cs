using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Босс на помосте в окне Башни: тот, кто ждёт на выбранном этаже, стоит среди своей земли, рычит и бьёт по воздуху.
    /// Босс, которого отряд ещё не победил на карте, виден только тенью.
    /// </summary>
    public partial class Podium
    {
        /// <summary>Какого роста босс на помосте, сколько места в кадре ему нужно в высоту и в ширину и как он повёрнут.</summary>
        struct Stature
        {
            public float High, Room, Wide, Turn;
            public Stature(float high, float room, float wide, float turn) { High = high; Room = room; Wide = wide; Turn = turn; }
        }

        static Stature StatureOf(Body b)
        {
            switch (b)
            {
                case Body.Bear: return new Stature(2.5f, 3.1f, 4.0f, 24);
                case Body.Golem: return new Stature(2.7f, 3.2f, 3.9f, 16);
                case Body.FrostLord: return new Stature(3.1f, 3.5f, 3.3f, 14);
                case Body.King: return new Stature(2.3f, 2.9f, 4.3f, 20);
                case Body.Dragon: return new Stature(2.9f, 3.3f, 4.5f, 26);
                default: return new Stature(3.0f, 3.95f, 3.3f, 14);
            }
        }

        static readonly Color Unknown = new Color(0.09f, 0.08f, 0.15f, 1), Murk = new Color(0.16f, 0.14f, 0.28f, 0.55f);
        /// <summary>Слева в окне стоит башня с этажами, поэтому босс сдвинут вправо на эту часть ширины экрана.</summary>
        const float LordAside = 0.085f;

        readonly Dictionary<string, Actor> lords = new Dictionary<string, Actor>();
        Actor lord;
        Stature pose;

        public bool LordShown { get { return now != null && now == lord; } }

        /// <summary>known — отряд его уже побеждал.</summary>
        public void ShowLord(EnemyDef d, bool known, Color light)
        {
            if (!LordShown) Vacate();
            if (casket != null) { casket.Hide(); casket = null; }
            Dwell(d.Land);
            root.gameObject.SetActive(true);
            foreach (var kv in actors) kv.Value.Go.SetActive(false);
            foreach (var kv in lords) if (kv.Key != d.Id) kv.Value.Go.SetActive(false);
            pose = StatureOf(d.Body);
            Actor a;
            if (!lords.TryGetValue(d.Id, out a))
            {
                Look look = Models.Enemy(d);
                lords[d.Id] = a = new Actor(look, pose.High / Mathf.Max(0.5f, look.Model.Height), root, d.Id, true);
            }
            a.Go.SetActive(true);
            glow = light;
            shown = null;
            shows = false;
            dawn = null;
            dawnFor = near = gaze = gazeWant = 0;
            a.Gild(known ? Color.white : Unknown, known ? Color.clear : Murk);
            if (a != now)
            {
                Demo.Clear();
                fx.Clear(at);
                a.Face(new V2(0, -1));
                a.Reborn(false);
                turn = pose.Turn + 26;
                turnWant = pose.Turn;
                blow = 0.6f;
                a.Act("Roar", 0.5f);
            }
            lord = now = a;
            tall = pose.Room;
            strikeIn = 4.5f;
            Widen(true);
            Backlight(pose.High * 0.55f);
        }

        void LordAway()
        {
            lord.Go.SetActive(false);
            lord = null;
            Widen(false);
        }

        /// <summary>Под большого помост шире, а чаши с огнём стоят дальше.</summary>
        void Widen(bool big)
        {
            stand.localScale = big ? new Vector3(1.32f, 1, 1.32f) : Vector3.one;
            for (int i = 0; i < 2; i++) braziers[i].localPosition = new Vector3((i * 2 - 1) * (big ? 2.5f : 2.15f), -0.6f, big ? 1.7f : 0.9f);
        }
    }
}
