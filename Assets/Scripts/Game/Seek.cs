using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Окно «Где искать»: клетки, меченые звери и сундуки, которые дают копии героя.</summary>
    public partial class Hud
    {
        const int SeekRows = 5;

        /// <summary>back — какое окно вернуть, когда это закроют.</summary>
        void OpenSources(string id, UnityEngine.Events.UnityAction back)
        {
            HeroDef h = Content.Hero(id);
            List<HeroSource> all = world.Sources(id);
            int count = Mathf.Min(SeekRows, all.Count);
            Transform box = Open(Lang.T("Где искать"), 306 + (count + 1) * 92);
            Opened = "sources";
            Vector2 top = new Vector2(0.5f, 1);
            var x = Ui.Btn("back", box, new Vector2(0, 1), new Vector2(46, -44), new Vector2(64, 64), Ui.Blue, () => { Click(); Close(); back(); });
            Ui.Icn("arrow", x.targetGraphic.transform, C, Vector2.zero, 42).transform.localRotation = Quaternion.Euler(0, 0, 90);

            Transform card = Ui.Pic("kit_card", box, top, new Vector2(0, -152), new Vector2(636, 132), Color.white, 1.8f).transform;
            if (Painted(h))
            {
                Color tone = Ui.RarityColor(h.Rarity);
                Ui.Pic("glow", card, new Vector2(0, 0.5f), new Vector2(66, 0), new Vector2(190, 146), new Color(tone.r, tone.g, tone.b, 0.75f));
                Ui.Icn("bust_" + id, card, new Vector2(0, 0.5f), new Vector2(64, 10), 148);
            }
            else Ui.Icn("hero_" + id, card, new Vector2(0, 0.5f), new Vector2(70, 0), 118);
            int have = world.CopiesOf(id), next = Content.NextStar(have);
            Ui.Label(h.Name, card, new Vector2(0, 0.5f), new Vector2(386, 30), new Vector2(480, 44), 34, Color.white, TextAnchor.MiddleLeft);
            Ui.Label(have == 0 ? Lang.T("Копий пока нет") : next == 0 ? Lang.T("Копий: ") + have + Lang.T(", все звёзды горят") : Lang.T("Копий: ") + have + Lang.T(", до звезды ещё ") + (next - have), card, new Vector2(0, 0.5f), new Vector2(386, -4), new Vector2(480, 30), 21, Ui.Gold, TextAnchor.MiddleLeft, false);
            Ui.Label(have == 0 ? h.Title + Lang.T(", урон ") + Ui.Num(world.HeroDamage(h, 1)) : Lang.T("Ещё одна копия: ") + "+" + Ui.Num(world.CopyGain(h)) + Lang.T(" урона") + ", " + Percent(CopyShare(h)), card, new Vector2(0, 0.5f), new Vector2(386, -34), new Vector2(480, 30), 19, Ui.Cream, TextAnchor.MiddleLeft, false);

            for (int i = 0; i < count; i++)
            {
                HeroSource s = all[i];
                Enemy e = s.Enemy;
                int land = Ember.Core.Map.ZoneOf(e.Home);
                bool cage = e.Def.Static;
                Transform row = Row(box, i, s.Ready);
                if (cage) Badge(row, "cage", Ui.Panel); else Badge(row, FoeFace(e.Def), Models.Cloth(id), 62);
                Ui.Label(cage ? Lang.T("Клетка") : e.Def.Name, row, new Vector2(0, 0.5f), new Vector2(270, 15), new Vector2(342, 34), e.Def.Name.Length > 20 ? 21 : 23, Color.white, TextAnchor.MiddleLeft);
                Ui.Label(Story.Lands[land] + (s.Shut ? "" : ", " + Mathf.RoundToInt(V2.Dist(e.Home, world.Pos)) + Lang.T(" м")), row, new Vector2(0, 0.5f), new Vector2(264, -16), new Vector2(330, 28), 17, Ui.Cream, TextAnchor.MiddleLeft, false);
                if (s.Ready) Go(row, "seek " + i, Lang.T("Найти"), Ui.Blue, () => { Seek = e; Flag = null; Click(); Close(); });
                else
                {
                    string why = world.Locked(e) ? Lang.T("После\n") + Content.Enemy(h.Boss).Of
                        : land > world.OpenGates ? Lang.T("После\n") + Content.GateBoss(land).Of
                        : s.Shut ? Lang.T("Сначала\nосвободи героя")
                        : e.RevivesLeft > 0 ? Lang.T("Вернётся\nчерез ") + Ui.Clock(e.RespawnLeft) : Lang.T("Вернётся\nзавтра");
                    Ui.Label(why, row, new Vector2(1, 0.5f), new Vector2(-96, 0), new Vector2(184, 60), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
                }
            }

            float chance = world.HeroOpen(h) ? world.ChestChance(h) : 0;
            Transform shop = Row(box, count, chance > 0);
            Badge(shop, "chest", Ui.Panel);
            Ui.Label(Lang.T("Сундуки лавки"), shop, new Vector2(0, 0.5f), new Vector2(264, 15), new Vector2(330, 34), 23, Color.white, TextAnchor.MiddleLeft);
            Ui.Label(chance > 0 ? Lang.T("Шанс этого героя ") + Percent(Mathf.Round(chance * 1000) / 1000) : Lang.T("Герой ещё закрыт"), shop, new Vector2(0, 0.5f), new Vector2(264, -16), new Vector2(330, 28), 17, Ui.Cream, TextAnchor.MiddleLeft, false);
            if (chance > 0) Go(shop, "seek shop", Lang.T("В лавку"), MeshKit.Hex(0x45B04F), () => { Click(); OpenShop(ShopHeroes); });
            else Ui.Label(Lang.T("После\n") + Content.Enemy(h.Boss).Of, shop, new Vector2(1, 0.5f), new Vector2(-96, 0), new Vector2(184, 60), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            Ui.Label(Lang.T("Меченый зверь носит цвета героя, победа даёт копию"), box, new Vector2(0.5f, 0), new Vector2(0, 36), new Vector2(640, 40), 18, new Color(0.72f, 0.77f, 0.84f, 1), TextAnchor.MiddleCenter, false);
        }

        static Transform Row(Transform box, int i, bool on) { return Ui.Pic(on ? "kit_card" : "kit_well", box, new Vector2(0.5f, 1), new Vector2(0, -270 - i * 92), new Vector2(636, 84), new Color(1, 1, 1, on ? 1 : 0.75f), 2f).transform; }

        static void Badge(Transform row, string icon, Color tone, float size = 42)
        {
            Ui.Pic("circle", row, new Vector2(0, 0.5f), new Vector2(50, 0), new Vector2(66, 66), Ui.Ink);
            Ui.Pic("circle", row, new Vector2(0, 0.5f), new Vector2(50, 0), new Vector2(58, 58), tone);
            Ui.Icn(icon, row, new Vector2(0, 0.5f), new Vector2(50, 0), size);
        }

        void Go(Transform row, string name, string text, Color face, UnityEngine.Events.UnityAction act)
        {
            Button b = Ui.Btn(name, row, new Vector2(1, 0.5f), new Vector2(-92, 0), new Vector2(160, 58), face, act);
            Ui.Label(text, b.targetGraphic.transform, C, Vector2.zero, new Vector2(156, 44), 23, Color.white);
        }
    }
}
