using System;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Покупки за деньги. Сейчас магазин не подключён, поэтому покупка либо тестовая, либо недоступна.
    /// Чтобы продавать по-настоящему, замените тело Buy и Price вызовами Unity In-App Purchasing.
    /// </summary>
    public static class Purchases
    {
        /// <summary>
        /// Тестовые покупки бесплатны. Они работают в редакторе, в отладочной сборке и пока идентификатор
        /// приложения начинается с com.example. Такой идентификатор магазины не принимают,
        /// поэтому в выпущенной игре бесплатных покупок не будет.
        /// </summary>
        public static bool Test { get { return Application.isEditor || Debug.isDebugBuild || Application.identifier.StartsWith("com.example."); } }

        /// <summary>Цена для кнопки. Настоящий магазин возвращает её уже в валюте игрока.</summary>
        public static string Price(PackDef pack) { return pack.Price; }

        /// <summary>Та же цена числом. Настоящий магазин отдаёт её рядом со строкой, от неё считается выгода больших наборов.</summary>
        public static float Cost(PackDef pack) { return pack.Cost; }

        /// <summary>На сколько процентов больше кристаллов за те же деньги, чем в первом наборе.</summary>
        public static int Gain(PackDef pack)
        {
            PackDef first = Content.Packs[0];
            return Mathf.FloorToInt((pack.Crystals / Cost(pack) / (first.Crystals / Cost(first)) - 1) * 100 + 0.01f);
        }

        /// <summary>done(true) вызывается только после того, как магазин подтвердил оплату.</summary>
        public static void Buy(PackDef pack, Action<bool> done) { done(Test); }
    }
}
