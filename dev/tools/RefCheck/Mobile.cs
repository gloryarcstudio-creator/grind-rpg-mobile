// В справочных библиотеках редактора этого класса нет, он появляется только в сборке под телефон.
// Проверка веток телефона: dotnet build -p:DefineConstants=UNITY_ANDROID и UNITY_IOS.
#if UNITY_ANDROID
namespace UnityEngine { public static class Handheld { public static void Vibrate() { } } }
#endif
