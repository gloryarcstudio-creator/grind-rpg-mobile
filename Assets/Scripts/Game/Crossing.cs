using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Переход в новый круг. Сначала камера опускается к порталу, отряд по одному прыгает в кольцо, камера летит следом
    /// в картину нового круга, и экран заливает свет. Под ним собирается новый мир. Там отряд падает из света у лагеря,
    /// камера поднимается до горизонта, встаёт имя круга и что в нём нового. Касание пропускает обе половины.
    /// Мир всё это время стоит, героев двигает GameRoot (см. Walk и Fall).
    /// </summary>
    public partial class Hud
    {
        /// <summary>Когда в кольцо бежит первый и через сколько секунд следующий.</summary>
        const float CrossFirst = 1.05f, CrossEach = 0.34f;
        const float CrossGo = 0.95f, CrossRun = 0.85f, CrossDive = 1.05f, CrossLight = 0.42f;
        /// <summary>То же для падения из света по ту сторону.</summary>
        public const float LandName = 3.1f;
        const float LandFirst = 0.55f, LandEach = 0.26f, LandEnd = 7.6f, LandBack = 0.9f;

        GameObject cross;
        RectTransform crossTop, crossLow, crossCard;
        CanvasGroup crossLook;
        float crossAge, crossFly, crossEnd, crossLit;
        bool crossOut, crossSkip;

        /// <summary>Идёт переход. Going — отряд ещё у портала, иначе он уже в новом круге.</summary>
        public bool Crossing { get { return cross != null; } }
        public bool CrossGoing { get { return cross != null && crossOut; } }
        /// <summary>Экран залит светом: пора собирать новый круг.</summary>
        public bool Crossed { get { return CrossGoing && crossLit >= 1; } }
        /// <summary>Сколько секунд камера летит над новым кругом. Пропуск это время не меняет, иначе камера прыгнула бы.</summary>
        public float CrossFly { get { return crossFly; } }
        /// <summary>Насколько камера уже влетела в кольцо, 0…1.</summary>
        public float CrossDived { get { return Smooth(Mathf.Clamp01((crossAge - crossEnd + CrossDive) / CrossDive)); } }
        /// <summary>Сколько секунд назад тронулся боец номер i: побежал в кольцо или упал из света. Меньше нуля — ещё ждёт.</summary>
        public float CrossTurn(int i) { return crossAge - (crossOut ? CrossFirst + i * CrossEach : LandFirst + i * LandEach); }

        /// <summary>Отряд входит в портал. walkers — сколько бойцов вместе с питомцем.</summary>
        void BeginCrossing()
        {
            Close();
            Stage(true);
            crossEnd = CrossFirst + (world.Party.Count - (world.Buddy == null ? 1 : 0)) * CrossEach + CrossRun + CrossDive * 0.6f;
            FarGoal = world.Map.Portal + new V2(0, -1);
        }

        /// <summary>Отряд появляется в новом круге.</summary>
        public void BeginLanding()
        {
            Stage(false);
            Mood mood = Mood.Of(world.Circle);
            FarGoal = world.Pos;
            Far = 1;
            crossCard = Ui.Node("card", crossCard, new Vector2(0.5f, 0), new Vector2(0, 330), new Vector2(720, 260));
            crossLook = crossCard.gameObject.AddComponent<CanvasGroup>();
            crossLook.alpha = 0;
            Ui.Pic("glow", crossCard, C, new Vector2(0, -60), new Vector2(1250, 640), new Color(0.03f, 0.04f, 0.07f, 0.9f));
            string name = mood.Name;
            Color pale = new Color(Mathf.Lerp(mood.Gate.r, 1, 0.45f), Mathf.Lerp(mood.Gate.g, 1, 0.45f), Mathf.Lerp(mood.Gate.b, 1, 0.45f), 1);
            Ui.Label(Lang.T("Круг ") + (world.Circle + 1), crossCard, C, new Vector2(0, 124), new Vector2(700, 50), 36, Ui.Gold);
            Ui.Label(name.ToUpperInvariant(), crossCard, C, new Vector2(0, 66), new Vector2(720, 90), Mathf.Min(70, Mathf.FloorToInt(930f / name.Length)), pale);
            Ui.Pic("panel", crossCard, C, new Vector2(0, 17), new Vector2(420, 5), mood.Gate, 20f);
            // Что изменилось: сила зверей, награды и новый облик боссов
            float foes = Content.CircleReward(world.Circle) / Content.CircleReward(world.Circle - 1);
            FormDef form = Content.Form(world.Circle);
            Chip("skull", Lang.T("Враги сильнее"), new Vector2(-163, -36), Ui.Ink, 314);
            Chip("crit", Lang.T("Награды ×") + Ui.Num(foes), new Vector2(163, -36), Ui.Ink, 314);
            Chip("star", form.Name + Lang.T(" облик боссов"), new Vector2(0, -102), Aspect.Of(form).Deep, 640);
            string icon, beasts = HabitNews(world.Circle, out icon);
            Chip(icon, beasts, new Vector2(0, -168), Aspect.Of(form).Deep, 640);
        }

        /// <summary>Чему звери научились в этом круге: одной строкой и со значком.</summary>
        static string HabitNews(int circle, out string icon)
        {
            HabitDef h = circle % Content.Forms.Length == 0 ? null : Content.Habits[(circle - 1) % Content.Forms.Length];
            icon = h == null ? "habit_burst" : h.Icon;
            return h == null ? Lang.T("Звери прыгают, взрываются и прячутся за щитом") : h.News;
        }

        void Chip(string icon, string words, Vector2 at, Color back, float wide)
        {
            Transform chip = Ui.Pic("panel", crossCard, C, at, new Vector2(wide, 58), new Color(back.r, back.g, back.b, 0.92f), 2.2f).transform;
            int size = 25;
            while (size > Ui.Least && Ui.Wide(words, size) * 0.93f > wide - 84) size--;
            float w = Mathf.Min(wide - 84, Ui.Wide(words, size));
            Ui.Icn(icon, chip, C, new Vector2(-w * 0.5f - 4, 0), 42);
            Ui.Label(words, chip, C, new Vector2(22, 0), new Vector2(w + 14, 48), size, Color.white);
        }

        void Stage(bool going)
        {
            HideToast();
            HideTitle();
            Stick.Release();
            crossOut = going;
            crossSkip = false;
            crossAge = crossFly = crossLit = 0;
            crossCard = Sheet("crossing", out cross);
            var tap = cross.AddComponent<Button>();
            tap.targetGraphic = cross.GetComponent<Image>();
            tap.transition = Selectable.Transition.None;
            tap.onClick.AddListener(() =>
            {
                if (crossAge < 0.5f) return;
                if (crossOut) crossSkip = true;
                else if (crossAge < LandEnd) crossAge = LandEnd;
            });
            crossTop = Curtain(cross, 1);
            crossLow = Curtain(cross, 0);
            HideWorldUi(true);
        }

        void TickCrossing(float dt)
        {
            if (cross == null) return;
            crossAge += dt;
            crossFly += dt;
            if (crossOut)
            {
                Far = Smooth(Mathf.Clamp01(crossAge / CrossGo));
                Bars(Smooth(Mathf.Clamp01(crossAge / 0.35f)));
                if (crossSkip || crossAge > crossEnd - CrossLight) crossLit = Mathf.Min(1, crossLit + dt / CrossLight);
                if (crossLit > 0) Flood(crossLit * crossLit, Mood.Of(world.Circle + 1).Gate);
                return;
            }
            float home = Smooth(Mathf.Clamp01((crossAge - LandEnd) / LandBack)), name = Mathf.Clamp01((crossFly - LandName) / 0.3f);
            Far = 1 - home;
            Bars(1 - home);
            // Земли, люди и звери оживают вокруг места, куда смотрит камера
            FarGoal = world.Pos + new V2(0, Mathf.Lerp(1, 20, Smooth(Mathf.Clamp01((crossFly - 1.9f) / 1.8f))));
            crossLook.alpha = Mathf.Min(name, 1 - Mathf.Clamp01(home * 2.5f));
            crossCard.localScale = Vector3.one * Mathf.Lerp(1.4f, 1, Smooth(name));
            if (home < 1) return;
            Object.Destroy(cross);
            cross = null;
            Far = 0;
            HideWorldUi(false);
        }

        void Bars(float shut)
        {
            crossTop.anchoredPosition = new Vector2(0, 170 - 120 * shut);
            crossLow.anchoredPosition = new Vector2(0, -170 + 120 * shut);
        }
    }

    public partial class GameRoot
    {
        /// <summary>Путь камеры над новым кругом: время, метры от отряда, высота, наклон.</summary>
        static readonly float[] arrival = { 0, -8.4f, 2.9f, 4, 2, -7.6f, 3.1f, 4, 3.9f, -2.5f, 8.8f, 11 };
        const float RunSpeed = 5.4f;
        readonly bool[] crossed = new bool[8];
        bool named;

        /// <summary>
        /// Где стоит и что делает боец номер i, пока идёт переход: разбегается и прыгает в кольцо, а по ту сторону падает из света.
        /// false — его не видно: уже ушёл или ещё не появился.
        /// </summary>
        bool Walk(int i, Actor a, ref V2 at, ref V2 dir, ref bool moving)
        {
            float t = hud.CrossTurn(i);
            moving = false;
            if (!hud.CrossGoing)
            {
                if (t < 0) { crossed[i] = false; return false; }
                if (crossed[i]) return true;
                crossed[i] = true;
                Fall(a, at);
                return true;
            }
            V2 way = world.Map.Portal - at;
            float gone = Mathf.Max(0, t) * RunSpeed, left = way.Len - gone;
            dir = way.SqrLen > 0.01f ? way.Norm : new V2(0, 1);
            if (t < 0) { crossed[i] = false; return true; }
            if (left <= 0.05f)
            {
                if (!crossed[i]) { scenery.Portal.Swallow(); sfx.Play("travel", world.Map.Portal, 0.92f + i * 0.05f, 0.8f); shake = Mathf.Max(shake, 0.2f); }
                crossed[i] = true;
                return false;
            }
            // Порог кольца высотой по колено: последний шаг это прыжок
            float before = left + RunSpeed * Mathf.Min(0.05f, Time.deltaTime);
            if (left <= 1.5f && (before > 1.5f || t <= 0.05f)) a.Hop(0.56f, 0.75f);
            at = at + dir * gone;
            moving = true;
            return true;
        }

        /// <summary>Кто где приземлится: вожак впереди, остальные клином за ним, питомец сбоку.</summary>
        static readonly V2[] wedge = { new V2(0, 0), new V2(-1.25f, -0.9f), new V2(1.25f, -0.9f), new V2(-0.6f, -2f), new V2(0.75f, -2.1f) };

        void Spread()
        {
            V2 lead = world.Pos;
            for (int i = 0; i < world.Party.Count; i++) { world.Party[i].Pos = lead + wedge[Mathf.Min(i, wedge.Length - 1)]; world.Party[i].Dir = new V2(0, 1); }
            if (world.Buddy != null) { world.Buddy.Pos = lead + new V2(-2.1f, 0.1f); world.Buddy.Dir = new V2(0, 1); }
        }

        void Fall(Actor a, V2 at)
        {
            Color c = Mood.Of(world.Circle).Gate;
            a.Drop(0.34f, 2.6f);
            fx.Ring(at, c, 1.9f, 0.5f);
            fx.Rise(Gfx.W(at, 0.2f), c, 16, 0.5f);
            fx.Dust(Gfx.W(at), DustColor(at), 5, 1.1f, 0.5f);
            sfx.Play("land", at);
        }

        static float Path(float[] way, float t, int what)
        {
            int n = way.Length / 4, i = 0;
            while (i < n - 2 && t > way[i * 4 + 4]) i++;
            float a = way[i * 4], b = way[i * 4 + 4], u = Mathf.Clamp01((t - a) / (b - a)), p1 = way[i * 4 + what], p2 = way[i * 4 + 4 + what];
            // Плавная кривая через точки: в начале и в конце камера стоит
            float m1 = i == 0 ? 0 : (p2 - way[i * 4 - 4 + what]) / (b - way[i * 4 - 4]) * (b - a);
            float m2 = i == n - 2 ? 0 : (way[i * 4 + 8 + what] - p1) / (way[i * 4 + 8] - a) * (b - a);
            float u2 = u * u, u3 = u2 * u;
            return (2 * u3 - 3 * u2 + 1) * p1 + (u3 - 2 * u2 + u) * m1 + (3 * u2 - 2 * u3) * p2 + (u3 - u2) * m2;
        }

        /// <summary>Камера за спиной отряда у портала, а в конце внутри кольца.</summary>
        void DiveIn(float k, float aspect, Vector3 jitter)
        {
            V2 gate = world.Map.Portal;
            float dive = hud.CrossDived, z = Mathf.Lerp(-9.6f, -0.5f, dive), high = Mathf.Lerp(2.9f, Portal.Middle, dive);
            cam.fieldOfView = Mathf.Lerp(View, 48, k);
            cam.transform.position = Vector3.Lerp(cam.transform.position, Gfx.W(gate + new V2(0, z), high), k) + jitter * (0.4f * k);
            cam.transform.rotation = Quaternion.Euler(Mathf.Lerp(LookPitch, Mathf.Lerp(3, 0, dive), k), 0, 0);
            cam.nearClipPlane = Mathf.Lerp(5, 0.3f, k);
            cam.farClipPlane = Mathf.Max(cam.farClipPlane, -z + 14 + Vista.Behind);
            QualitySettings.shadowDistance = 34;
            Gfx.HoleAt(eye, Mathf.Lerp(1.9f, 0.05f, k));
            vista.Show(k, gate + new V2(0, 3), 0, 5, Mood.Of(world.Circle), cam);
        }

        /// <summary>Новый круг: камера ждёт отряд у самой земли и поднимается до горизонта.</summary>
        void RiseOver(float k, float aspect, Vector3 jitter)
        {
            float t = hud.CrossFly, last = arrival[arrival.Length - 4], rest = Mathf.Max(0, t - last);
            float z = Path(arrival, t, 1) + 1.6f * (1 - Mathf.Exp(-rest * 0.25f)), high = Path(arrival, t, 2), pitch = Path(arrival, t, 3);
            if (!named && t > Hud.LandName - 0.1f) { named = true; sfx.Play("win"); }
            V2 at = world.Pos;
            cam.fieldOfView = Mathf.Lerp(View, 48, k);
            cam.transform.position = Vector3.Lerp(cam.transform.position, Gfx.W(new V2(at.x, at.y + z), high), k) + jitter * (0.4f * k);
            cam.transform.rotation = Quaternion.Euler(Mathf.Lerp(LookPitch, pitch, k), Mathf.Sin(rest * 0.35f) * 2.5f * k, 0);
            cam.nearClipPlane = Mathf.Lerp(5, 0.8f, k);
            float ahead = Mathf.Lerp(8, 22, Mathf.Clamp01((high - 2.6f) / 6)), reach = cam.transform.position.y / Mathf.Max(0.2f, Mathf.Sin(Mathf.Lerp(LookPitch, 30, k) * Mathf.Deg2Rad));
            cam.farClipPlane = Mathf.Max(reach + 20 * (1 - k), ahead - z + Vista.Behind + 10);
            QualitySettings.shadowDistance = Mathf.Min(cam.farClipPlane, 44);
            Gfx.HoleAt(eye, Mathf.Lerp(1.9f, 0.05f, k));
            vista.Show(k, new V2(at.x, at.y + ahead), 0, 0, Mood.Of(world.Circle), cam);
        }
    }
}
