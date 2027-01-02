using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Ember.EditorTools
{
    /// <summary>
    /// При первом открытии создаёт сцену и ставит настройки для телефонов.
    /// Дальше ничего не трогает: признак первого запуска — отсутствие файла сцены.
    /// </summary>
    [InitializeOnLoad]
    public static class ProjectSetup
    {
        const string ScenePath = "Assets/Scenes/Main.unity";
        const string BundleId = "com.example.embersquad"; // поменяйте до публикации: после выхода в магазин id не меняется

        static ProjectSetup()
        {
            EditorApplication.playModeStateChanged += OnPlayMode;
            EditorApplication.delayCall += () =>
            {
                if (EditorApplication.isPlayingOrWillChangePlaymode) return;
                if (!File.Exists(ScenePath)) Run();
                KeepInstancing();
            };
        }

        [MenuItem("Отряд Искры/Настроить проект заново")]
        public static void Run()
        {
            PlayerSettings.companyName = "My Studio";
            PlayerSettings.productName = "Отряд Искры";
            PlayerSettings.bundleVersion = "0.1.0";
            PlayerSettings.colorSpace = ColorSpace.Gamma; // палитра моделей подобрана под Gamma
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.Portrait;
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, BundleId);
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.iOS, BundleId);
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            Switch("appleEnableProMotion"); // без этого iPhone не покажет больше 60 кадров в секунду
            PlayerSettings.gcIncremental = true; // память убирается понемногу каждый кадр, а не разом
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            var icon = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/AppIcon.png");
            if (icon != null) PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { icon }, IconKind.Any);
            LaunchScreen();

            if (!File.Exists(ScenePath))
            {
                Directory.CreateDirectory("Assets/Scenes");
                Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                EditorSceneManager.SaveScene(scene, ScenePath);
            }
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
            Debug.Log("Отряд Искры: проект настроен. Нажмите Play.");
        }

        /// <summary>
        /// Экран запуска: пламя на том же тёмном поле, на котором игра потом показывает название.
        /// Заставка Unity выключена, чтобы между нажатием на иконку и костром было меньше экранов.
        /// </summary>
        static void LaunchScreen()
        {
            var dark = new Color32(0x1B, 0x24, 0x30, 0xFF);
            PlayerSettings.SplashScreen.show = false;
            PlayerSettings.SplashScreen.backgroundColor = dark;
            var flame = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Launch.png");
            if (flame == null) return;
            PlayerSettings.iOS.SetLaunchScreenImage(flame, iOSLaunchScreenImageType.iPhonePortraitImage);
            PlayerSettings.iOS.SetLaunchScreenImage(flame, iOSLaunchScreenImageType.iPadImage);
            PlayerSettings.iOS.SetiPhoneLaunchScreenType(iOSLaunchScreenType.ImageAndBackgroundRelative);
            PlayerSettings.iOS.SetiPadLaunchScreenType(iOSLaunchScreenType.ImageAndBackgroundRelative);
            PlayerSettings.Android.splashScreenScale = AndroidSplashScreenScale.Center;
            Change("iOSLaunchScreenBackgroundColor", p => p.colorValue = dark);
            Change("iOSLaunchScreeniPadBackgroundColor", p => p.colorValue = dark);
            Change("iOSLaunchScreenFillPct", p => p.floatValue = 60);
            Change("iOSLaunchScreeniPadFillPct", p => p.floatValue = 40);
            Change("androidSplashScreen", p => p.objectReferenceValue = flame);
        }

        static void Switch(string setting) { Change(setting, p => p.boolValue = true); }

        /// <summary>Меняет настройку, для которой у PlayerSettings нет открытого свойства. Имя такое же, как в ProjectSettings.asset.</summary>
        static void Change(string setting, System.Action<SerializedProperty> set)
        {
            foreach (PlayerSettings all in Resources.FindObjectsOfTypeAll<PlayerSettings>())
            {
                var file = new SerializedObject(all);
                SerializedProperty p = file.FindProperty(setting);
                if (p == null) { Debug.LogWarning("Отряд Искры: в этой версии Unity нет настройки " + setting); continue; }
                set(p);
                file.ApplyModifiedPropertiesWithoutUndo();
            }
        }

        /// <summary>
        /// Материалы создаются в коде, и сборка решила бы, что инстансинг никому не нужен. Этот материал в Resources
        /// оставляет нужный вариант шейдера, тогда деревья и камни рисуются пачками.
        /// </summary>
        static void KeepInstancing()
        {
            const string path = "Assets/Resources/Models/instancing.mat";
            var shader = AssetDatabase.LoadAssetAtPath<Shader>("Assets/Resources/Shaders/EmberLit.shader");
            if (shader == null || File.Exists(path)) return;
            AssetDatabase.CreateAsset(new Material(shader) { enableInstancing = true }, path);
            AssetDatabase.SaveAssets();
        }

        [MenuItem("Отряд Искры/Собрать APK для Android")]
        public static void BuildAndroid() { Build(BuildTarget.Android, "Builds/EmberSquad.apk"); }

        [MenuItem("Отряд Искры/Собрать проект Xcode для iOS")]
        public static void BuildIos() { Build(BuildTarget.iOS, "Builds/iOS"); }

        const string Checking = "ember.checkup";

        /// <summary>
        /// Запускает игру, и она сама обходит все земли и окна. Снимки, скорость и ошибки складывает в папку Checkup
        /// рядом с Assets. Прогресс игрока не меняется.
        /// </summary>
        [MenuItem("Отряд Искры/Проверить игру (полторы минуты)")]
        public static void Check()
        {
            PlayerPrefs.SetInt(Checking, 1);
            PlayerPrefs.Save();
            SessionState.SetBool(Checking, true);
            if (File.Exists(ScenePath) && EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) EditorSceneManager.OpenScene(ScenePath);
            EditorApplication.isPlaying = true;
        }

        /// <summary>Игру остановили после проверки: показываем папку с отчётом.</summary>
        static void OnPlayMode(PlayModeStateChange state)
        {
            if (state != PlayModeStateChange.EnteredEditMode || !SessionState.GetBool(Checking, false)) return;
            SessionState.EraseBool(Checking);
            if (File.Exists("Checkup/report.txt")) EditorUtility.RevealInFinder("Checkup/report.txt");
        }

        [MenuItem("Отряд Искры/Стереть сохранение")]
        public static void ClearSave() { PlayerPrefs.DeleteAll(); PlayerPrefs.Save(); }

        static void Build(BuildTarget target, string path)
        {
            Directory.CreateDirectory("Builds");
            var report = BuildPipeline.BuildPlayer(new[] { ScenePath }, path, target, BuildOptions.None);
            if (report.summary.result == UnityEditor.Build.Reporting.BuildResult.Succeeded) EditorUtility.RevealInFinder(path);
        }
    }

    /// <summary>
    /// Настройки картинок при импорте: иконки без сжатия, чтобы края оставались чистыми,
    /// фактура земли повторяется, атлас частиц — нет.
    /// </summary>
    public class ArtImport : AssetPostprocessor
    {
        /// <summary>Музыка и фон лежат в памяти сжатыми, короткие звуки распакованы заранее, чтобы не опаздывали.</summary>
        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/Resources/Audio/")) return;
            var a = (AudioImporter)assetImporter;
            bool small = assetPath.StartsWith("Assets/Resources/Audio/Sfx/");
            AudioImporterSampleSettings s = a.defaultSampleSettings;
            s.loadType = small ? AudioClipLoadType.DecompressOnLoad : AudioClipLoadType.CompressedInMemory;
            s.compressionFormat = small ? AudioCompressionFormat.ADPCM : AudioCompressionFormat.Vorbis;
            s.quality = 0.5f;
            a.defaultSampleSettings = s;
            a.forceToMono = small;
        }

        void OnPreprocessTexture()
        {
            var t = (TextureImporter)assetImporter;
            if (assetPath.StartsWith("Assets/Resources/Icons/"))
            {
                t.textureType = TextureImporterType.Sprite;
                t.mipmapEnabled = true;
                t.alphaIsTransparency = true;
                // Большие живописные картинки сжаты, иначе вывески лавки заняли бы в памяти вчетверо больше
                bool art = assetPath.Contains("/bust_") || assetPath.Contains("/hall_") || assetPath.Contains("/lair_");
                t.textureCompression = art ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Uncompressed;
            }
            else if (assetPath.StartsWith("Assets/Resources/Models/env/"))
            {
                bool ground = assetPath.EndsWith("detail.png") || assetPath.EndsWith("soil.png") || assetPath.EndsWith("lava.png") || assetPath.EndsWith("matter.png") || assetPath.EndsWith("scar.png");
                t.textureType = TextureImporterType.Default;
                t.wrapMode = ground ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
                t.mipmapEnabled = true;
                t.anisoLevel = ground ? 4 : 1;
                t.textureCompression = ground || assetPath.EndsWith("particles.png") ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Uncompressed;
            }
            else if (assetPath.StartsWith("Assets/Resources/Skins/"))
            {
                // Рисованные текстуры: видно их и вблизи, и с высоты, поэтому нужны уменьшенные копии. Герои и снаряжение бывают во весь экран,
                // им сжатие обычное (на телефоне ASTC 6x6); врагов и боссов много, им хватает экономного (ASTC 8x8), так они занимают почти вдвое меньше
                bool near = assetPath.Contains("/hero_") || assetPath.EndsWith("kit.jpg");
                t.textureType = TextureImporterType.Default;
                t.wrapMode = TextureWrapMode.Clamp;
                t.mipmapEnabled = true;
                t.anisoLevel = 2;
                t.textureCompression = near ? TextureImporterCompression.Compressed : TextureImporterCompression.CompressedLQ;
            }
            else if (assetPath.StartsWith("Assets/Resources/Atlas/"))
            {
                // Снимок мира для карты и облака над ней: сжатые, иначе они заняли бы в памяти вшестеро больше
                bool clouds = assetPath.EndsWith("clouds.png");
                t.textureType = TextureImporterType.Default;
                t.npotScale = TextureImporterNPOTScale.None;
                t.maxTextureSize = 4096;
                t.wrapMode = TextureWrapMode.Clamp;
                t.mipmapEnabled = true;
                t.alphaIsTransparency = clouds;
                t.textureCompression = clouds ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Compressed;
            }
            else if (assetPath.StartsWith("Assets/Resources/Far/"))
            {
                // Дали и облака: полупрозрачные края, поэтому сжатие получше
                t.textureType = TextureImporterType.Default;
                t.npotScale = TextureImporterNPOTScale.None;
                t.maxTextureSize = 2048;
                t.wrapMode = TextureWrapMode.Clamp;
                t.mipmapEnabled = true;
                t.alphaIsTransparency = true;
                t.textureCompression = TextureImporterCompression.CompressedHQ;
            }
            else if (assetPath.StartsWith("Assets/Resources/Loading/"))
            {
                // Картины экрана загрузки: всегда во весь экран, поэтому уменьшенные копии им не нужны
                t.textureType = TextureImporterType.Default;
                t.npotScale = TextureImporterNPOTScale.None;
                t.maxTextureSize = 2048;
                t.wrapMode = TextureWrapMode.Clamp;
                t.mipmapEnabled = false;
                t.alphaIsTransparency = assetPath.EndsWith(".png");
                t.textureCompression = TextureImporterCompression.CompressedHQ;
            }
        }
    }
}
