using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Окно отряда: сам отряд стоит на поляне, ниже все герои и карточка выбранного. Герой из запаса встаёт на свободную тумбу
    /// или на место того, кого выберут на поляне. «Лучший отряд» собирает сильнейший состав против врагов этой земли.
    /// </summary>
    public partial class Hud
    {
        const float SquadHeight = 628;

        /// <summary>Место на поляне: область для пальца, подпись под тумбой и то, что висит над пустой.</summary>
        class Seat { public RectTransform Rect, Sign, Mark; public Image Plate, Rim, Icon, Hang; public Text Note, Plus; }

        class Tile { public HeroDef Hero; public Image Rim, Face, Crown, Tick, Lock, Boss; public Text Copies; public Image[] Stars; public Button Cell; public GameObject Tag; public Glint Shine; }

        bool squadOpen;
        /// <summary>Чья карточка открыта.</summary>
        string squadPick;
        /// <summary>Кто из запаса ждёт, чьё место занять.</summary>
        string squadNew;
        GameObject squadBetter;
        string squadSeen;
        float squadCheck = 2;
        Seat[] seats;

        void OpenSquad()
        {
            squadNew = null;
            squadPick = world.Team[0];
            // Сразу показываем того, кому есть место, а он ещё в запасе
            if (world.Team.Count < world.TeamSize)
                foreach (var h in Content.Heroes) if (world.CopiesOf(h.Id) > 0 && !world.Team.Contains(h.Id)) { squadPick = h.Id; break; }
            ShowSquad();
        }

        void ShowSquad()
        {
            Close();
            if (OnSound != null) OnSound("open");
            Stick.Release();
            HideToast();
            squadOpen = true;
            RectTransform area = Sheet("squad window", out window);
            Opened = "squad";
            PetDef pet = world.Buddy == null ? null : world.Buddy.Def;
            string[] who; bool[] open;
            Seated(out who, out open);
            Podium.ShowSquad(who, open, pet == null ? -1 : System.Array.IndexOf(Content.Pets, pet), pet == null ? 1 : Podium.Growth(world.PetLevel(pet.Id)));
            Stage(true, SquadHeight + 8, 168);

            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0);
            Ui.Label(Lang.T("Отряд"), area, top, new Vector2(0, -58), new Vector2(400, 70), 48, Color.white);
            var x = Ui.Btn("close", area, new Vector2(1, 1), new Vector2(-54, -56), new Vector2(68, 68), Ui.Red, () => { Click(); Close(); });
            Ui.Icn("close", x.targetGraphic.transform, C, Vector2.zero, 44);
            // Сундуки с героями: копии нужны для звёзд
            Transform chest = Ui.Btn("recruit", area, new Vector2(0, 1), new Vector2(76, -228), new Vector2(116, 116), Ui.Blue, () => { Click(); OpenShop(ShopHeroes); }).targetGraphic.transform;
            Ui.Icn("chest", chest, C, new Vector2(0, 14), 76);
            Ui.Label(Lang.T("Копии"), chest, C, new Vector2(0, -38), new Vector2(110, 30), 21, Color.white);
            System.Action force = SquadForce(area, top);
            System.Action places = SquadPlaces(area);

            Image rim;
            Transform box = Ui.Window(area, low, new Vector2(0, SquadHeight * 0.5f - 4), new Vector2(700, SquadHeight), out rim, false);
            rim.raycastTarget = true;
            System.Action heroes = SquadRoster(box, top), card = SquadCard(box, top), best = SquadBest(box, low);
            refreshWindow = () =>
            {
                Seated(out who, out open);
                Podium.Muster(who, open);
                Podium.Point(squadPick, false);
                force(); places(); heroes(); card(); best();
            };
            refreshWindow();
        }

        void CloseSquad()
        {
            squadOpen = false;
            seats = null;
            Stage(false, 0, 0);
        }

        /// <summary>Кто стоит на каждой тумбе и какие из них открыты.</summary>
        void Seated(out string[] who, out bool[] open)
        {
            who = new string[Content.MaxSlots];
            open = new bool[Content.MaxSlots];
            for (int i = 0; i < who.Length; i++)
            {
                int at = SeatOf(i);
                open[i] = at >= 0;
                who[i] = at >= 0 && at < world.Team.Count ? world.Team[at] : null;
            }
        }

        // ---------- Сила отряда ----------
        /// <summary>Здоровье, заживление и урон врагам этой земли, рядом кнопка со всеми характеристиками.</summary>
        System.Action SquadForce(Transform area, Vector2 top)
        {
            Vector2 side = new Vector2(0, 0.5f);
            float[] at = { -270, -122, 71 }, wide = { 144, 140, 234 };
            string[] icons = { "heart", "regen", "crit" };
            var values = new Text[3];
            for (int i = 0; i < 3; i++)
            {
                Transform chip = Ui.Pic("hud_plate", area, top, new Vector2(at[i], -126), new Vector2(wide[i], 54), Color.white, 2.4f).transform;
                Ui.Icn(icons[i], chip, side, new Vector2(28, 0), 40);
                values[i] = Ui.Label("", chip, side, new Vector2(52 + (wide[i] - 60) * 0.5f, i < 2 ? 0 : 11), new Vector2(wide[i] - 60, i < 2 ? 44 : 32), i < 2 ? 25 : 26, i < 2 ? Color.white : Ui.Gold, TextAnchor.MiddleLeft);
                if (i == 2) Ui.Label(Lang.T("урон/с здесь"), chip, side, new Vector2(52 + (wide[i] - 60) * 0.5f, -13), new Vector2(wide[i] - 58, 26), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            }
            Button more = Ui.Btn("stats", area, top, new Vector2(270, -121), new Vector2(148, 52), Ui.Blue, () => { Click(); OpenStats(ShowSquad); });
            Ui.Label(Lang.T("Подробно"), more.targetGraphic.transform, C, Vector2.zero, new Vector2(140, 44), 22, Color.white);
            return () =>
            {
                values[0].text = Ui.Value(Stat.Hp, world.Total(Stat.Hp));
                values[1].text = Ui.Value(Stat.Regen, world.Total(Stat.Regen));
                values[2].text = Ui.Num(world.TeamDamage(world.LandNow));
            };
        }

        // ---------- Места на поляне ----------
        System.Action SquadPlaces(Transform area)
        {
            seats = new Seat[Content.MaxSlots];
            for (int i = 0; i < seats.Length; i++)
            {
                int k = i;
                var s = seats[i] = new Seat();
                var b = Ui.Btn("seat " + i, area, Vector2.zero, new Vector2(-500, 0), new Vector2(136, 300), Color.clear, () => PressSeat(k));
                b.GetComponent<Image>().color = Color.clear;
                b.targetGraphic.color = Color.clear;
                s.Rect = (RectTransform)b.transform;
                s.Mark = Ui.Node("mark", area, Vector2.zero, new Vector2(-500, 0), new Vector2(90, 90));
                s.Hang = Ui.Icn("lock", s.Mark, C, Vector2.zero, 60);
                s.Plus = Ui.Label("+", s.Mark, C, new Vector2(0, 2), new Vector2(90, 90), 84, MeshKit.Hex(0x7BF08E));
                s.Sign = Ui.Node("sign", area, Vector2.zero, new Vector2(-500, 0), new Vector2(136, 38));
                s.Rim = Ui.Pic("panel", s.Sign, C, Vector2.zero, new Vector2(138, 42), Ui.Gold, 2.8f);
                s.Plate = Ui.Pic("cell_off", s.Sign, C, Vector2.zero, new Vector2(134, 38), Color.white, 2.4f);
                s.Icon = Ui.Icn("melee", s.Sign, new Vector2(0, 0.5f), new Vector2(20, 0), 34);
                s.Note = Ui.Label("", s.Sign, C, new Vector2(14, 0), new Vector2(100, 34), 20, Color.white);
            }
            return () =>
            {
                bool swap = squadNew != null;
                float now = world.TeamDamage(world.LandNow);
                for (int i = 0; i < seats.Length; i++)
                {
                    Seat s = seats[i];
                    int at = SeatOf(i);
                    bool vip = i == seats.Length - 1, open = at >= 0, used = open && at < world.Team.Count;
                    HeroDef h = used ? Content.Hero(world.Team[at]) : null;
                    // Задние места закрыты спинами товарищей: их замок стоит на самой табличке
                    bool behind = i > 2 && !Podium.Tight && !open;
                    s.Hang.gameObject.SetActive(!open && !behind);
                    s.Hang.sprite = Ui.Icon(vip ? "vip" : "lock");
                    s.Plus.gameObject.SetActive(open && !used);
                    s.Rim.gameObject.SetActive(used && (swap || h.Id == squadPick));
                    s.Icon.gameObject.SetActive(used || behind);
                    if (behind) s.Icon.sprite = s.Hang.sprite;
                    s.Plate.sprite = Ui.Icon(Ui.Cell(used ? (int)h.Rarity : -1));
                    s.Plate.color = new Color(1, 1, 1, used ? 1 : 0.85f);
                    s.Note.rectTransform.anchoredPosition = new Vector2(used || behind ? 14 : 0, 0);
                    s.Note.rectTransform.sizeDelta = new Vector2(used || behind ? 96 : 130, 34);
                    s.Note.color = Color.white;
                    Ui.Size(s.Note, Ui.Least);
                    if (!used) { s.Note.text = open ? Lang.T("свободно") : vip ? "VIP " + SlotVip : Lang.T("за задания"); continue; }
                    s.Icon.sprite = Ui.Icon(at == 0 ? "lead" : Ui.TypeIcon(h.Type));
                    if (!swap) { s.Note.text = h.Name; continue; }
                    // Что даст эта замена врагам этой земли
                    var team = new List<string>(world.Team);
                    team[at] = squadNew;
                    float k = world.LineupDamage(team, world.LandNow) / Mathf.Max(0.001f, now);
                    s.Note.text = Growth(k);
                    s.Note.color = k >= 1 ? MeshKit.Hex(0x8CF29A) : MeshKit.Hex(0xFF9C8C);
                }
            };
        }

        /// <summary>Стрелка на знаке оружия, как у врагов: на этой земле оно сильнее или слабее обычного.</summary>
        void Suited(Image icon, DamageType type)
        {
            float k = world.LandVersus(world.LandNow, type);
            if (Mathf.Abs(k - 1) < Content.SuitsBy) return;
            float size = icon.rectTransform.sizeDelta.x;
            Ui.Icn(k > 1 ? "strong" : "feeble", icon.transform, new Vector2(1, 0), new Vector2(-1, 5), size * 0.56f);
        }

        // ---------- Все герои ----------
        System.Action SquadRoster(Transform box, Vector2 top)
        {
            const int row = 6;
            Vector2 left = new Vector2(0, 1), right = new Vector2(1, 1);
            var tiles = new Tile[Content.Heroes.Length];
            for (int i = 0; i < tiles.Length; i++)
            {
                var at = new Vector2((i % row - (row - 1) * 0.5f) * 113, -68 - i / row * 121);
                HeroDef h = Content.Heroes[i];
                var t = tiles[i] = new Tile { Hero = h };
                t.Rim = Ui.Pic("panel", box, top, at + new Vector2(0, 1), new Vector2(118, 124), Color.clear, 1.7f);
                t.Cell = Ui.Btn("unit " + h.Id, box, top, at + new Vector2(0, 3), new Vector2(108, 109), Ui.Ink, () => PickHero(h.Id));
                Transform face = t.Cell.targetGraphic.transform;
                t.Face = Ui.Icn("hero_" + h.Id, face, C, Vector2.zero, 111);
                t.Stars = StarRow(face, new Vector2(0.5f, 0), new Vector2(0, 17), 17, 0);
                if ((int)h.Rarity >= Ui.Dear) t.Shine = Glint.On(t.Face, 9, 4, 0.72f);
                Suited(Ui.Badge(Ui.TypeIcon(h.Type), face, left, new Vector2(14, -14), 38), h.Type);
                t.Tag = Ui.Pic("panel", face, right, new Vector2(-27, -20), new Vector2(46, 26), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.78f), 3.6f).gameObject;
                t.Copies = Ui.Label("", t.Tag.transform, C, new Vector2(0, 0), new Vector2(80, 26), 21, Color.white);
                t.Crown = Ui.Icn("evolve", face, new Vector2(0.5f, 1), new Vector2(-2, -4), 32);
                t.Tick = Ui.Icn("seal", face, new Vector2(1, 0), new Vector2(-6, 42), 34);
                t.Lock = Ui.Icn("lock", face, new Vector2(0.5f, 0), new Vector2(h.Boss == null ? 0 : -16, 15), 26);
                t.Boss = h.Boss == null ? null : Ui.Icn("boss_" + h.Boss, face, new Vector2(0.5f, 0), new Vector2(16, 17), 34);
            }
            return () =>
            {
                foreach (var t in tiles)
                {
                    int have = world.CopiesOf(t.Hero.Id), lit = world.StarsOf(t.Hero);
                    bool shut = have == 0 && !world.HeroOpen(t.Hero);
                    t.Rim.color = t.Hero.Id == squadPick ? Ui.Cream : Color.clear;
                    t.Face.color = have > 0 ? Color.white : Ui.Absent;
                    t.Tick.gameObject.SetActive(world.Team.Contains(t.Hero.Id));
                    t.Crown.gameObject.SetActive(world.Ascended(t.Hero));
                    t.Tag.SetActive(have > 0);
                    t.Copies.text = "×" + have;
                    var tag = (RectTransform)t.Tag.transform;
                    tag.sizeDelta = new Vector2(Ui.Wide(t.Copies.text, 21) + 12, 26);
                    tag.anchoredPosition = new Vector2(-5 - tag.sizeDelta.x * 0.5f, -20); // правый край таблички стоит на месте
                    if (t.Shine != null) t.Shine.gameObject.SetActive(have > 0);
                    t.Lock.gameObject.SetActive(shut);
                    if (t.Boss != null) t.Boss.gameObject.SetActive(shut);
                    for (int s = 0; s < t.Stars.Length; s++) { t.Stars[s].gameObject.SetActive(!shut); Light(t.Stars[s], s < lit); }
                }
            };
        }

        void PickHero(string id)
        {
            if (squadNew != null && squadNew != id) squadNew = null;
            squadPick = id;
            Click();
            Podium.Point(id, true);
            Refresh();
        }

        // ---------- Выбранный герой ----------
        System.Action SquadCard(Transform box, Vector2 top)
        {
            Vector2 corner = new Vector2(0, 1), side = new Vector2(0, 0.5f), right = new Vector2(1, 1);
            Image cardTone = Ui.Lux(box, top, new Vector2(0, -347), new Vector2(664, 182), 1.7f);
            Transform card = cardTone.transform;
            // Слева большой портрет, справа всё о герое
            const float left = 188, span = 464, mid = left + span * 0.5f;
            var halo = Ui.Pic("glow", card, corner, new Vector2(96, -91), new Vector2(238, 226), Color.white);
            var big = Ui.Icn("hero_iskra", card, corner, new Vector2(96, -91), 162);
            var name = Ui.Label("", card, corner, new Vector2(left + 82, -33), new Vector2(164, 46), 34, Color.white, TextAnchor.MiddleLeft);
            var kind = Ui.Label("", card, corner, new Vector2(mid, -69), new Vector2(span, 28), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            Transform blow = Ui.Pic("kit_well", card, right, new Vector2(-210, -33), new Vector2(172, 46), Color.white, 2.5f).transform;
            var blowIcon = Ui.Icn("melee", blow, side, new Vector2(26, 0), 40);
            var damage = Ui.Label("", blow, side, new Vector2(48 + 60, 0), new Vector2(120, 44), 22, Ui.Gold, TextAnchor.MiddleLeft);
            Transform pace = Ui.Pic("kit_well", card, right, new Vector2(-68, -33), new Vector2(106, 46), Color.white, 2.5f).transform;
            Ui.Icn("clock", pace, side, new Vector2(23, 0), 32);
            var speed = Ui.Label("", pace, side, new Vector2(41 + 32, 0), new Vector2(64, 44), 21, Color.white, TextAnchor.MiddleLeft);

            // Копии до следующей звезды, а у закрытого здесь босс, который его откроет
            const float road = span - 8;
            Transform bar = Ui.Pic("kit_well", card, corner, new Vector2(mid, -102), new Vector2(span, 34), Color.white, 3f).transform;
            var fill = Ui.Pic("panel", bar, side, new Vector2(4, 0), new Vector2(0, 26), Ui.Ember, 3.8f).rectTransform;
            fill.pivot = new Vector2(0, 0.5f);
            var copies = Ui.Label("", bar, C, Vector2.zero, new Vector2(span - 16, 32), 21, Color.white);
            Image gift = Ui.Icn("star", card, corner, new Vector2(left + 22, -148), 44);
            var talent = Ui.Label("", card, corner, new Vector2(left + 52 + 206, -148), new Vector2(412, 54), 21, Color.white, TextAnchor.MiddleLeft, false);

            // Кнопки: место в отряде, кто ведёт и окно героя
            var wide = Ui.Btn("join", box, top, new Vector2(-89, -484), new Vector2(490, 74), Ui.Green, Enlist);
            var wideText = Ui.Label("", wide.targetGraphic.transform, C, Vector2.zero, new Vector2(470, 60), 30, Color.white);
            var slim = Ui.Btn("join", box, top, new Vector2(-190, -484), new Vector2(288, 74), Ui.Green, Enlist);
            var slimText = Ui.Label("", slim.targetGraphic.transform, C, Vector2.zero, new Vector2(270, 60), 28, Color.white);
            var lead = Ui.Btn("lead", box, top, new Vector2(60, -484), new Vector2(192, 74), Ui.Ember, () => MakeLeader(squadPick));
            Ui.Icn("lead", lead.targetGraphic.transform, side, new Vector2(34, 1), 50);
            Ui.Label(Lang.T("Пусть ведёт"), lead.targetGraphic.transform, C, new Vector2(24, 0), new Vector2(128, 60), 20, Color.white);
            var about = Ui.Btn("about", box, top, new Vector2(250, -484), new Vector2(168, 74), Ui.Blue, () => OpenHero(squadPick, ShowSquad));
            Ui.Label(Lang.T("Подробнее"), about.targetGraphic.transform, C, Vector2.zero, new Vector2(160, 60), 23, Color.white);

            return () =>
            {
                HeroDef h = Content.Hero(squadPick);
                int have = world.CopiesOf(h.Id), lit = world.StarsOf(h);
                bool open = world.HeroOpen(h), used = world.Team.Contains(h.Id), full = world.Team.Count >= world.TeamSize;
                Ui.Tone(cardTone, Ui.RarityColor(h.Rarity), have > 0);
                Color light = Ui.RarityColor(h.Rarity);
                halo.color = new Color(light.r, light.g, light.b, have > 0 ? 0.75f : 0.3f);
                big.sprite = Ui.Icon("hero_" + h.Id);
                big.color = have > 0 ? Color.white : Ui.Absent;
                name.text = h.Name;
                Ui.Size(name, Ui.Wide(h.Name, 34) > 160 ? 27 : 34);
                kind.text = RarityName(h.Rarity) + ", " + KindName(h.Type);
                kind.color = Color.Lerp(GlowOf(h), Color.white, 0.6f);
                blowIcon.sprite = Ui.Icon(Ui.TypeIcon(h.Type));
                damage.text = Ui.Num(world.HeroDamage(h, Mathf.Max(1, have)));
                speed.text = Ui.Num(Mathf.Round(world.Reload(h) * 100) / 100) + Lang.T(" с");
                int next = Content.NextStar(have), from = lit > 0 ? Content.StarCopies[lit - 1] : 0;
                float part = have == 0 ? 0 : next == 0 ? 1 : Mathf.Clamp01((have - from) / (float)(next - from));
                fill.gameObject.SetActive(part > 0.03f);
                fill.sizeDelta = new Vector2(road * part, 26);
                copies.text = have == 0 ? (open ? Lang.T("Героя пока нет") : Lang.T("Откроется после ") + Content.Enemy(h.Boss).Of) : next == 0 ? Lang.T("Копий: ") + have + Lang.T(", все звёзды горят") : Lang.T("Копий: ") + have + Lang.T(", до звезды ещё ") + (next - have);
                copies.color = have == 0 ? Ui.Gold : Color.white;
                bool gifted = lit >= Content.StarTalent;
                gift.sprite = Ui.Icon(StarIcon(h, Content.StarTalent));
                gift.color = gifted ? Color.white : new Color(0.5f, 0.55f, 0.64f, 1);
                talent.text = h.TalentName + ". " + TalentText(h);
                talent.color = gifted ? Color.white : new Color(0.72f, 0.77f, 0.84f, 1);

                bool ahead = world.CanLead(h.Id) && squadNew == null;
                lead.gameObject.SetActive(ahead);
                wide.gameObject.SetActive(!ahead);
                slim.gameObject.SetActive(ahead);
                bool can = have == 0 ? open || BossAhead(h) != null : !used || world.Team.Count > 1;
                string word = have == 0 ? (open ? Lang.T("Где искать") : can ? Lang.T("Найти босса") : Lang.T("Дорога к этому боссу ещё закрыта"))
                    : used ? (can ? Lang.T("Убрать из отряда") : Lang.T("Ведёт отряд")) : squadNew == h.Id ? Lang.T("Отмена") : full ? Lang.T("Заменить") : Lang.T("В отряд");
                Button b = ahead ? slim : wide;
                (ahead ? slimText : wideText).text = word;
                Ui.Size(ahead ? slimText : wideText, ahead ? 24 : word.Length > 20 ? 23 : 30);
                b.interactable = can;
                Ui.SetFace(b, !can ? Ui.Grey : have == 0 || used ? Ui.Blue : squadNew == h.Id ? Ui.Red : MeshKit.Hex(0x45B04F));
            };
        }

        /// <summary>Босс, который откроет героя, если до него уже можно дойти.</summary>
        Enemy BossAhead(HeroDef h)
        {
            foreach (var e in world.Enemies) if (e.Def.Id == h.Boss && !e.Tower && Core.Map.ZoneOf(e.Home) <= world.OpenGates) return e;
            return null;
        }

        /// <summary>Главная кнопка карточки: в отряд, из отряда, на чужое место, а того, кого ещё нет, — искать.</summary>
        void Enlist()
        {
            string id = squadPick;
            HeroDef h = Content.Hero(id);
            if (world.CopiesOf(id) == 0)
            {
                Click();
                if (world.HeroOpen(h)) { OpenSources(id, ShowSquad); return; }
                Seek = BossAhead(h);
                Flag = null;
                Close();
                return;
            }
            if (!world.Team.Contains(id) && world.Team.Count >= world.TeamSize) squadNew = squadNew == id ? null : id;
            else
            {
                squadNew = null;
                if (!world.ToggleHero(id)) { if (OnSound != null) OnSound("no"); return; }
            }
            Click();
            Refresh();
        }

        // ---------- Лучший отряд ----------
        /// <summary>С какой прибавки окно предлагает собрать другой отряд: ради одного процента героев не меняют.</summary>
        const float SwapBy = 1.03f;

        System.Action SquadBest(Transform box, Vector2 low)
        {
            Button best = Ui.Btn("best", box, low, new Vector2(0, 47), new Vector2(664, 66), Ui.Ember, () =>
            {
                List<string> next;
                if (world.BetterTeam(world.LandNow, out next) < SwapBy || !world.SetTeam(next)) { if (OnSound != null) OnSound("no"); return; }
                squadNew = null;
                if (!world.Team.Contains(squadPick)) squadPick = world.Team[0];
                if (OnSound != null) OnSound("buy");
                Refresh();
            });
            Ui.Icn("evolve", best.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(46, 0), 50);
            Text call = Ui.Label("", best.targetGraphic.transform, C, new Vector2(24, 0), new Vector2(560, 56), 28, Color.white);
            // Подсказка вместо кнопки: выбирают замену или состав уже лучший
            Transform hint = Ui.Node("hint", box, low, new Vector2(0, 45), new Vector2(664, 60));
            Text said = Ui.Label("", hint, C, Vector2.zero, new Vector2(650, 50), 22, Ui.Cream);
            return () =>
            {
                List<string> next;
                int land = world.LandNow;
                float better = world.BetterTeam(land, out next);
                squadSeen = land + string.Join(",", next.ToArray());
                squadBetter.SetActive(false);
                bool swap = squadNew != null, show = better >= SwapBy && !swap;
                best.gameObject.SetActive(show);
                hint.gameObject.SetActive(!show);
                call.text = Lang.T("Лучший отряд") + "  " + Growth(better);
                said.text = swap ? Lang.T("Нажми на героя, чьё место он займёт") : Lang.T("Это лучший отряд для этой земли");
                said.color = swap ? Ui.Gold : Ui.Cream;
            };
        }

        /// <summary>Рост долей или, если он большой, во сколько раз.</summary>
        static string Growth(float k)
        {
            return k >= 3 ? "×" + Ui.Num(Mathf.Floor(k * 10) / 10) : k >= 1 ? "+" + Mathf.RoundToInt((k - 1) * 100) + "%" : "-" + Mathf.RoundToInt((1 - k) * 100) + "%";
        }

        /// <summary>Какое место отряда показывает клетка: последнюю открывает VIP. -1 — место ещё закрыто.</summary>
        /// <summary>Каким по счёту от середины стоит место на экране.</summary>
        static readonly int[] Order = { 0, -2, 2, -1, 1 };

        int SeatOf(int cell)
        {
            if (cell == Content.MaxSlots - 1) return world.Perks.Slots > 0 ? world.Slots : -1;
            return cell < world.Slots ? cell : -1;
        }

        void PressSeat(int cell)
        {
            int at = SeatOf(cell);
            if (at < 0)
            {
                if (cell == Content.MaxSlots - 1) { Click(); OpenVip(SlotVip); }
                else if (OnSound != null) OnSound("no");
                return;
            }
            if (at >= world.Team.Count)
            {
                // Пустое место: туда встаёт выбранный, а если он уже в строю, то тот, кто добавит больше всего
                string pick = world.CopiesOf(squadPick) > 0 && !world.Team.Contains(squadPick) ? squadPick : null;
                float top = 0;
                if (pick == null)
                    foreach (var h in Content.Heroes)
                    {
                        if (world.CopiesOf(h.Id) == 0 || world.Team.Contains(h.Id)) continue;
                        var team = new List<string>(world.Team);
                        team.Add(h.Id);
                        float k = world.LineupScore(team, world.LandNow);
                        if (k > top) { top = k; pick = h.Id; }
                    }
                if (pick == null || !world.ToggleHero(pick)) { if (OnSound != null) OnSound("no"); return; }
                squadPick = pick;
                Click();
                Refresh();
                return;
            }
            string id = world.Team[at];
            if (squadNew == null) { PickHero(id); return; }
            world.SwapHero(id, squadNew);
            squadNew = null;
            Click();
            Refresh();
        }

        void TickSquad(float dt, float time, Camera cam)
        {
            if (squadOpen && seats != null && Podium.SquadShown)
            {
                Vector2 zero = Corner();
                float scale = canvas.scaleFactor, under = cam.WorldToScreenPoint(Podium.SquadFoot).y / scale - zero.y - 24;
                float mid = cam.WorldToScreenPoint(Podium.SpotAt(0)).x / scale - zero.x, wide = (cam.WorldToScreenPoint(Podium.SpotAt(2)).x / scale - zero.x - mid) * (Podium.Tight ? 1 : 0.5f);
                for (int i = 0; i < seats.Length; i++)
                {
                    Seat s = seats[i];
                    int at = SeatOf(i);
                    bool used = at >= 0 && at < world.Team.Count, swap = squadNew != null && used;
                    Vector3 floor = cam.WorldToScreenPoint(Podium.SpotAt(i)), foot = cam.WorldToScreenPoint(Podium.SpotFoot(i)), head = cam.WorldToScreenPoint(Podium.SpotAt(i) + new Vector3(0, 2, 0));
                    float x = floor.x / scale - zero.x, low = foot.y / scale - zero.y, high = head.y / scale - zero.y;
                    if (Podium.Tight && i > 2) x = -500; // крайние тумбы сейчас за кадром
                    s.Rect.anchoredPosition = new Vector2(x, (low + high) * 0.5f);
                    s.Rect.sizeDelta = new Vector2(136, high - low + 30);
                    // Таблички стоят в один ряд под строем, в том же порядке, что и герои
                    s.Sign.anchoredPosition = new Vector2(x < -400 ? x : mid + (Podium.Tight ? Mathf.Clamp(Order[i], -1, 1) * wide : Order[i] * Mathf.Max(wide, 132)), under);
                    s.Sign.localScale = Vector3.one * (swap ? 1.06f + Mathf.Sin(time * 7 + i * 0.7f) * 0.06f : 1);
                    s.Mark.anchoredPosition = new Vector2(x, floor.y / scale - zero.y + (i > 2 ? 150 : 52) + Mathf.Sin(time * 2.4f + i) * 4);
                }
            }

            // Точка на кнопке: есть состав заметно сильнее. Кто открыл окно и оставил своих, второй раз о нём не услышит
            squadCheck -= dt;
            if (squadCheck > 0 || WindowOpen || world.Dead || world.InTower) return;
            squadCheck = 3;
            List<string> next;
            bool better = world.BetterTeam(world.LandNow, out next) >= Content.BetterBy;
            squadBetter.SetActive(better && squadSeen != world.LandNow + string.Join(",", next.ToArray()));
        }
    }
}
