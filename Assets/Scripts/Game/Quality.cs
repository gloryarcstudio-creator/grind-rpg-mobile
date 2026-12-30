using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Качество картинки. Три ступени отличаются числом точек на экране, тенями и густотой травы.
    /// В режиме «авто» игра начинает с лучшей и сама спускается ниже, если телефон не успевает.
    /// </summary>
    public static class Quality
    {
        public const int Fast = 0, Middle = 1, Full = 2;
        static readonly string[] names = { "быстрая", "средняя", "красивая" };
        const string Key = "ember.look", AutoKey = "ember.look.auto", RateKey = "ember.fps";
        /// <summary>Кадр дольше этого считаем медленным: около 42 кадров в секунду, а при выборе «30» около 24.</summary>
        static float Slow { get { return Rate == 30 ? 1 / 24f : 1 / 42f; } }
        /// <summary>Сколько кадров в секунду выбрал игрок. 30 бережёт заряд, 120 нужен быстрым экранам.</summary>
        public static readonly int[] Rates = { 30, 60, 120 };
        public static int Rate { get; private set; }
        const float Window = 4, Settle = 2;

        public static int Level { get; private set; }
        public static bool Auto { get; private set; }
        /// <summary>Настоящих теней нет, вместо них под бойцами и деревьями тёмные пятна.</summary>
        public static bool Spots { get { return Level == Fast; } }
        /// <summary>Какая доля травинок рисуется.</summary>
        public static float Grass { get { return Level == Full ? 1 : Level == Middle ? 0.7f : 0.4f; } }
        public static string Name { get { return Auto ? Lang.T("авто, ") + Lang.T(names)[Level] : Lang.T(names)[Level]; } }

        static Light sun;
        static int width, height, frames;
        static float wait, spent, before;
        static bool trying, held;

        public static void Init(Light light)
        {
            sun = light;
            if (width == 0) { width = Screen.width; height = Screen.height; }
            SetRate(PlayerPrefs.GetInt(RateKey, 60));
            int saved = PlayerPrefs.GetInt(Key, -1);
            Auto = saved < 0;
            Set(Auto ? PlayerPrefs.GetInt(AutoKey, Full) : saved);
        }

        public static void SetRate(int rate)
        {
            Rate = System.Array.IndexOf(Rates, rate) < 0 ? 60 : rate;
            Application.targetFrameRate = Rate;
            PlayerPrefs.SetInt(RateKey, Rate);
            wait = Settle; spent = 0; frames = 0; trying = false;
        }

        /// <summary>Кнопка в настройках: авто, красивая, средняя, быстрая и снова авто.</summary>
        public static void Next()
        {
            if (Auto) { Auto = false; Set(Full); }
            else if (Level > Fast) Set(Level - 1);
            else { Auto = true; held = trying = false; Set(Full); }
            PlayerPrefs.SetInt(Key, Auto ? -1 : Level);
            if (Auto) PlayerPrefs.SetInt(AutoKey, Level);
        }

        /// <summary>Ставит ступень вручную, без «авто».</summary>
        public static void Hold(int level) { Auto = false; Set(level); }

        static void Set(int level)
        {
            Level = Mathf.Clamp(level, Fast, Full);
            wait = Settle; spent = 0; frames = 0;
            Gfx.Grain(Level != Fast);
            sun.shadows = Level == Full ? LightShadows.Soft : Level == Middle ? LightShadows.Hard : LightShadows.None;
            QualitySettings.shadows = Level == Fast ? ShadowQuality.Disable : ShadowQuality.All;
            QualitySettings.shadowResolution = Level == Full ? ShadowResolution.High : ShadowResolution.Medium;
            QualitySettings.antiAliasing = Level == Full ? 2 : 0;
            QualitySettings.skinWeights = Level == Fast ? SkinWeights.TwoBones : SkinWeights.FourBones;
            if (!Application.isMobilePlatform) return;
            // Больше 1080 точек по короткой стороне глаз не различает, а телефон греется
            float side = Mathf.Min(width, height), want = Level == Full ? Mathf.Min(side, 1080) : Level == Middle ? Mathf.Min(side * 0.8f, 860) : Mathf.Min(side * 0.62f, 660);
            Screen.SetResolution(Mathf.RoundToInt(width * want / side), Mathf.RoundToInt(height * want / side), true);
        }

        /// <summary>Следит за частотой кадров. seconds — настоящая длина кадра.</summary>
        public static void Watch(float seconds)
        {
            if (!Auto || held) return;
            seconds = Mathf.Min(seconds, 0.25f); // длиннее бывает только загрузка или свёрнутая игра
            if (wait > 0) { wait -= seconds; return; }
            spent += seconds; frames++;
            if (spent < Window) return;
            float average = spent / frames;
            spent = 0; frames = 0;
            if (trying)
            {
                trying = false;
                // Частота та же: её держит сам телефон, например режим экономии. Возвращаем красоту.
                // Если стало даже медленнее, значит, вокруг прибавилось бойцов, и спускаться всё равно нужно
                if (average > before * 0.88f && average < before * 1.12f) { held = true; Set(Level + 1); PlayerPrefs.SetInt(AutoKey, Level); return; }
            }
            if (average <= Slow || Level == Fast) { PlayerPrefs.SetInt(AutoKey, Level); return; }
            before = average;
            trying = true;
            Set(Level - 1);
        }
    }
}
