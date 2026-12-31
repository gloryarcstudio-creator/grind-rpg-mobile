using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Победа над боссом. Мир замирает, камера опускается за спину отряда, босс падает и рассыпается, из него вылетают
    /// кристаллы, души и трофей. Потом отряд собирается вместе лицом к игроку и радуется, а снизу выезжает лист с добычей.
    /// Новый питомец и ворота новой земли показываются после этой сцены. Касание её ускоряет.
    /// </summary>
    public partial class Hud
    {
        /// <summary>По секундам: камера внизу, босс лёг, добыча вылетела, отряд побежал к ней, лист выехал. Первая победа круга идёт целиком, остальные короче.</summary>
        static readonly float[] winLong = { 0.7f, 1.35f, 2.05f, 3.15f, 4.05f }, winShort = { 0.5f, 0.9f, 1.15f, 1.85f, 2.6f };
        const float WinBack = 0.55f, WinRunTime = 0.85f, WinHead = 108, WinFoot = 146;

        GameObject win;
        RectTransform winTop, winLow, winCard, winHead, winSheet;
        CanvasGroup winLook;
        Text winStamp;
        float[] winWay;
        float winAge, winLeft, winTall;
        bool winRush, winPaid;
        UnityAction onward, winPress;

        /// <summary>Идёт сцена победы над боссом.</summary>
        public bool Triumphing { get { return win != null; } }
        public float WinAge { get { return winAge; } }
        public float WinLands { get { return winWay[1]; } }
        public float WinBursts { get { return winWay[2]; } }
        public float WinTurns { get { return winWay[3]; } }
        public float WinReady { get { return winWay[4]; } }
        /// <summary>Сцену торопят касанием.</summary>
        public float WinPace { get { return win != null && winRush && winAge < winWay[4] ? 3 : 1; } }
        /// <summary>Какая часть показа босса прошла: по ней камера медленно наезжает.</summary>
        public float WinAt { get { return Mathf.Clamp01(winAge / winWay[3]); } }
        /// <summary>Куда смотрит камера: 0 — на босса, 1 — на отряд.</summary>
        public float WinTurn { get { return Smooth(Mathf.Clamp01((winAge - winWay[3]) / (winWay[4] - winWay[3]))); } }
        /// <summary>Насколько отряд уже собрался вместе. На выходе из сцены бойцы возвращаются на свои места.</summary>
        public float WinRun { get { return Smooth(Mathf.Clamp01((winAge - winWay[3] + 0.15f) / WinRunTime)) * (1 - WinGone); } }
        /// <summary>Добычу забрали, камера поднимается: 0…1.</summary>
        public float WinGone { get { return Smooth(Mathf.Clamp01(winLeft / WinBack)); } }
        /// <summary>С какой стороны от босса стоит отряд, в градусах.</summary>
        public float WinSide { get; private set; }
        /// <summary>Какую долю экрана снизу занял лист.</summary>
        public float WinCover { get { return winSheet == null ? 0 : Mathf.Clamp01((winTall * 0.5f + winSheet.anchoredPosition.y) / High); } }
        float High { get { return Mathf.Max(640, Screen.height / canvas.scaleFactor); } }
        /// <summary>Вещь, которую отдал босс, или null.</summary>
        public string Trophy { get { if (spoils != null) foreach (var s in spoils) if (s[0].StartsWith("gear_")) return s[0].Substring(5); return null; } }
        public float TrophyStones { get { return spoilGems; } }
        public int TrophySouls { get { return spoilSouls; } }

        /// <summary>side — с какой стороны от босса отряд, whole — первая победа, показать всё.</summary>
        public void BeginTriumph(Enemy boss, V2 at, float side, bool whole)
        {
            HideToast();
            HideTitle();
            Stick.Release();
            winAge = winLeft = 0;
            winWay = whole ? winLong : winShort;
            winRush = winPaid = false;
            winPress = null;
            WinSide = side;
            FarGoal = at;
            RectTransform area = Sheet("triumph", out win);
            var tap = win.AddComponent<Button>();
            tap.targetGraphic = win.GetComponent<Image>();
            tap.transition = Selectable.Transition.None;
            tap.onClick.AddListener(() => { if (winAge > 0.35f) winRush = true; });
            winTop = Curtain(win, 1);
            winLow = Curtain(win, 0);

            winCard = Ui.Node("card", area, new Vector2(0.5f, 0), new Vector2(0, 262), new Vector2(720, 260));
            winLook = winCard.gameObject.AddComponent<CanvasGroup>();
            winLook.alpha = 0;
            Ui.Pic("glow", winCard, C, new Vector2(0, 10), new Vector2(1250, 480), new Color(0.03f, 0.04f, 0.07f, 0.9f));
            string name = world.NameOf(boss);
            FormDef form = world.FormOf(boss);
            Ui.Label(name.ToUpperInvariant(), winCard, C, new Vector2(0, 74), new Vector2(720, 90), Mathf.Min(66, Mathf.FloorToInt(900f / name.Length)), form == null ? Color.white : Aspect.Of(form).Pale);
            Ui.Pic("panel", winCard, C, new Vector2(0, 30), new Vector2(420, 5), Ui.Gold, 20f);
            winStamp = Ui.Label(Lang.T("Повержен!"), winCard, C, new Vector2(0, -22), new Vector2(720, 90), 62, Ui.Gold);

            winHead = Ui.Node("victory", area, new Vector2(0.5f, 1), new Vector2(0, 260), new Vector2(720, 200));
            Ui.Pic("glow", winHead, C, new Vector2(0, 0), new Vector2(1150, 380), new Color(0.03f, 0.04f, 0.07f, 0.55f));
            Ui.Label(Lang.T("Победа!"), winHead, C, new Vector2(0, 22), new Vector2(700, 110), 84, Ui.Gold);
            HideWorldUi(true);
        }

        /// <summary>Лист с добычей у нижнего края, над ним отряд.</summary>
        Transform WinBox(float height)
        {
            if (OnSound != null) OnSound("win");
            winTall = height;
            winSheet = LowSheet(winHead.parent, height);
            if (spoilQuest != null)
            {
                string done = Lang.T("Задание выполнено: ") + spoilQuest;
                int size = Mathf.Min(25, Mathf.FloorToInt(25f * 620 / Mathf.Max(1, Ui.Wide(done, 25))));
                Ui.Pic("hud_pill", winHead, C, new Vector2(0, -52), new Vector2(Ui.Wide(done, size) + 56, 50), Color.white, 96f / 50);
                Ui.Label(done, winHead, C, new Vector2(0, -52), new Vector2(690, 44), size, Ui.Cream);
            }
            Opened = "spoils";
            return winSheet;
        }

        /// <summary>Лист сцены: лежит у нижнего края, сначала под ним. Кто его сделал, тот и поднимает.</summary>
        static RectTransform LowSheet(Transform area, float height)
        {
            var top = new Vector2(0.5f, 1);
            RectTransform sheet = Ui.Node("spoils", area, new Vector2(0.5f, 0), new Vector2(0, -height), new Vector2(660, height));
            Image rim;
            Ui.Window(sheet, top, new Vector2(0, -height * 0.5f - 96), new Vector2(700, height + 192), out rim, false);
            return sheet;
        }

        /// <summary>Добычу забрали. next — что показать, когда камера вернётся и кончатся поздравления.</summary>
        void LeaveTriumph(UnityAction next)
        {
            if (win == null || winLeft > 0 || !winPaid) return;
            winLeft = 0.001f;
            onward = next;
            Opened = null;
            feastIn = 0.05f; // новый питомец ждал своей очереди
        }

        void TickTriumph(float dt)
        {
            if (win == null)
            {
                if (onward == null || world.Dead || WindowOpen || feasts.Count > 0) return;
                UnityAction go = onward;
                onward = null;
                go();
                return;
            }
            winAge += dt * WinPace;
            if (winLeft > 0) winLeft += dt;
            float gone = WinGone;
            Far = Smooth(Mathf.Clamp01(winAge / winWay[0])) * (1 - gone);
            float shut = Smooth(Mathf.Clamp01(winAge / 0.3f)) * (1 - Smooth(Mathf.Clamp01((winAge - winWay[3]) / 0.5f)));
            winTop.anchoredPosition = new Vector2(0, 170 - 120 * shut);
            winLow.anchoredPosition = new Vector2(0, -170 + 120 * shut);

            // Имя босса, и слово падает на него печатью в тот миг, когда он лёг
            float named = Mathf.Clamp01((winAge - winWay[1] + 0.3f) / 0.2f), hit = Mathf.Clamp01((winAge - winWay[1]) / 0.16f), away = Mathf.Clamp01((winAge - winWay[3] + 0.1f) / 0.25f);
            winLook.alpha = named * (1 - away);
            winStamp.rectTransform.localScale = Vector3.one * (hit <= 0 ? 0.001f : Mathf.Lerp(2.4f, 1, hit * hit));

            float head = Mathf.Clamp01((winAge - winWay[4] + 0.35f) / 0.3f);
            winHead.anchoredPosition = new Vector2(0, -116 + gone * gone * 380);
            winHead.localScale = Vector3.one * Mathf.Max(0.001f, head < 1 ? 1 + 2.4f * (head - 1) * (head - 1) * (head - 1) + 1.4f * (head - 1) * (head - 1) : 1);

            if (!winPaid && !collecting && winAge >= winWay[4] - 0.2f) { winPaid = true; OpenSpoils(); }
            if (winSheet != null) winSheet.anchoredPosition = new Vector2(0, winTall * 0.5f - winTall * (1 - Smooth(Mathf.Clamp01((winAge - winWay[4] + 0.2f) / 0.4f))) - gone * gone * winTall);
            if (gone < 1) return;
            Object.Destroy(win);
            win = null;
            winSheet = null;
            Far = 0;
            HideWorldUi(false);
        }
    }

    public partial class GameRoot
    {
        static readonly List<Shot> noShots = new List<Shot>();
        static readonly List<Venom> noVenoms = new List<Venom>();
        static readonly List<Hazard> noHazards = new List<Hazard>();
        Haul haul;
        Enemy winOf;
        const float WinAside = 30;
        V2 winFell, winStand;
        float winYaw, winCheer, winWas, winLies;
        V2 winLean;
        int winStep, winCaught;

        /// <summary>Босс пал. Сцену не показываем на башне, где этажи идут один за другим, и во время проверки игры.</summary>
        void Vanquish(Enemy e)
        {
            if (world.InTower || e.Bare || world.Dead || checkup != null) return;
            bool whole = world.BeatenNow(e.Def.Id) <= 1;
            winOf = e;
            winFell = e.Pos;
            V2 way = world.Pos - e.Pos;
            // Отряд собирается ближе к боссу, на середине логова: там просторно и видно добычу
            winStand = world.Pos - way.Norm * Mathf.Clamp(way.Len - 2.4f, 0, 2.4f);
            float side = Mathf.Clamp(Mathf.Atan2(-way.x, -way.y) * Mathf.Rad2Deg, -38, 38);
            // Посреди деревни у самого боя могут стоять стог или навес: тогда отряд сбегается на ближайшее свободное место
            winStand = OpenSpot(winStand, side < 0 ? -1 : 1, out winYaw);
            // Не строго из-за спин: вожак не заслоняет босса. Сторона та, где перед камерой меньше всего, а при равных ближе к отряду
            Actor a = enemies[e.Index];
            winWas = a == null ? side + 180 : a.Heading;
            side = FallSide(winFell, side, winYaw, e.Def.Body, winWas, out winLies);
            winLean = new V2(0, 0);
            winStep = winCaught = 0;
            slowmo = whole ? 0.9f : 0.55f;
            if (a != null) a.Lie = whole ? 0.78f : 0.2f;
            hud.BeginTriumph(e, e.Pos, side, whole);
        }

        void Triumph(float dt)
        {
            if (!hud.Triumphing) { if (haul != null) haul.Clear(); return; }
            float t = hud.WinAge;
            Actor fallen = enemies[winOf.Index];
            if (fallen != null && fallen.Dying && fallen.Go.activeSelf && t < hud.WinBursts)
            {
                // Падая, босс разворачивается головой к камере, а она держит в кадре его целиком
                float spun = Mathf.Clamp01(t / 0.75f);
                fallen.Heading = winWas + (winLies - winWas) * spun * spun * (3 - 2 * spun);
                Vector3 head = fallen.HeadAt;
                winLean += (new V2(head.x - winFell.x, head.z - winFell.y) * Rest(winOf.Def.Body).w - winLean) * (1 - Mathf.Exp(-dt * 7));
            }
            if (hud.WinPace > 1) { slowmo = 0; if (enemies[winOf.Index] != null) enemies[winOf.Index].Lie = 0; }
            if (winStep == 0 && t >= hud.WinLands)
            {
                winStep = 1;
                shake = 1f;
                fx.Wave(Gfx.W(winFell + winLean, 0.15f), DustColor(winFell), Mathf.Clamp(winOf.Def.Radius * winOf.Def.Scale, 1.1f, 2.4f), 3.6f);
                sfx.Play("slam", winFell, 0.8f);
            }
            if (winStep == 1 && t >= hud.WinBursts)
            {
                winStep = 2;
                if (haul == null) haul = new Haul(stage, fx) { OnCaught = Caught };
                Color tone = hud.Trophy == null ? Ui.Gold : Ui.RarityColor(Content.GearItem(hud.Trophy).Rarity);
                haul.Burst(winFell + winLean, winStand, Mathf.Clamp(6 + Mathf.RoundToInt(hud.TrophyStones / 18), 7, 13), Mathf.Clamp(hud.TrophySouls, 0, 5), hud.Trophy, Color.Lerp(tone, new Color(1f, 0.74f, 0.2f, 1), 0.7f));
                fx.Ring(winFell + winLean, Ui.Gold, 4.5f, 0.6f);
                fx.Rise(Gfx.W(winFell + winLean, 0.4f), new Color(1f, 0.85f, 0.45f, 1f), 34, 1.1f);
                shake = Mathf.Max(shake, 0.45f);
                sfx.Play(hud.Trophy == null ? "hoard" : "star_up");
            }
            if (winStep == 2 && t >= hud.WinTurns) { winStep = 3; haul.Gather(0.45f); }
            if (winStep == 3 && t >= hud.WinReady - 0.15f)
            {
                winStep = 4;
                winCheer = 0;
                for (int i = 0; i < world.Party.Count; i++) Glad(i, 2.4f);
                PetGlad();
            }
            // Радость не кончается, пока лист открыт: то один, то другой вскидывает руки
            if (winStep == 4 && hud.WinGone <= 0 && (winCheer += dt) > 1.5f) { winCheer = 0; Glad(Mathf.Min(world.Party.Count - 1, (int)(Random.value * world.Party.Count)), 1.6f); }
            if (haul != null) haul.Tick(dt, time, cam, Gfx.W(winStand, 1f), WinAbove, hud.WinTurn, hud.WinGone);
        }

        /// <summary>Где висит трофей: над головой вожака, а над Титаном ещё выше.</summary>
        Vector3 WinAbove { get { return Gfx.W(winStand, Mathf.Lerp(3.05f, Giant.Height + 0.7f, giant.Grown)); } }

        void Glad(int i, float seconds)
        {
            Actor a;
            if (i == 0 && world.IsTitan) { giant.Body.Act("Roar", 0.3f); return; }
            if (!heroes.TryGetValue(world.Party[i], out a)) return;
            a.Cheer();
            a.Smile(seconds);
        }

        void Caught()
        {
            if (winCaught++ % 2 == 0) sfx.Play("gem", 0.9f + 0.05f * Mathf.Min(winCaught, 12), 0.7f);
        }

        /// <summary>Места в строю победы: вожак впереди, остальные клином за ним. i равен числу бойцов — место питомца.</summary>
        static V2 WinSpot(int i, int all)
        {
            if (i >= all) return all < 2 ? new V2(-1.15f, 0.2f) : new V2(-1.2f, -0.75f);
            switch (i)
            {
                case 0: return new V2(all == 2 ? -0.55f : 0, all == 2 ? 0 : -0.35f);
                case 1: return all == 2 ? new V2(0.6f, 0) : new V2(1.22f, 0.25f);
                case 2: return new V2(-1.22f, 0.25f);
                case 3: return new V2(0.66f, 1.25f);
                default: return new V2(-0.66f, 1.25f);
            }
        }

        /// <summary>Лицом к камере.</summary>
        V2 WinFace { get { float a = (winYaw + 180) * Mathf.Deg2Rad; return new V2(Mathf.Sin(a), Mathf.Cos(a)); } }

        /// <summary>В сцене победы бойцы сбегаются в строй, потом возвращаются туда, где стояли.</summary>
        void Pose(int i, V2 from, ref V2 at, ref V2 dir, ref bool moving)
        {
            float run = hud.WinRun, a = winYaw * Mathf.Deg2Rad, wide = 1 + 0.45f * giant.Grown;
            moving = false;
            if (hud.WinGone <= 0 && i < world.Party.Count) MakeWay(i, from, winFell + winLean, hud.WinSide, hud.Far, Rest(winOf.Def.Body).z * 1.14f, ref at, ref dir, ref moving);
            else if (run <= 0) { V2 to = winFell - from; if (to.SqrLen > 0.01f) dir = to.Norm; }
            if (run <= 0) return;
            from = hud.WinGone > 0 ? from : at;
            V2 ahead = new V2(Mathf.Sin(a), Mathf.Cos(a)), wing = new V2(ahead.y, -ahead.x), spot = WinSpot(i, world.Party.Count) * wide;
            V2 step = winStand + ahead * spot.y + wing * spot.x - from;
            at = from + step * run;
            moving = step.SqrLen > 0.2f && run > 0.03f && run < 0.95f;
            dir = moving ? step.Norm * (hud.WinGone > 0 ? -1 : 1) : WinFace;
        }

        /// <summary>
        /// Как павший лежит лучше всего: x — на сколько градусов отвёрнут от камеры, y — годится ли и зеркально,
        /// z — сколько метров поместить по ширине, w — какая доля пути от ног к голове приходится на середину кадра.
        /// </summary>
        static Vector4 Rest(Body b)
        {
            switch (b)
            {
                case Body.Bear: return new Vector4(57, 0, 4.2f, 0.45f);
                case Body.King: return new Vector4(26, 1, 6f, 0.3f);
                case Body.Dragon: return new Vector4(52, 1, 6f, 0.35f);
                case Body.Golem: return new Vector4(142, 1, 5.6f, 0.5f);
                case Body.Necro: return new Vector4(112, 1, 5.8f, 0.6f);
                default: return new Vector4(112, 1, 5f, 0.6f);
            }
        }

        /// <summary>Камера за спиной отряда смотрит, как падает босс, потом переходит на сам отряд: он уже лицом к ней.</summary>
        void FaceFallen(float k, float far, float aspect, Vector3 jitter)
        {
            const float open = 40;
            float half = Mathf.Tan(open * 0.5f * Mathf.Deg2Rad), narrow = Mathf.Clamp(aspect, 0.3f, 0.72f), turn = hud.WinTurn, at = hud.WinAt;
            cam.fieldOfView = Mathf.Lerp(View, open, k);
            Vector3 shot = BossShot(winOf.Def.Body);
            float down = Mathf.Clamp01((hud.WinAge - hud.WinLands + 0.5f) / 0.7f);
            float ease = down * down * (3 - 2 * down);
            float nearBoss = Mathf.Clamp(Mathf.Lerp(shot.y, Rest(winOf.Def.Body).z, ease) / (2 * half * narrow), 9, 30) * Mathf.Lerp(1.08f, 0.94f, at), highBoss = Mathf.Lerp(shot.x, winOf.Def.Body == Body.Dragon || winOf.Def.Body == Body.King || winOf.Def.Body == Body.Bear ? 1.2f : 0.9f, ease);
            // Отряд с трофеем должен поместиться между словом «Победа!» и листом с добычей
            int n = world.Party.Count;
            float wide = Mathf.Lerp(n < 2 ? 3f : n < 3 ? 3.4f : 4.1f, 6f, giant.Grown), tall = Mathf.Lerp(haul != null && haul.HasPrize ? 4.1f : 2.7f, Giant.Height + 1.6f, giant.Grown);
            float cover = hud.WinCover, clear = Mathf.Max(0.25f, 1 - cover - 0.15f), lift = (cover - 0.15f) * 0.5f;
            float nearSquad = Mathf.Clamp(Mathf.Max(wide / (2 * half * narrow), tall / (2 * half * clear)), 8, 24) - 0.5f * Mathf.Sin(Mathf.Min(1.5f, Mathf.Max(0, hud.WinAge - hud.WinReady) * 0.12f));
            float near = Mathf.Lerp(nearBoss, nearSquad, turn), distance = Mathf.Lerp(far, near, k);
            float yaw = Mathf.LerpAngle(hud.WinSide + Mathf.Lerp(-7, 4, at), winYaw, turn) * k, pitch = Mathf.Lerp(shot.z, 9, turn);
            cam.transform.rotation = Quaternion.Euler(Mathf.Lerp(LookPitch, pitch, k), yaw, 0);
            Vector3 fell = Gfx.W(winFell + winLean, highBoss), squad = Gfx.W(winStand, tall * 0.5f - 0.1f - 2 * nearSquad * half * lift);
            Vector3 aim = Vector3.Lerp(focus + new Vector3(0, 0.4f, 0), Vector3.Lerp(fell, squad, turn), k);
            cam.transform.position = aim - cam.transform.forward * distance + cam.transform.rotation * jitter * Mathf.Lerp(1, 0.45f, k);
            // Ближнее отрезано, чтобы в кадр не лезли крыши и кроны, но земля у нижнего края остаётся целой
            float ground = cam.transform.position.y * Mathf.Cos(open * 0.5f * Mathf.Deg2Rad) / Mathf.Sin((pitch + open * 0.5f) * Mathf.Deg2Rad) - 0.4f;
            cam.nearClipPlane = Mathf.Lerp(5, Mathf.Max(1.5f, Mathf.Min(ground, near - Mathf.Lerp(6.5f, 4.5f, turn))), k);
            cam.farClipPlane = distance + 30 + 5 * k;
            QualitySettings.shadowDistance = distance + 14;
            // Берлога, трон или скала у края логова не должны закрыть ни павшего, ни отряд
            if (k > 0.2f) Gfx.HoleAt(Vector3.Lerp(Gfx.W(winFell + winLean, 0.6f), Gfx.W(winStand, 0.9f), turn), Mathf.Lerp(1.9f, Mathf.Lerp(shot.y, wide * 0.8f, turn), k), Mathf.Lerp(0.6f, 1 + giant.Grown, turn), 30);
            vista.Show(k, turn < 0.5f ? winFell : winStand, yaw, Mathf.Clamp(Map.ZoneOf(winFell), 0, 5), Mood.Of(world.Circle), cam);
        }
    }
}
