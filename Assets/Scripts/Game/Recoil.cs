using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Каким ударом достали: от каждого тело гнётся по-своему.</summary>
    public enum Knock { Push, Cut, Smash, Stab, Blast, Whirl }

    /// <summary>
    /// Как тело принимает удар. Клип боли один на всех двуногих и почти незаметен, а посреди замаха не играет вовсе,
    /// поэтому сверху ложится живой отклик на пружинах: меч разворачивает плечи, молот складывает пополам и подгибает колени,
    /// копьё и стрела откидывают назад, заклинание выгибает дугой, вихрь закручивает. Голова и руки запаздывают за грудью.
    /// Чем больше тело, тем меньше оно гнётся. Зверям достаётся крен всего тела: свои клипы боли у них уже есть.
    /// </summary>
    public partial class Actor
    {
        /// <summary>Частота пружины и её вязкость: вершина через 0,1 с после удара, покой через две трети секунды с одним мягким отмахом.</summary>
        const float SwayRate = 12f, SwayCalm = 0.5f, SwayPeak = 0.546f;
        const float MostSway = 58, MostSink = 44, MostFling = 74;

        int waist = -1, chestBone = -1, neck = -1, armL = -1, armR = -1, elbowL = -1, elbowR = -1, thighL = -1, thighR = -1, shinL = -1, shinR = -1, soleL = -1, soleR = -1;
        float leg, armSide = 1;
        bool limber, swaying;
        /// <summary>Поворот груди в осях тела: x — вперёд-назад, y — вокруг себя, z — набок. В градусах.</summary>
        Vector3 sway, swaySpeed;
        float sink, sinkSpeed, fling, flingSpeed;
        bool turnLeft;

        /// <summary>Чем бьёт герой, питомец или снаряд из события удара. Незнакомых судят по виду урона.</summary>
        public static Knock Manner(string by, DamageType type)
        {
            switch (by)
            {
                case "grom": case "stone": return Knock.Smash;
                case "iskra": case "bulat": case "cub": case "owl": return Knock.Cut;
                case "yara": case "pup": case "mosol": return Knock.Stab;
                case "vikhr": return Knock.Whirl;
                default: return type == DamageType.Melee ? Knock.Cut : type == DamageType.Ranged ? Knock.Stab : Knock.Blast;
            }
        }

        void ReadyRecoil()
        {
            waist = model.Find("Abdomen"); chestBone = model.Find("Chest"); neck = model.Find("Neck");
            armL = model.Find("UpperArm.L"); armR = model.Find("UpperArm.R"); elbowL = model.Find("LowerArm.L"); elbowR = model.Find("LowerArm.R");
            thighL = model.Find("UpperLeg.L"); thighR = model.Find("UpperLeg.R"); shinL = model.Find("LowerLeg.L"); shinR = model.Find("LowerLeg.R"); soleL = model.Find("Foot.L"); soleR = model.Find("Foot.R");
            limber = waist >= 0 && spine >= 0 && chestBone >= 0 && skull >= 0 && armL >= 0 && armR >= 0 && thighL >= 0 && thighR >= 0 && shinL >= 0 && shinR >= 0 && soleL >= 0 && soleR >= 0;
            if (!limber) return;
            leg = model.Bones[shinL].At.magnitude + model.Bones[soleL].At.magnitude;
            armSide = Mathf.Sign(Stood(armL).x);
        }

        /// <summary>Где кость стоит в теле, пока никто не двигается.</summary>
        Vector3 Stood(int i)
        {
            Vector3 p = Vector3.zero;
            for (; i >= 0; i = model.Bones[i].Parent) p = model.Bones[i].At + model.Bones[i].Rest * p;
            return p;
        }

        /// <summary>Удар дошёл до тела. push — куда он толкает, длина говорит о силе.</summary>
        void Jolt(V2 push, Knock how)
        {
            float power = push.Len;
            if (power < 0.05f) return;
            V2 way = push.Norm;
            // Человек гнётся во всю силу, йети вдвое слабее, хозяин земли едва вздрагивает
            float give = power * Mathf.Clamp(Mathf.Pow(1.75f / Mathf.Max(0.9f, Tall), 1.35f), 0.16f, 1.15f);
            Vector3 local = Quaternion.Inverse(Quaternion.Euler(0, facing, 0)) * new Vector3(way.x, 0, way.y);
            turnLeft = !turnLeft;
            float side = turnLeft ? 1 : -1, back = 24, twist = 11, over = 0, fold = 0, down = 7, throwArms = 20;
            switch (how)
            {
                case Knock.Cut: back = 22; twist = 40; over = 13; down = 10; throwArms = 32; break;
                case Knock.Smash: back = 4; twist = 8; fold = 44; down = 40; throwArms = 46; break;
                case Knock.Stab: back = 38; twist = 18; down = 6; throwArms = 38; break;
                case Knock.Blast: back = 32; twist = 4; down = 16; throwArms = 62; break;
                case Knock.Whirl: back = 14; twist = 58; over = 9; down = 8; throwArms = 58; break;
            }
            // Верх тела уходит туда, куда толкнули; молот же всегда складывает вперёд
            Vector3 lean = new Vector3(local.z * back + fold, side * twist, -local.x * back + side * over) * give;
            swaySpeed = Shove(swaySpeed, lean);
            sinkSpeed = Mathf.Max(sinkSpeed, down * give * (SwayRate / SwayPeak));
            flingSpeed = Mathf.Max(flingSpeed, throwArms * give * (SwayRate / SwayPeak));
            swaying = true;
        }

        /// <summary>Скорость, с которой пружина как раз дойдёт до нужного угла. Частые удары не складываются в пляску: сильнейший побеждает.</summary>
        static Vector3 Shove(Vector3 speed, Vector3 to)
        {
            Vector3 next = to * (SwayRate / SwayPeak);
            return next.sqrMagnitude > speed.sqrMagnitude ? next : speed + next * 0.35f;
        }

        void CalmRecoil() { sway = swaySpeed = Vector3.zero; sink = sinkSpeed = fling = flingSpeed = 0; swaying = false; }

        void Recoil(float dt)
        {
            if (!swaying || dt <= 0) return;
            float h = Mathf.Min(dt, 0.1f) * 0.25f, pull = SwayRate * SwayRate, drag = 2 * SwayCalm * SwayRate;
            for (int k = 0; k < 4; k++)
            {
                swaySpeed = swaySpeed - (sway * pull + swaySpeed * drag) * h; sway = sway + swaySpeed * h;
                sinkSpeed -= (sink * pull + sinkSpeed * drag) * h; sink += sinkSpeed * h;
                flingSpeed -= (fling * pull * 0.6f + flingSpeed * drag * 0.8f) * h; fling += flingSpeed * h; // руки тяжелее и возвращаются позже
            }
            if (sway.sqrMagnitude < 0.1f && swaySpeed.sqrMagnitude < 4 && Mathf.Abs(sink) < 0.2f && Mathf.Abs(sinkSpeed) < 2 && Mathf.Abs(fling) < 0.3f && Mathf.Abs(flingSpeed) < 3) { CalmRecoil(); return; }
            if (!limber) return;
            float size = sway.magnitude;
            Vector3 bend = size > MostSway ? sway * (MostSway / size) : sway, late = swaySpeed * 0.022f;
            Tilt(waist, bend * 0.30f);
            Tilt(spine, bend * 0.34f);
            Tilt(chestBone, bend * 0.36f);
            if (neck >= 0) Tilt(neck, bend * 0.18f - late * 0.4f);
            Tilt(skull, bend * 0.30f - late * 0.6f);
            float wide = Mathf.Clamp(fling, -10, MostFling);
            Tilt(armL, new Vector3(0, 0, armSide * wide) - bend * 0.35f - late * 0.5f);
            Tilt(armR, new Vector3(0, 0, -armSide * wide) - bend * 0.35f - late * 0.5f);
            // Колени: бедро вперёд, голень назад, стопа остаётся ровной, таз опускается
            float knee = Mathf.Clamp(sink, 0, MostSink);
            if (knee < 0.5f) return;
            Vector3 up = new Vector3(-knee, 0, 0), down = new Vector3(2 * knee, 0, 0);
            Tilt(thighL, up); Tilt(shinL, down); Tilt(soleL, up);
            Tilt(thighR, up); Tilt(shinR, down); Tilt(soleR, up);
            root.y -= leg * (1 - Mathf.Cos(knee * Mathf.Deg2Rad)) / Mathf.Max(0.01f, model.RootScale);
        }

        /// <summary>Крен всего тела у тех, у кого нет поясницы: зверя валит от удара набок и назад.</summary>
        Quaternion Heel { get { return swaying && !limber && !dying ? Quaternion.Euler(Mathf.Clamp(sway.x, -30, 30) * 0.55f, Mathf.Clamp(sway.y, -30, 30) * 0.25f, Mathf.Clamp(sway.z, -30, 30) * 0.75f) : Quaternion.identity; } }

        /// <summary>Доворачивает кость вокруг осей тела, а не её собственных. turn — ось и угол в градусах разом.</summary>
        void Tilt(int bone, Vector3 turn)
        {
            float angle = turn.magnitude;
            if (angle < 0.05f) return;
            float half = angle * 0.5f * Mathf.Deg2Rad, s = Mathf.Sin(half) / angle;
            var d = new Quaternion(turn.x * s, turn.y * s, turn.z * s, Mathf.Cos(half));
            Quaternion parent = Quaternion.identity;
            for (int p = model.Bones[bone].Parent; p >= 0; p = model.Bones[p].Parent) parent = Pose(p) * parent;
            SetPose(bone, Quaternion.Inverse(parent) * d * parent * Pose(bone));
        }
    }
}
