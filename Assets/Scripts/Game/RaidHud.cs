using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Табличка набега на месте задания: чей посёлок, насколько он цел и сколько врагов осталось.
    /// Пока набег идёт, дорожка на земле ведёт к посёлку. Нажатие отпускает её к заданию и обратно.
    /// </summary>
    public partial class Hud
    {
        const float RaidBarWide = 178;

        RectTransform raidBox, raidFill;
        Image raidIcon, raidLook;
        Text raidTitle, raidLeft;
        int raidShown = -1, raidCount = -1;
        float raidIn, raidWas = 1, raidShake;
        bool raidPath = true;

        void BuildRaid()
        {
            raidBox = Ui.Pic("panel", safe, new Vector2(1, 1), new Vector2(-196, -64), new Vector2(364, 100), new Color(0.36f, 0.12f, 0.13f, 0.95f), 2f).rectTransform;
            raidBox.gameObject.name = "raid";
            var press = raidBox.gameObject.AddComponent<Button>();
            press.targetGraphic = raidBox.GetComponent<Image>();
            press.transition = Selectable.Transition.None;
            press.onClick.AddListener(TurnPath);
            var left = new Vector2(0, 0.5f);
            raidIcon = Ui.Icn("raid", raidBox, left, new Vector2(44, 0), 72);
            raidTitle = Ui.Label("", raidBox, left, new Vector2(220, 22), new Vector2(264, 34), 24, MeshKit.Hex(0xFFD9A0), TextAnchor.MiddleLeft);
            Ui.Pic("panel", raidBox, left, new Vector2(88 + RaidBarWide * 0.5f, -20), new Vector2(RaidBarWide + 8, 30), MeshKit.Hex(0x0F151D), 3f);
            raidLook = Ui.Pic("panel", raidBox, left, new Vector2(88, -20), new Vector2(RaidBarWide, 22), Ui.Green, 3.8f);
            raidFill = raidLook.rectTransform;
            raidFill.pivot = left;
            Ui.Icn("skull", raidBox, left, new Vector2(293, -20), 36);
            raidLeft = Ui.Label("", raidBox, left, new Vector2(334, -20), new Vector2(50, 34), 25, Color.white, TextAnchor.MiddleLeft);
            raidBox.gameObject.SetActive(false);
        }

        /// <summary>Куда вести отряд, пока посёлок в осаде: к околице, а внутри к ближайшему из ватаги.</summary>
        public bool RaidGoal(out V2 goal)
        {
            goal = new V2(0, 0);
            if (!raidPath || world.RaidLand < 0 || world.RaidStage == RaidStage.Leave || world.InTower) return false;
            goal = world.Village(world.RaidLand).Porch;
            if (V2.Dist(goal, world.Pos) > 9) return true;
            Enemy near = null;
            for (int i = 0; i <= Content.Raids[world.RaidLand].Count; i++)
            {
                Enemy e = world.Raider(i);
                if (e.Alive && (near == null || V2.Dist(e.Pos, world.Pos) < V2.Dist(near.Pos, world.Pos))) near = e;
            }
            if (near != null) goal = near.Pos;
            return near != null;
        }

        void TurnPath()
        {
            if (world.RaidLand < 0 || world.Dead) return;
            Click();
            // Своя метка важнее набега, поэтому, когда просят дорогу к посёлку, она уступает
            raidPath = !raidPath || Flag.HasValue || Seek != null;
            if (raidPath) { Flag = null; Seek = null; }
            Toast("raid", Content.Hamlets[world.RaidLand].Name, raidPath ? Lang.T("Дорожка ведёт к посёлку") : Lang.T("Дорожка снова ведёт к заданию"));
        }

        void TickRaid(float dt, float time)
        {
            bool now = world.RaidLand >= 0 && world.RaidStage != RaidStage.Leave && !world.InTower;
            raidIn = Mathf.MoveTowards(raidIn, now ? 1 : 0, dt * 3.4f);
            bool on = raidIn > 0;
            if (raidBox.gameObject.activeSelf != on) raidBox.gameObject.SetActive(on);
            if (!on) { raidShown = -1; return; }

            // Табличка набега выезжает справа, задание уходит туда же
            float k = Smooth(raidIn);
            raidShake = Mathf.MoveTowards(raidShake, 0, dt * 5);
            questBox.anchoredPosition += new Vector2(k * 400, 0);
            raidBox.anchoredPosition += new Vector2((1 - k) * 400 + Mathf.Sin(time * 80) * 4 * raidShake, 0);
            raidIcon.rectTransform.localScale = Vector3.one * (1 + Mathf.Abs(Mathf.Sin(time * 4)) * 0.09f);
            if (!now) return;

            if (raidShown != world.RaidLand)
            {
                raidShown = world.RaidLand;
                raidPath = true;
                raidWas = 1;
                raidCount = -1;
                raidTitle.text = Lang.T("Набег: ") + Content.Hamlets[raidShown].Name;
                raidTitle.fontSize = Mathf.Min(24, Mathf.FloorToInt(264 / (raidTitle.text.Length * 0.58f)));
            }
            float whole = world.RaidHouse;
            if (whole < raidWas - 0.03f) { raidWas = whole; raidShake = 1; }
            raidFill.sizeDelta = new Vector2(RaidBarWide * Mathf.Max(0.06f, whole), 22);
            raidLook.color = whole > 0.6f ? Ui.Green : whole > 0.3f ? MeshKit.Hex(0xE8A33A) : Ui.Red;
            int left = world.RaidLeft;
            if (raidCount != left) { raidCount = left; raidLeft.text = left.ToString(); }
        }
    }
}
