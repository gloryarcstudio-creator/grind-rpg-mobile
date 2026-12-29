#if UNITY_IOS && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    public enum Buzz { Light, Medium, Heavy }

    /// <summary>Всё, что игра просит у самого телефона: язык, вибрация, страницы с правилами.</summary>
    public static class Phone
    {
        // Перед выпуском впиши адреса своих страниц: без них игру не примут ни App Store, ни Google Play.
        public const string PrivacyUrl = "https://example.com/privacy", TermsUrl = "https://example.com/terms";

        const string BuzzKey = "ember.buzz", LangKey = "ember.lang";
        /// <summary>Чаще телефон не дрожит, иначе удары в толпе сливаются в гудение.</summary>
        const float BuzzPause = 0.12f;

        public static bool BuzzOn { get; private set; }
        static float quiet;

        public static void Init()
        {
            BuzzOn = PlayerPrefs.GetInt(BuzzKey, 1) == 1;
            Speak(PlayerPrefs.GetString(LangKey, Native()));
        }

        // ---------- Язык ----------
        /// <summary>Язык первого запуска: русский или украинский, если на нём говорит сам телефон, иначе английский.</summary>
        static string Native()
        {
            SystemLanguage s = Application.systemLanguage;
            return s == SystemLanguage.Ukrainian ? Lang.Ukrainian : s == SystemLanguage.Russian || s == SystemLanguage.Belarusian ? Lang.Russian : Lang.English;
        }

        static void Speak(string code)
        {
            var words = code == Lang.Russian ? null : Resources.Load<TextAsset>("Texts/" + code);
            Lang.Use(code, words == null ? null : System.Text.Encoding.UTF8.GetString(words.bytes));
        }

        /// <summary>Следующий язык по кругу. Надписи, которые уже на экране, надо построить заново.</summary>
        public static void NextLanguage()
        {
            string code = Lang.All[(Lang.Index + 1) % Lang.All.Length];
            PlayerPrefs.SetString(LangKey, code);
            Speak(code);
        }

        // ---------- Страницы ----------
        /// <summary>Открывает страницу в браузере. Ложь, если адрес ещё не вписан.</summary>
        public static bool Page(string url)
        {
            if (url.Contains("example.com")) return false;
            Application.OpenURL(url);
            return true;
        }

        // ---------- Вибрация ----------
        public static void SetBuzz(bool on)
        {
            BuzzOn = on;
            PlayerPrefs.SetInt(BuzzKey, on ? 1 : 0);
            Feel(Buzz.Medium); // сразу чувствуется, что включили
        }

        public static void Feel(Buzz force)
        {
            if (!BuzzOn || Time.unscaledTime < quiet && force != Buzz.Heavy) return;
            quiet = Time.unscaledTime + BuzzPause;
            Shake(force);
        }

#if UNITY_ANDROID && !UNITY_EDITOR
        static AndroidJavaObject motor;
        static int version;

        static void Shake(Buzz force)
        {
            long ms = force == Buzz.Light ? 14 : force == Buzz.Medium ? 28 : 60;
            int power = force == Buzz.Light ? 70 : force == Buzz.Medium ? 140 : 255;
            try
            {
                if (motor == null)
                {
                    using (var build = new AndroidJavaClass("android.os.Build$VERSION")) version = build.GetStatic<int>("SDK_INT");
                    using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
                    using (var activity = player.GetStatic<AndroidJavaObject>("currentActivity"))
                        motor = activity.Call<AndroidJavaObject>("getSystemService", "vibrator");
                }
                if (version < 26) { motor.Call("vibrate", ms); return; }
                using (var effects = new AndroidJavaClass("android.os.VibrationEffect"))
                using (var effect = effects.CallStatic<AndroidJavaObject>("createOneShot", ms, power))
                    motor.Call("vibrate", effect);
            }
            catch (System.Exception)
            {
                // Из-за этого вызова Unity сама впишет в манифест разрешение на вибрацию
                if (force == Buzz.Heavy) Handheld.Vibrate();
            }
        }
#elif UNITY_IOS && !UNITY_EDITOR
        // Assets/Plugins/iOS/EmberHaptics.mm
        [DllImport("__Internal")] static extern void EmberHaptic(int force);
        static void Shake(Buzz force) { EmberHaptic((int)force); }
#else
        static void Shake(Buzz force) { }
#endif
    }
}
