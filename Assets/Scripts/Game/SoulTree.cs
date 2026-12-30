using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Кнопка Древа душ и вкладка «Души» в лавке. Само окно в TreeWindow.cs.</summary>
    public partial class Hud
    {
        static readonly string[] BoonIcons = { "crit", "eye", "edge", "burst", "heart", "regen", "armor", "veil", "soul", "up", "crystal", "clock" };
        internal static readonly Color[] BranchColors = { MeshKit.Hex(0xE4572E), MeshKit.Hex(0x3FA45B), MeshKit.Hex(0x8F5BD0) };
        static readonly Color SoulInk = MeshKit.Hex(0x9CF6FF), SoulDeep = MeshKit.Hex(0x1C7F9C);
        /// <summary>Как зовут Древо в каждом возрасте.</summary>
        static readonly string[] TreeAges = { "Росток", "Молодое деревце", "Крепкое Древо", "Древо в цвету" };

        Button treeButton;
        GameObject treeDot;
        Text treeCount;
        Image treeFace, treeSoul;
        float soulPulse;

        void BuildTreeButton()
        {
            treeButton = Ui.Btn("tree", safe, new Vector2(1, 0.5f), new Vector2(-64, -194), new Vector2(104, 112), Color.white, OpenTree, "hud_dusk", 1.45f);
            Transform face = treeButton.targetGraphic.transform;
            treeFace = Ui.Icn("tree", face, C, new Vector2(0, 17), 90);
            treeSoul = Ui.Icn("soul", face, C, new Vector2(-26, -36), 30);
            treeCount = Ui.Label("", face, C, new Vector2(14, -37), new Vector2(66, 28), 21, SoulInk);
            treeDot = Dot(face, new Vector2(1, 1), new Vector2(-10, -10), 30);
        }

        void RefreshTreeButton()
        {
            treeCount.text = Ui.Num(world.Souls);
            treeDot.SetActive(world.AnyBoon);
        }

        /// <summary>Душа долетела: кнопка Древа вздрагивает.</summary>
        public void SoulPulse() { soulPulse = 1; }

        void TickTree(float dt, float time, Camera cam)
        {
            TickTreeWindow(dt, time, cam);
            if (soulPulse <= 0) return;
            soulPulse = Mathf.Max(0, soulPulse - dt * 3);
            treeFace.rectTransform.localScale = Vector3.one * (1 + Mathf.Sin(soulPulse * Mathf.PI) * 0.22f);
        }

        // ---------- Лавка ----------
        /// <summary>Души: одна в день бесплатно, остальные за кристаллы.</summary>
        System.Action SoulTab(Transform box)
        {
            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0);
            if (!world.TreeAwake)
            {
                Ui.Icn("tree", box, C, new Vector2(0, 245), 270).color = new Color(0.45f, 0.5f, 0.6f, 1);
                Ui.Icn("lock", box, C, new Vector2(0, 208), 100);
                Ui.Label(Lang.T("Древо душ ещё спит"), box, C, new Vector2(0, 76), new Vector2(600, 60), 38, Ui.Gold);
                Ui.Label(Lang.T("Победи ") + Content.Enemy(Content.TreeBoss).Of + Lang.T(", и души побеждённых врагов\nначнут собираться у тебя в лагере"), box, C, new Vector2(0, 6), new Vector2(600, 80), 23, Ui.Cream, TextAnchor.MiddleCenter, false);
                // Что оно умеет: три ветви и их дары
                for (int b = 0; b < Content.Branches.Length; b++)
                {
                    Transform limb = Ui.Pic("kit_card", box, C, new Vector2((b - 1) * 208, -208), new Vector2(200, 296), Color.white, 1.7f).transform;
                    Ui.Pic("panel", limb, top, new Vector2(0, -32), new Vector2(184, 48), BranchColors[b], 2.6f);
                    Ui.Label(Content.Branches[b], limb, top, new Vector2(0, -32), new Vector2(176, 42), 26, Color.white);
                    for (int i = 0; i < Content.BoonsInBranch; i++)
                    {
                        int boon = b * Content.BoonsInBranch + i;
                        var at = new Vector2(i % 2 * 92 - 46, -112 - i / 2 * 116);
                        Ui.Icn(BoonIcons[boon], limb, top, at - new Vector2(0, 10), 84);
                    }
                }
                return () => { };
            }
            var go = Ui.Btn("to tree", box, top, new Vector2(0, -132), new Vector2(620, 84), Ui.Ink, OpenTree);
            Transform gf = go.targetGraphic.transform;
            Ui.Icn("tree", gf, new Vector2(0, 0.5f), new Vector2(50, 2), 74);
            var about = Ui.Label("", gf, C, new Vector2(10, 0), new Vector2(440, 60), 24, SoulInk);
            Ui.Icn("arrow", gf, new Vector2(1, 0.5f), new Vector2(-38, 0), 40).rectTransform.localRotation = Quaternion.Euler(0, 0, -90);
            int n = Content.SoulPacks.Length;
            var pay = new Button[n]; var price = new Text[n]; var gem = new Image[n];
            for (int i = 0; i < n; i++)
            {
                int k = i;
                SoulPack p = Content.SoulPacks[i];
                Transform card = Ui.Pic("kit_card", box, top, new Vector2(i % 2 == 0 ? -158 : 158, -366 - i / 2 * 374), new Vector2(306, 362), Color.white, 1.7f).transform;
                Ui.Label(p.Souls + " " + Lang.Many(p.Souls, "душа", "души", "душ"), card, top, new Vector2(0, -34), new Vector2(290, 44), 32, Color.white);
                Transform pic = Goods("souls" + (i + 1), card, top, new Vector2(0, -164), 200, MeshKit.Hex(0x49D6F0), 2 + i);
                pay[i] = Ui.Btn("souls " + i, card, low, new Vector2(0, 50), new Vector2(262, 70), Ui.Green, () =>
                {
                    bool ok = world.BuySouls(k);
                    if (OnSound != null) OnSound(ok ? "buy" : "no");
                    if (ok) { Pop(pic); Shower("soul", box, card, pic, new Vector2(-260, -130), Mathf.Min(14, p.Souls + 2), 52); }
                    Refresh();
                });
                Transform f = pay[i].targetGraphic.transform;
                gem[i] = Ui.Icn("crystal", f, C, new Vector2(-36, 0), 42);
                price[i] = Ui.Label("", f, C, new Vector2(p.Price == 0 ? 0 : 24, 0), new Vector2(p.Price == 0 ? 240 : 110, 54), p.Price == 0 ? 27 : 31, Color.white);
                gem[i].gameObject.SetActive(p.Price > 0);
            }
            return () =>
            {
                about.text = Lang.T("Душ: ") + Ui.Num(world.Souls) + ". " + (world.AnyBoon ? Lang.T("Хватает на дар!") : Lang.T(TreeAges)[world.TreeStage]);
                for (int i = 0; i < n; i++)
                {
                    SoulPack p = Content.SoulPacks[i];
                    bool can = p.Price == 0 ? world.SoulFree : world.Crystals >= p.Price;
                    price[i].text = p.Price > 0 ? p.Price.ToString() : world.SoulFree ? Lang.T("Бесплатно") : Lang.T("Завтра");
                    Ui.SetFace(pay[i], can ? p.Price == 0 ? MeshKit.Hex(0x45B04F) : Ui.Ember : Ui.Grey);
                }
            };
        }
    }
}
