using System.Collections.Generic;
using System.Text;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Проверка игры самой игрой. Обходит все земли, дерётся, открывает окна, меряет длину кадров,
    /// собирает ошибки и складывает снимки экрана с отчётом. Идёт в отдельном мире, прогресс игрока не трогает.
    /// Запуск: меню «Отряд Искры» в Unity или кнопка в настройках, пока включён режим проверки покупок.
    /// </summary>
    public class Checkup
    {
        /// <summary>Просьба начать проверку сразу после запуска. Её оставляет меню Unity.</summary>
        public const string Key = "ember.checkup";
        /// <summary>Начало шага не меряем: там загрузка и появление врагов. Кадр длиннее Hitch заметен как рывок.</summary>
        const float Settle = 1.2f, Walk = 8, Look = 1.6f, Hitch = 0.05f;
        const int Notes = 30;

        class Step
        {
            public string Name, File;
            public float Lasts;
            public bool Fight;
            public System.Action Begin;
            public readonly List<float> Frames = new List<float>();
        }

        class Note { public string Text; public LogType Type; public int Times; }

        readonly List<Step> steps = new List<Step>();
        readonly Dictionary<string, Note> notes = new Dictionary<string, Note>();
        readonly World world;
        readonly Hud hud;
        readonly RectTransform bar;
        readonly GameObject plate;
        readonly Text label;
        readonly string dir;
        readonly System.DateTime began = System.DateTime.Now;
        int now = -1, errors, warnings;
        float age, stuck;
        bool shot, mine;

        public bool Done { get; private set; }
        /// <summary>Полный отчёт и его выжимка для окна.</summary>
        public string Report { get; private set; }
        public string Brief { get; private set; }

        /// <summary>В Unity папка лежит рядом с Assets, на телефоне в папке самой игры.</summary>
        public static string Folder { get { return Application.isEditor ? Application.dataPath + "/../Checkup" : Application.persistentDataPath + "/Checkup"; } }

        public Checkup(World world, Hud hud, Canvas canvas, System.Action stop)
        {
            this.world = world;
            this.hud = hud;
            dir = Folder;
            System.IO.Directory.CreateDirectory(dir);
            Application.logMessageReceived += Hear;

            Add(Lang.T("Заставка"), 3, false, () => { world.Muster(); hud.OpenFront(); });
            for (int i = 0; i < Story.Lands.Length; i++) { int land = i; Add(Story.Lands[i], Walk, true, () => Go(land, false)); }
            foreach (int i in new[] { 0, 4 }) { int land = i; Add(Lang.T("Хозяин: ") + Boss(i), Walk, true, () => Go(land, true)); }
            foreach (var w in hud.Tour()) { var open = w.Value; Add(w.Key, Look, false, () => { mine = true; open(); }); }

            // Касания во время проверки ничего не нажимают, кроме одной кнопки
            Image block = Ui.Fill("block", canvas.transform).gameObject.AddComponent<Image>();
            block.color = Color.clear;
            Transform panel = Ui.Pic("kit_well", canvas.transform, new Vector2(0.5f, 0), new Vector2(0, 190), new Vector2(560, 92), Color.white, 1.6f).transform;
            plate = panel.gameObject;
            label = Ui.Label("", panel, new Vector2(0, 0.5f), new Vector2(190, 10), new Vector2(330, 40), 22, Ui.Cream, TextAnchor.MiddleLeft);
            bar = Ui.Pic("panel", panel, new Vector2(0, 0), new Vector2(28, 20), new Vector2(330, 10), Ui.Ember, 6).rectTransform;
            bar.pivot = new Vector2(0, 0.5f);
            Button quit = Ui.Btn("stop checkup", panel, new Vector2(1, 0.5f), new Vector2(-104, 0), new Vector2(180, 64), Ui.Red, () => stop());
            Ui.Label(Lang.T("Прервать"), quit.targetGraphic.transform, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(170, 44), 24, Color.white);
        }

        string Boss(int land)
        {
            foreach (var e in world.Enemies) if (e.Def.Boss && !e.Bare && Core.Map.ZoneOf(e.Home) == land) return e.Def.Name;
            return "";
        }

        void Add(string name, float lasts, bool fight, System.Action begin)
        {
            steps.Add(new Step { Name = name, File = (steps.Count + 1).ToString("00"), Lasts = lasts, Fight = fight, Begin = begin });
        }

        void Go(int land, bool boss)
        {
            hud.CloseFront();
            world.Tour(land, boss);
        }

        public void Stop() { Application.logMessageReceived -= Hear; }

        void Hear(string text, string trace, LogType type)
        {
            if (type == LogType.Log) return;
            if (type == LogType.Warning) warnings++; else errors++;
            string first = text + (type == LogType.Warning ? "" : "\n" + trace);
            Note n;
            if (notes.TryGetValue(first, out n)) n.Times++;
            else if (notes.Count < Notes) notes[first] = new Note { Text = first, Type = type, Times = 1 };
        }

        /// <summary>Куда ведёт отряд проверка.</summary>
        public V2 Steer(float dt)
        {
            if (now < 0 || now >= steps.Count || !steps[now].Fight) return new V2(0, 0);
            world.KeepTour();
            V2 way = world.TourWay();
            // Дорогу загородили: обходим боком
            stuck = way.SqrLen > 0 && !world.Party[0].Moving ? stuck + dt : Mathf.Max(0, stuck - dt * 0.5f);
            return stuck > 0.3f ? new V2(way.y, -way.x) : way;
        }

        /// <summary>frame — настоящая длина прошлого кадра.</summary>
        public void Tick(float frame)
        {
            if (Done) return;
            if (now < 0) { Next(); return; }
            Step s = steps[now];
            // Чужие окна закрываются сами: новый герой, праздник звезды, разговор
            if (!mine && now > 0 && hud.WindowOpen) { hud.Back(); return; }
            age += Mathf.Min(frame, 0.25f);
            if (age > Settle && !shot) s.Frames.Add(frame);
            // Снимок задерживает кадр, поэтому он последний. Путь короткий: Unity сама ведёт его от проекта, а телефон от папки игры
            if (!shot && age > s.Lasts - 0.4f) { shot = true; ScreenCapture.CaptureScreenshot("Checkup/" + s.File + ".png"); }
            bool clear = shot && age < s.Lasts - 0.15f; // на снимке табличка проверки не нужна
            if (plate.activeSelf == clear) plate.SetActive(!clear);
            bar.sizeDelta = new Vector2(Mathf.Max(10, 330 * (now + Mathf.Clamp01(age / s.Lasts)) / steps.Count), 10);
            if (age >= s.Lasts) Next();
        }

        void Next()
        {
            if (mine) hud.Close();
            mine = shot = false;
            age = stuck = 0;
            now++;
            if (now >= steps.Count) { Finish(); return; }
            label.text = Lang.T("Проверка: ") + steps[now].Name;
            steps[now].Begin();
        }

        void Finish()
        {
            Done = true;
            Stop();
            var full = new StringBuilder();
            var brief = new StringBuilder();
            full.Append(Lang.T("Отряд Искры, проверка ")).Append(began.ToString("yyyy-MM-dd HH:mm")).Append('\n');
            full.Append(SystemInfo.deviceModel).Append(", ").Append(SystemInfo.operatingSystem).Append(", Unity ").Append(Application.unityVersion).Append('\n');
            full.Append(SystemInfo.graphicsDeviceName).Append(", ").Append(SystemInfo.graphicsDeviceType).Append(", ").Append(SystemInfo.systemMemorySize).Append(" MB, ");
            full.Append(Screen.width).Append('×').Append(Screen.height).Append('\n');
            full.Append(Lang.T("Графика: ")).Append(Quality.Name).Append(", ").Append(Lang.T("Кадров в секунду")).Append(": ").Append(Quality.Rate).Append("\n\n");
            foreach (var shader in Resources.LoadAll<Shader>("Shaders"))
                if (!shader.isSupported) { errors++; full.Append(Lang.T("Шейдер не работает: ")).Append(shader.name).Append('\n'); }

            foreach (Step s in steps)
            {
                if (s.Frames.Count == 0) continue;
                s.Frames.Sort();
                float sum = 0;
                int slow = 0;
                foreach (float f in s.Frames) { sum += f; if (f > Hitch) slow++; }
                float rate = s.Frames.Count / Mathf.Max(0.001f, sum);
                string line = s.Name + ": " + rate.ToString("0") + Lang.T(" к/с");
                full.Append(s.File).Append("  ").Append(line).Append(Lang.T(", обычный кадр ")).Append(Ms(s.Frames[s.Frames.Count / 2])).Append(Lang.T(", самый долгий ")).Append(Ms(s.Frames[s.Frames.Count - 1]));
                full.Append(Lang.T(", рывков ")).Append(slow).Append('\n');
                if (s.Fight) brief.Append(line).Append('\n');
            }
            string sums = Lang.T("Ошибок: ") + errors + Lang.T(", предупреждений: ") + warnings;
            full.Append('\n').Append(sums).Append('\n');
            foreach (var n in notes.Values) full.Append(n.Times).Append("× ").Append(n.Type).Append(": ").Append(n.Text.Trim()).Append('\n');
            brief.Append(sums);
            Report = full.ToString();
            Brief = brief.ToString();
            System.IO.File.WriteAllText(dir + "/report.txt", Report);
        }

        static string Ms(float seconds) { return (seconds * 1000).ToString("0") + Lang.T(" мс"); }
    }

    public partial class Hud
    {
        /// <summary>Окна, которые открывает проверка.</summary>
        public Dictionary<string, System.Action> Tour()
        {
            return new Dictionary<string, System.Action>
            {
                { Lang.T("Лавка"), OpenShop },
                { Lang.T("Отряд"), OpenSquad },
                { Content.Hero("iskra").Name, () => OpenHero("iskra", Close) },
                { Lang.T("Снаряжение"), OpenGear },
                { Lang.T("Карта"), OpenMap },
                { Lang.T("Настройки"), OpenSettings }
            };
        }

        /// <summary>Итог проверки. Отчёт можно скопировать и отправить сообщением.</summary>
        public void OpenReport(string brief, string report)
        {
            Transform box = Open(Lang.T("Проверка закончена"), 760);
            Ui.Label(brief, box, new Vector2(0.5f, 1), new Vector2(0, -290), new Vector2(600, 400), 26, Ui.Cream, TextAnchor.MiddleCenter, false);
            Ui.Label(Application.isEditor ? Lang.T("Снимки и отчёт лежат в папке Checkup рядом с Assets") : Lang.T("Скопируйте отчёт и отправьте его сообщением"), box, new Vector2(0.5f, 0), new Vector2(0, 190), new Vector2(600, 70), 22, Ui.Gold, TextAnchor.MiddleCenter, false);
            Button copy = Ui.Btn("copy", box, new Vector2(0.5f, 0), new Vector2(0, 92), new Vector2(420, 96), Ui.Green, null);
            Text word = Ui.Label(Lang.T("Скопировать отчёт"), copy.targetGraphic.transform, C, Vector2.zero, new Vector2(400, 60), 30, Color.white);
            copy.onClick.AddListener(() => { Click(); GUIUtility.systemCopyBuffer = report; word.text = Lang.T("Скопировано"); });
        }
    }
}
