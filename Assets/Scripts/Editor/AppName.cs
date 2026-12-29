using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using UnityEditor.Android;
#if UNITY_IOS
using UnityEditor;
using UnityEditor.Callbacks;
using UnityEditor.iOS.Xcode;
#endif

namespace Ember.EditorTools
{
    /// <summary>
    /// Имя под иконкой на языке телефона. Языки те же, что в Core/Lang.cs: белорусский телефон видит русское имя,
    /// все остальные английское, так же ведёт себя и сама игра. Имена вписываются в готовый проект Android или Xcode при сборке.
    /// </summary>
    public class AppName : IPostGenerateGradleAndroidProject
    {
        const string Common = "Ember Squad";
        static readonly string[,] Names = { { "en", Common }, { "ru", "Отряд Искры" }, { "be", "Отряд Искры" }, { "uk", "Загін Іскри" } };

        public int callbackOrder { get { return 0; } }

        /// <summary>Android: у каждого языка своя папка values. Путь ведёт к модулю unityLibrary, имя игры лежит в соседнем launcher.</summary>
        public void OnPostGenerateGradleAndroidProject(string path)
        {
            string res = Path.Combine(path, "../launcher/src/main/res");
            if (!Directory.Exists(res)) res = Path.Combine(path, "src/main/res");
            for (int i = 0; i < Names.GetLength(0); i++)
            {
                string folder = Directory.CreateDirectory(Path.Combine(res, "values-" + Names[i, 0])).FullName;
                File.WriteAllText(Path.Combine(folder, "app_name.xml"),
                    "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n<resources>\n    <string name=\"app_name\">" + Names[i, 1] + "</string>\n</resources>\n");
            }
            // Имя для всех остальных языков Unity уже записала сама, взяв его из настроек проекта
            string rest = Path.Combine(res, "values/strings.xml");
            if (File.Exists(rest)) File.WriteAllText(rest, Regex.Replace(File.ReadAllText(rest), "(<string name=\"app_name\"[^>]*>)[^<]*", "$1" + Common));
        }

#if UNITY_IOS
        /// <summary>iOS: папка «язык.lproj» с файлом InfoPlist.strings у каждого языка.</summary>
        [PostProcessBuild]
        public static void OnPostprocessBuild(BuildTarget target, string path)
        {
            if (target != BuildTarget.iOS) return;
            string file = PBXProject.GetPBXProjectPath(path);
            var project = new PBXProject();
            project.ReadFromFile(file);
            string app = project.GetUnityMainTargetGuid();
            for (int i = 0; i < Names.GetLength(0); i++)
            {
                string folder = Names[i, 0] + ".lproj";
                Directory.CreateDirectory(Path.Combine(path, folder));
                File.WriteAllText(Path.Combine(path, folder, "InfoPlist.strings"), "\"CFBundleDisplayName\" = \"" + Names[i, 1] + "\";\n", new UTF8Encoding(false));
                if (project.ContainsFileByProjectPath(folder)) continue;
                project.AddFileToBuild(app, project.AddFolderReference(folder, folder));
            }
            project.WriteToFile(file);

            string info = Path.Combine(path, "Info.plist");
            var list = new PlistDocument();
            list.ReadFromFile(info);
            list.root.SetString("CFBundleDisplayName", Common);
            list.root.SetString("CFBundleDevelopmentRegion", "en");
            list.WriteToFile(info);
        }
#endif
    }
}
