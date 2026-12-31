using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Миникарта: кусок общего рисунка вокруг отряда. Нажатие открывает большую карту.</summary>
    public class Minimap
    {
        const float View = 34f;

        readonly World world;
        public readonly Atlas Atlas;
        readonly RawImage picture;
        readonly Clouds clouds;
        readonly RectTransform frame, board, me;
        readonly List<Image> dots = new List<Image>();
        readonly Image[] hearths, crowns, hoards, dens, shrines, boards;
        readonly Image quest, portal, altar, flag, tree, tower;
        readonly float size;
        V2 lastSeen = new V2(-999, -999);
        float dotTimer;

        public Minimap(World world, Transform parent, Vector2 pos, float size, UnityEngine.Events.UnityAction open)
        {
            this.world = world;
            this.size = size;
            Atlas = new Atlas(world);

            var rim = Ui.Pic("panel", parent, new Vector2(0, 1), pos, new Vector2(size + 12, size + 12), Ui.Ink, 3f);
            rim.gameObject.name = "map";
            rim.raycastTarget = true;
            rim.gameObject.AddComponent<Button>().onClick.AddListener(open);
            frame = rim.rectTransform;
            Image sheet = Ui.Pic(Ui.Flat, frame, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(size, size), Atlas.FogColor);
            picture = Layer(frame, Atlas.Picture, new Vector2(size, size));
            picture.color = Strain.Paper(world.Circle);
            clouds = Clouds.Over(frame, Atlas, new Vector2(size, size), size / View);
            board = Ui.Node("marks", frame, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(size, size));
            hearths = new Image[world.Map.Hearths.Count];
            for (int i = 0; i < hearths.Length; i++) hearths[i] = Ui.Icn("fire", board, Vector2.zero, Vector2.zero, 22);
            crowns = new Image[world.Map.Vips.Count];
            for (int i = 0; i < crowns.Length; i++) crowns[i] = Ui.Icn("vip", board, Vector2.zero, Vector2.zero, 24);
            hoards = new Image[world.Caches.Count];
            for (int i = 0; i < hoards.Length; i++) hoards[i] = Ui.Icn("gear_hoard", board, Vector2.zero, Vector2.zero, 28);
            dens = new Image[world.Map.Dens.Count];
            for (int i = 0; i < dens.Length; i++) dens[i] = Ui.Icn("den", board, Vector2.zero, Vector2.zero, 28);
            shrines = new Image[Content.Shrines.Length];
            for (int i = 0; i < shrines.Length; i++) shrines[i] = Ui.Icn(Sights.Sign(i), board, Vector2.zero, Vector2.zero, 28);
            boards = new Image[world.Map.Boards.Count];
            for (int i = 0; i < boards.Length; i++) boards[i] = Ui.Icn("board", board, Vector2.zero, Vector2.zero, 26);
            tree = Ui.Icn("tree", board, Vector2.zero, Vector2.zero, 30);
            tower = Ui.Icn("tower", board, Vector2.zero, Vector2.zero, 32);
            altar = Ui.Icn("star", board, Vector2.zero, Vector2.zero, 26);
            portal = Ui.Icn("portal", board, Vector2.zero, Vector2.zero, 28);
            quest = Ui.Icn("quest", board, Vector2.zero, Vector2.zero, 26);
            flag = Ui.Icn("flag", board, Vector2.zero, Vector2.zero, 30);
            me = Ui.Icn("arrow", board, new Vector2(0.5f, 0.5f), Vector2.zero, 22).rectTransform;
            Ui.Pic("hud_map", frame, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(size + 18, size + 18), Color.white, 1.5f); // кованая рама с тенью внутрь, как у кнопок рядом
            Ui.Icn("lens", frame, new Vector2(1, 0), new Vector2(-12, 14), 54); // лупа: карту можно открыть целиком
        }

        /// <summary>На вершине башни карты нет.</summary>
        public bool Shown { set { if (frame.gameObject.activeSelf != value) frame.gameObject.SetActive(value); } }

        /// <summary>Слой карты с её рисунком.</summary>
        public static RawImage Layer(Transform parent, Texture2D texture, Vector2 size)
        {
            var image = Ui.Node("map", parent, new Vector2(0.5f, 0.5f), Vector2.zero, size).gameObject.AddComponent<RawImage>();
            image.texture = texture;
            image.raycastTarget = false;
            return image;
        }

        Vector2 Place(V2 p, V2 center) { return new Vector2((p.x - center.x) / View + 0.5f, (p.y - center.y) / View + 0.5f) * size; }

        public void Tick(float dt, float time, bool hasQuest, V2 questAt, V2? flagAt)
        {
            V2 c = world.Pos;
            if (V2.Dist(c, lastSeen) > 1f) { lastSeen = c; Atlas.Look(c); }
            picture.uvRect = Atlas.Part(c.x, c.y, View, View);
            Atlas.Drift(dt);
            clouds.Show(c);
            me.localRotation = Quaternion.Euler(0, 0, -Mathf.Atan2(world.Party[0].Dir.x, world.Party[0].Dir.y) * Mathf.Rad2Deg);

            dotTimer -= dt;
            if (dotTimer > 0) return;
            dotTimer = 0.1f;
            int n = 0;
            foreach (var e in world.Enemies)
            {
                // Хранителя самоцвета горящий очаг тоже показывает, даже если до него ещё не дошли
                bool gem = world.HoldsGem(e);
                if (!e.Alive || Mathf.Abs(e.Pos.x - c.x) > View / 2 - 1 || Mathf.Abs(e.Pos.y - c.y) > View / 2 - 1 || !Atlas.Seen(e.Pos) && !e.Wanted && !(gem && Atlas.HearthIn(Map.ZoneOf(e.Home)))) continue;
                if (n == dots.Count) { var d = Ui.Pic("dot", board, Vector2.zero, Vector2.zero, new Vector2(10, 10), Ui.Red); d.transform.SetAsFirstSibling(); dots.Add(d); }
                Image dot = dots[n++];
                dot.gameObject.SetActive(true);
                bool boss = e.Def.Boss, hero = e.Def.Hero != null;
                dot.sprite = Ui.Icon(e == world.RaidLead ? "den" : gem ? "gem_" + (e.Def.Gem - 1) : e.Wanted ? "wanted" : boss ? "skull" : world.Locked(e) ? "lock" : hero ? "face_" + world.HeroOf(e) : "dot");
                dot.color = gem || boss || hero || e.Wanted || e == world.RaidLead ? Color.white : e.Haunted ? Grove.Light : e.Def.Vip > 0 ? Ui.Gold : e.Def.Damage > 0 ? Ui.Red : e.Def.Rooted ? Ui.Leaf : Ui.Cream;
                dot.rectTransform.sizeDelta = Vector2.one * (boss || e == world.RaidLead ? 24 : gem || e.Wanted ? 22 : hero ? 24 : e.Haunted ? 15 : e.Def.Rooted ? 8 : 10);
                dot.rectTransform.anchoredPosition = Place(e.Pos, c);
            }
            for (int i = n; i < dots.Count; i++) dots[i].gameObject.SetActive(false);

            for (int i = 0; i < hearths.Length; i++)
            {
                V2 h = world.Map.Hearths[i].Pos;
                bool on = Mathf.Abs(h.x - c.x) < View / 2 - 1 && Mathf.Abs(h.y - c.y) < View / 2 - 1 && (world.Lit[i] || Atlas.Seen(h));
                hearths[i].gameObject.SetActive(on);
                hearths[i].color = world.Lit[i] ? Color.white : new Color(0.6f, 0.65f, 0.72f, 0.9f);
                hearths[i].rectTransform.anchoredPosition = Place(h, c);
            }

            for (int i = 0; i < crowns.Length; i++)
            {
                VipZone z = world.Map.Vips[i];
                V2 at = z.Gate.Mid;
                bool on = z.Vip > world.Vip && Mathf.Abs(at.x - c.x) < View / 2 - 1 && Mathf.Abs(at.y - c.y) < View / 2 - 1 && Atlas.Seen(at);
                crowns[i].gameObject.SetActive(on);
                crowns[i].rectTransform.anchoredPosition = Place(at, c);
            }

            for (int i = 0; i < hoards.Length; i++)
            {
                // Горящий очаг показывает сундуки своей локации, даже если до них ещё не дошли
                V2 at = world.Caches[i].Pos;
                bool on = !world.Caches[i].Open && Mathf.Abs(at.x - c.x) < View / 2 - 3 && Mathf.Abs(at.y - c.y) < View / 2 - 3 && (Atlas.Seen(at) || Atlas.HearthIn(Map.ZoneOf(at)));
                hoards[i].gameObject.SetActive(on);
                hoards[i].rectTransform.anchoredPosition = Place(at, c);
            }

            for (int i = 0; i < dens.Length; i++)
            {
                V2 at = world.Map.Dens[i].Banner;
                bool on = Mathf.Abs(at.x - c.x) < View / 2 - 2 && Mathf.Abs(at.y - c.y) < View / 2 - 2 && Atlas.Seen(at);
                dens[i].gameObject.SetActive(on);
                dens[i].color = world.DenBroken(i) ? new Color(0.5f, 0.54f, 0.62f, 0.9f) : Color.white;
                dens[i].rectTransform.anchoredPosition = Place(at, c);
            }

            for (int i = 0; i < shrines.Length; i++)
            {
                V2 at = Content.Shrines[i].At;
                shrines[i].gameObject.SetActive(Mathf.Abs(at.x - c.x) < View / 2 - 2 && Mathf.Abs(at.y - c.y) < View / 2 - 2 && Atlas.Seen(at));
                shrines[i].color = world.ShrineReady(i) ? Color.white : new Color(0.5f, 0.54f, 0.62f, 0.9f);
                shrines[i].rectTransform.anchoredPosition = Place(at, c);
            }

            for (int i = 0; i < boards.Length; i++)
            {
                V2 at = world.Map.Boards[i].At;
                // Набег: метка бьётся, а издалека прижимается к краю карты
                bool raid = world.RaidLand == world.Map.Boards[i].Land;
                boards[i].sprite = Ui.Icon(raid ? "raid" : "board");
                boards[i].rectTransform.sizeDelta = Vector2.one * (raid ? 36 + 5 * Mathf.Sin(time * 6) : 26);
                if (raid) { float rim = View / 2 - 2.6f; at = new V2(Mathf.Clamp(at.x, c.x - rim, c.x + rim), Mathf.Clamp(at.y, c.y - rim, c.y + rim)); }
                boards[i].gameObject.SetActive(raid || Mathf.Abs(at.x - c.x) < View / 2 - 2 && Mathf.Abs(at.y - c.y) < View / 2 - 2 && Atlas.Seen(at));
                boards[i].color = raid || world.OrdersLeft(world.Map.Boards[i].Land) > 0 ? Color.white : new Color(0.5f, 0.54f, 0.62f, 0.9f);
                boards[i].rectTransform.anchoredPosition = Place(at, c);
            }

            V2 root = world.Map.SoulTree;
            tree.gameObject.SetActive(Mathf.Abs(root.x - c.x) < View / 2 - 1 && Mathf.Abs(root.y - c.y) < View / 2 - 1);
            tree.color = world.TreeAwake ? Color.white : new Color(0.5f, 0.54f, 0.62f, 0.9f);
            tree.rectTransform.anchoredPosition = Place(root, c);

            V2 spire = Core.Map.Tower;
            tower.gameObject.SetActive(Mathf.Abs(spire.x - c.x) < View / 2 - 1 && Mathf.Abs(spire.y - c.y) < View / 2 - 1);
            tower.color = world.TowerOpen ? Color.white : new Color(0.5f, 0.54f, 0.62f, 0.9f);
            tower.rectTransform.anchoredPosition = Place(spire, c);

            V2 stone = world.Map.Altar;
            altar.gameObject.SetActive(Mathf.Abs(stone.x - c.x) < View / 2 - 1 && Mathf.Abs(stone.y - c.y) < View / 2 - 1 && Atlas.Seen(stone));
            altar.color = world.AltarLit ? Color.white : new Color(0.6f, 0.64f, 0.74f, 1);
            altar.rectTransform.anchoredPosition = Place(stone, c);

            V2 gate = world.Map.Portal;
            portal.gameObject.SetActive(Mathf.Abs(gate.x - c.x) < View / 2 - 1 && Mathf.Abs(gate.y - c.y) < View / 2 - 1 && Atlas.Seen(gate));
            portal.color = world.Won ? Color.white : new Color(0.45f, 0.5f, 0.6f, 1);
            portal.rectTransform.anchoredPosition = Place(gate, c);

            quest.gameObject.SetActive(hasQuest);
            quest.rectTransform.anchoredPosition = Rim(questAt, c);
            quest.rectTransform.localScale = Vector3.one * (1 + Mathf.Sin(time * 5) * 0.12f);
            flag.gameObject.SetActive(flagAt.HasValue);
            if (flagAt.HasValue) flag.rectTransform.anchoredPosition = Rim(flagAt.Value, c);
        }

        /// <summary>Далёкая цель держится у края карты.</summary>
        Vector2 Rim(V2 p, V2 c)
        {
            const float edge = View / 2 - 2f;
            return Place(new V2(Mathf.Clamp(p.x, c.x - edge, c.x + edge), Mathf.Clamp(p.y, c.y - edge, c.y + edge)), c);
        }
    }
}
