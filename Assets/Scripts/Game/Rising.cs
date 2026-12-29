using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Превращение в Титана. Мир замирает, камера опускается к самой земле перед ведущим, земля трескается, камни слетаются
    /// в столб огня, из него встаёт исполин и рычит в лицо игроку. Первый раз на каждом уровне мощи сцена идёт целиком,
    /// потом вдвое короче. Касание её пропускает.
    /// </summary>
    public partial class Hud
    {
        /// <summary>По секундам: камера внизу, исполин показался, встал на землю, зарычал, камера пошла назад, камера на месте.</summary>
        static readonly float[] riseLong = { 0.55f, 0.72f, 1.12f, 1.16f, 2.75f, 3.3f }, riseShort = { 0.36f, 0.3f, 0.62f, 0.64f, 1.35f, 1.8f };

        GameObject riseSheet;
        RectTransform riseTop, riseLow, riseCard;
        CanvasGroup riseLook;
        float[] riseWay;
        float riseAge;

        /// <summary>Идёт превращение в Титана.</summary>
        public bool Rising { get { return riseSheet != null; } }
        public float RiseAge { get { return riseAge; } }
        /// <summary>Когда исполин показался, встал и зарычал.</summary>
        public float RiseBorn { get { return riseWay[1]; } }
        public float RiseLand { get { return riseWay[2]; } }
        public float RiseRoar { get { return riseWay[3]; } }
        public float RiseBack { get { return riseWay[4]; } }
        /// <summary>С какой стороны смотрит камера, в градусах от обычного взгляда.</summary>
        public float RiseSide { get; private set; }
        /// <summary>Какая часть сцены прошла, 0…1.</summary>
        public float RiseAt { get { return Mathf.Clamp01(riseAge / riseWay[5]); } }

        /// <summary>side — с какой стороны встаёт камера, whole — вся сцена или короткая.</summary>
        public void BeginRise(V2 at, float side, bool whole)
        {
            HideToast();
            HideTitle();
            Stick.Release();
            riseAge = 0;
            riseWay = whole ? riseLong : riseShort;
            RiseSide = side;
            FarGoal = at;
            RectTransform area = Sheet("rising", out riseSheet);
            var tap = riseSheet.AddComponent<Button>();
            tap.targetGraphic = riseSheet.GetComponent<Image>();
            tap.transition = Selectable.Transition.None;
            tap.onClick.AddListener(() => { if (riseAge > 0.3f && riseAge < riseWay[4]) riseAge = riseWay[4]; });
            riseTop = Curtain(riseSheet, 1);
            riseLow = Curtain(riseSheet, 0);
            riseCard = Ui.Node("card", area, new Vector2(0.5f, 0), new Vector2(0, whole ? 262 : 222), new Vector2(720, 260));
            riseLook = riseCard.gameObject.AddComponent<CanvasGroup>();
            riseLook.alpha = 0;
            Ui.Pic("glow", riseCard, C, new Vector2(0, 10), new Vector2(1250, 480), new Color(0.05f, 0.03f, 0.03f, 0.9f));
            string name = Lang.T("Мощь Титана").ToUpperInvariant();
            Ui.Label(name, riseCard, C, new Vector2(0, 66), new Vector2(720, 90), Mathf.Min(74, Mathf.FloorToInt(900f / name.Length)), MeshKit.Hex(0xFFD98A));
            Ui.Pic("panel", riseCard, C, new Vector2(0, 17), new Vector2(420, 5), Ui.Ember, 20f);
            if (whole)
            {
                Feat("melee", Blow(world.TitanLevel), -212);
                Feat("armor", "-" + Mathf.RoundToInt(Content.TitanGuard * 100) + "%", 0);
                Feat("clock", Lasts(world.TitanLevel), 212);
            }
            HideWorldUi(true);
        }

        void Feat(string icon, string words, float x)
        {
            Transform chip = Ui.Pic("panel", riseCard, C, new Vector2(x, -36), new Vector2(200, 62), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.92f), 2.2f).transform;
            float w = Ui.Wide(words, 32);
            Ui.Icn(icon, chip, C, new Vector2(-w * 0.5f - 4, 0), 46);
            Ui.Label(words, chip, C, new Vector2(24, 0), new Vector2(w + 14, 48), 32, Color.white);
        }

        void TickRise(float dt)
        {
            if (riseSheet == null) return;
            riseAge += dt;
            float back = Mathf.Clamp01((riseAge - riseWay[4]) / (riseWay[5] - riseWay[4]));
            Far = Smooth(Mathf.Clamp01(riseAge / riseWay[0])) * (1 - Smooth(back));
            float shut = Smooth(Mathf.Clamp01(riseAge / 0.25f)) * (1 - Smooth(back));
            riseTop.anchoredPosition = new Vector2(0, 170 - 110 * shut);
            riseLow.anchoredPosition = new Vector2(0, -170 + 110 * shut);
            float k = Mathf.Clamp01((riseAge - riseWay[3] - 0.22f) / 0.2f);
            riseLook.alpha = k * (1 - Mathf.Clamp01(back * 2));
            riseCard.localScale = Vector3.one * Mathf.Lerp(1.6f, 1, Smooth(k));
            if (back < 1) return;
            Object.Destroy(riseSheet);
            riseSheet = null;
            Far = 0;
            HideWorldUi(false);
        }
    }

    public partial class GameRoot
    {
        int riseStep, riseSeen; // riseSeen — уровень мощи, для которого сцену уже показали целиком
        float riseLit;

        /// <summary>Ведущий становится Титаном: сцена, а если показывать её негде, сразу исполин.</summary>
        void BecomeGiant(V2 at)
        {
            if (hud.WindowOpen || world.InTower || checkup != null)
            {
                giant.Rise(at, world.Party[0].Dir, true);
                shake = 1f;
                hitStop = 0.08f;
                sfx.Play("titan_on");
                return;
            }
            bool whole = riseSeen < world.TitanLevel;
            riseSeen = world.TitanLevel;
            riseStep = 0;
            riseLit = 0;
            hud.BeginRise(at, OpenSide(at, world.Party[0].Dir.x < 0 ? 1 : -1), whole);
            giant.Gather(at, hud.RiseBorn + 0.12f);
            fx.Ring(at, new Color(1f, 0.5f, 0.12f, 1f), 3.2f, 0.45f);
            sfx.Play("titan_end", 1.25f);
            shake = Mathf.Max(shake, 0.45f);
            Actor hero;
            if (heroes.TryGetValue(world.Party[0], out hero)) hero.Act("Raise", hud.RiseBorn * 0.7f);
        }

        /// <summary>На время сцены свои отбегают за спину исполина, чтобы не закрывать его.</summary>
        void StandBack(int i, ref V2 at, ref V2 dir, ref bool moving)
        {
            float a = hud.RiseSide * Mathf.Deg2Rad;
            V2 to = new V2(-Mathf.Sin(a), -Mathf.Cos(a)), wing = new V2(to.y, -to.x), off = at - world.Pos;
            float ahead = off.x * to.x + off.y * to.y, aside = off.x * wing.x + off.y * wing.y;
            float hand = Mathf.Abs(aside) < 0.6f ? (i % 2 == 0 ? 1 : -1) : Mathf.Sign(aside);
            V2 step = to * (Mathf.Min(ahead, -0.5f - 0.35f * i) - ahead) + wing * (hand * Mathf.Max(Mathf.Abs(aside), 1.5f + 0.25f * i) - aside);
            at += step * hud.Far;
            bool returns = hud.RiseAge > hud.RiseBack;
            moving = step.SqrLen > 0.3f && hud.Far > 0.02f && hud.Far < 0.97f;
            if (moving) dir = returns ? step.Norm * -1 : step.Norm;
        }

        /// <summary>Кто-то стоит между камерой и исполином, не ближе from к нему: в сцене его не рисуем.</summary>
        bool InLens(V2 p, float from)
        {
            bool won = hud.Triumphing, there = won && hud.WinTurn > 0.2f; // сначала камера смотрит на павшего, потом на отряд
            if (!won && !hud.Rising || hud.Far < 0.4f) return false;
            if (won && V2.Dist(p, there ? winStand : winFell) < 3) return p.x != winFell.x || p.y != winFell.y; // ни в строю победы, ни над павшим чужих нет
            float a = (there ? winYaw : won ? hud.WinSide : hud.RiseSide) * Mathf.Deg2Rad;
            V2 to = new V2(-Mathf.Sin(a), -Mathf.Cos(a)), off = p - (there ? winStand : won ? winFell : world.Pos);
            float ahead = off.x * to.x + off.y * to.y;
            return ahead > from && ahead < 15 && Mathf.Abs(off.x * to.y - off.y * to.x) < 3;
        }

        /// <summary>Куда повёрнут исполин в сцене: лицом к камере.</summary>
        V2 RiseFace { get { float a = (hud.RiseSide + 180) * Mathf.Deg2Rad; return new V2(Mathf.Sin(a), Mathf.Cos(a)); } }

        void Rise(float dt)
        {
            if (!hud.Rising) return;
            float t = hud.RiseAge;
            V2 at = world.Pos;
            if (riseStep == 0 && t >= hud.RiseLand - 0.42f) { riseStep = 1; sfx.Play("titan_on"); }
            if (riseStep == 1 && t >= hud.RiseBorn) { riseStep = 2; giant.Rise(at, RiseFace, false); shake = Mathf.Max(shake, 0.6f); }
            if (riseStep == 2 && t >= hud.RiseLand)
            {
                riseStep = 3;
                giant.Land(at);
                fx.Dust(Gfx.W(at, 0.1f), DustColor(at), 14, 3.6f, 1.3f);
                shake = 1f;
            }
            if (riseStep == 3 && t >= hud.RiseRoar) { riseStep = 4; riseLit = 0.26f; giant.Body.Act("Roar", riseLit); }
            if (riseStep == 4 && t < hud.RiseBack && (riseLit -= dt) <= 0)
            {
                // Рёв: волна по земле, жар из пасти, враги рядом отшатываются
                riseStep = 5;
                fx.Roar(at, DustColor(at));
                giant.Fume(at, RiseFace);
                shake = 1f;
                foreach (var e in world.Enemies)
                    if (e.Alive && enemies[e.Index] != null && !e.Def.Static && V2.Dist(e.Pos, at) < 7) enemies[e.Index].Kick((e.Pos - at).Norm * (e.Def.Boss ? 0.3f : 0.7f));
            }
        }

        /// <summary>Камера у самой земли смотрит снизу вверх в лицо исполину.</summary>
        void LookUp(float k, float far, float aspect, Vector3 jitter)
        {
            const float open = 44;
            float half = Mathf.Tan(open * 0.5f * Mathf.Deg2Rad), at = hud.RiseAt, narrow = Mathf.Clamp(aspect, 0.3f, 0.72f);
            cam.fieldOfView = Mathf.Lerp(View, open, k);
            float near = Mathf.Clamp(4.1f / (2 * half * narrow), 8.6f, 14) * Mathf.Lerp(1.16f, 0.94f, at);
            float lower = Mathf.Clamp01((aspect - 0.6f) / 0.6f) * near * 0.05f, high = 2.05f - lower;
            float yaw = (hud.RiseSide + Mathf.Lerp(-7, 6, at)) * k, pitch = -Mathf.Rad2Deg * (high - 1.3f) / near;
            float distance = Mathf.Lerp(far, near, k);
            cam.transform.rotation = Quaternion.Euler(Mathf.Lerp(LookPitch, pitch, k), yaw, 0);
            Vector3 aim = Vector3.Lerp(focus + new Vector3(0, 0.4f, 0), Gfx.W(world.Pos, high), k);
            cam.transform.position = aim - cam.transform.forward * distance + cam.transform.rotation * jitter * Mathf.Lerp(1, 0.5f, k);
            cam.nearClipPlane = Mathf.Lerp(5, 0.7f, k); // камни у объектива остаются целыми, а место для камеры ищет OpenSide
            cam.farClipPlane = distance + 30 + 5 * k;
            QualitySettings.shadowDistance = distance + 14;
            Gfx.HoleAt(Gfx.W(world.Pos, 1.1f * k), Mathf.Lerp(1.9f, 2.4f, k), k > 0.2f ? 1.5f : 0);
            vista.Show(k, world.Pos, yaw, Mathf.Clamp(Map.ZoneOf(world.Pos), 0, 5), Mood.Of(world.Circle), cam);
        }
    }
}
