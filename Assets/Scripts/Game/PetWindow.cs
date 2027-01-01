using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Окно питомцев: выбранный стоит на помосте, свои живут вокруг. Внизу ряд всех питомцев и карточка выбранного:
    /// чем помогает сейчас и что даст рост, угощение, а у чужого — откуда он придёт.
    /// </summary>
    public partial class Hud
    {
        const float PetCard = 500, TreatFlight = 0.55f;

        bool petsOpen;
        int petShown;
        RectTransform petArea;
        Transform petBar;
        float petPop;

        /// <summary>Открыто окно питомцев: рост показывают в нём.</summary>
        public bool PetsOpen { get { return petsOpen; } }

        static int PetRank(PetDef p) { return p.Vip > 0 ? 3 : p.Circle > 0 ? 2 : 1; }
        static Color PetColor(PetDef p) { return p.Vip > 0 ? MeshKit.Hex(0x8F5BD0) : p.Circle > 0 ? MeshKit.Hex(0xE08A2E) : MeshKit.Hex(0x4FA35A); }

        /// <summary>Чем питомец помогает на этом уровне.</summary>
        public static string PetHelp(PetDef p, int level)
        {
            float v = p.Power(level);
            switch (p.Skill)
            {
                case PetSkill.Health: return Lang.T("Здоровье отряда +") + Percent(v);
                case PetSkill.Shield: return Lang.T("Заслоняет отряд от каждого ") + Lang.Nth(Mathf.RoundToInt(v), "-го") + Lang.T(" удара");
                case PetSkill.Finder: int n = (int)v; return Lang.T("Каждые ") + p.Every + Lang.T(" побед находит ") + n + " " + Lang.Many(n, "кристалл", "кристалла", "кристаллов");
                case PetSkill.Digger: return Lang.T("Каждые ") + p.Every + Lang.T(" побед откапывает души: ") + (int)v;
                case PetSkill.Healer: return Lang.T("Раз в ") + p.Every + Lang.T(" секунд лечит отряд на ") + Percent(v);
                case PetSkill.Power: return Lang.T("Урон всех героев +") + Percent(v);
                default: return Lang.T("Урон героев +") + Percent(v) + Lang.T(", раз в 3 минуты спасает от гибели");
            }
        }

        /// <summary>Умение питомца в двух словах и его сила на этом уровне: для карточки «было и стало».</summary>
        public static string PetWord(PetDef p) { return p.Skill == PetSkill.Health ? Lang.T("Здоровье отряда") : p.Skill == PetSkill.Shield ? Lang.T("Заслон: удар из") : p.Skill == PetSkill.Finder ? Lang.T("Находит кристаллов") : p.Skill == PetSkill.Digger ? Lang.T("Откапывает душ") : p.Skill == PetSkill.Healer ? Lang.T("Лечит отряд") : Lang.T("Урон героев"); }
        public static string PetValue(PetDef p, int level) { float v = p.Power(level); return p.Skill == PetSkill.Shield ? "" + Mathf.RoundToInt(v) : p.Skill == PetSkill.Finder || p.Skill == PetSkill.Digger ? "" + (int)v : Percent(v); }

        /// <summary>Рисунок умения.</summary>
        static string PetIcon(PetDef p)
        {
            switch (p.Skill)
            {
                case PetSkill.Health: return "heart";
                case PetSkill.Shield: return "armor";
                case PetSkill.Finder: return "crystal";
                case PetSkill.Digger: return "soul";
                case PetSkill.Healer: return "regen";
                case PetSkill.Phoenix: return "fire";
                default: return "crit";
            }
        }

        /// <summary>Как умение выглядит в бою. Число уже стоит строкой выше, поэтому здесь только то, чего там не видно.</summary>
        static string PetAbout(PetDef p, int level)
        {
            switch (p.Skill)
            {
                case PetSkill.Health: return Lang.T("Пока он рядом, отряд дольше держится в бою");
                case PetSkill.Power: return Lang.T("Пока он рядом, все герои бьют сильнее");
                case PetSkill.Phoenix: return Lang.T("А ещё раз в 3 минуты спасает отряд от гибели");
                default: return PetHelp(p, level);
            }
        }

        /// <summary>Босс питомца, если до него уже можно дойти. Иначе null.</summary>
        Enemy PetBoss(PetDef p)
        {
            if (p.Vip > 0 || p.Circle != world.Circle) return null;
            foreach (var e in world.Enemies) if (e.Def.Id == p.Boss && !e.Tower && Core.Map.ZoneOf(e.Home) <= world.OpenGates) return e;
            return null;
        }

        void OpenPets()
        {
            int with = 0;
            for (int i = 0; i < Content.Pets.Length; i++) if (world.Buddy != null && world.Buddy.Def == Content.Pets[i]) with = i;
            OpenPets(with);
        }

        /// <summary>chosen — кто стоит на помосте сначала.</summary>
        void OpenPets(int chosen)
        {
            Close();
            if (OnSound != null) OnSound("open");
            Stick.Release();
            HideToast();
            petsOpen = true;
            int n = Content.Pets.Length;
            petShown = chosen;

            RectTransform area = petArea = Sheet("pet window", out window);
            Opened = "pets";
            Stage(true, PetCard + 26, 140);
            Yard(chosen);

            var turn = Ui.Fill("turntable", area);
            turn.offsetMin = new Vector2(0, PetCard);
            turn.gameObject.AddComponent<Image>().color = Color.clear;
            var table = turn.gameObject.AddComponent<Turntable>();
            table.Podium = Podium;
            table.Canvas = canvas;

            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0), corner = new Vector2(0, 1), side = new Vector2(0, 0.5f), right = new Vector2(1, 0.5f);
            Ui.Label(Lang.T("Питомцы"), area, top, new Vector2(0, -58), new Vector2(400, 70), 48, Color.white);
            Ui.Label(Lang.T("С отрядом ходит один, от побед он растёт"), area, top, new Vector2(0, -108), new Vector2(640, 32), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            var plate = Ui.Pic("hud_pill", area, corner, new Vector2(84, -56), new Vector2(140, 52), Color.white, 96f / 52).transform;
            Ui.Icn("crystal", plate, side, new Vector2(28, 0), 38);
            var purseText = Ui.Label("", plate, side, new Vector2(92, 0), new Vector2(86, 44), 26, Color.white, TextAnchor.MiddleLeft);
            var x = Ui.Btn("close", area, new Vector2(1, 1), new Vector2(-54, -56), new Vector2(68, 68), Ui.Red, () => { Click(); Close(); });
            Ui.Icn("close", x.targetGraphic.transform, C, Vector2.zero, 44);

            Image rim;
            Transform box = Ui.Window(area, low, new Vector2(0, PetCard * 0.5f - 4), new Vector2(700, PetCard), out rim, false);
            rim.raycastTarget = true;

            // Все питомцы в ряд
            var frames = new Image[n]; var cells = new Button[n]; var faces = new Image[n]; var levels = new Text[n]; var locks = new GameObject[n]; var flags = new GameObject[n];
            for (int i = 0; i < n; i++)
            {
                int k = i;
                var spot = new Vector2((i - (n - 1) * 0.5f) * 84, -58);
                frames[i] = Ui.Pic("panel", box, top, spot, new Vector2(86, 96), Color.white, 2.1f);
                cells[i] = Ui.Btn("pet " + Content.Pets[i].Id, box, top, spot + new Vector2(0, 2), new Vector2(80, 88), Color.white, () => ChoosePet(k), "cell_off", 1.5f);
                Transform face = cells[i].targetGraphic.transform;
                faces[i] = Ui.Icn("pet_" + Content.Pets[i].Id, face, C, new Vector2(0, 1), 84); // у портрета своя рама
                levels[i] = Ui.Label("", face, new Vector2(1, 0), new Vector2(-28, 17), new Vector2(40, 26), 20, Color.white, TextAnchor.MiddleRight);
                locks[i] = Ui.Icn("lock", face, new Vector2(1, 0), new Vector2(-15, 17), 30).gameObject;
                flags[i] = Ui.Icn("seal", face, corner, new Vector2(10, -10), 34).gameObject;
            }

            // Выбранный
            Image cardTone = Ui.Lux(box, top, new Vector2(0, -244), new Vector2(664, 262));
            Transform card = cardTone.transform;
            // Слева большой портрет, справа всё о питомце
            const float from0 = 198, span = 452;
            var halo = Ui.Pic("glow", card, corner, new Vector2(102, -98), new Vector2(262, 262), Color.white);
            var big = Ui.Icn("pet_cub", card, corner, new Vector2(102, -98), 176);
            var name = Ui.Label("", card, corner, new Vector2(from0 + 125, -34), new Vector2(250, 46), 35, Color.white, TextAnchor.MiddleLeft);
            var title = Ui.Label("", card, corner, new Vector2(from0 + 125, -68), new Vector2(250, 28), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            Transform blow = Ui.Pic("kit_well", card, new Vector2(1, 1), new Vector2(-112, -48), new Vector2(196, 58), Color.white, 2.2f).transform;
            var blowIcon = Ui.Icn(Ui.TypeIcon(DamageType.Melee), blow, side, new Vector2(34, 0), 48);
            var damage = Ui.Label("", blow, side, new Vector2(62 + 64, 0), new Vector2(128, 44), 25, Ui.Gold, TextAnchor.MiddleLeft);

            // Опыт, а у чужого на этом месте тот, за кого он даётся
            const float road = span - 8;
            Transform bar = petBar = Ui.Pic("kit_well", card, corner, new Vector2(from0 + span * 0.5f, -105), new Vector2(span, 38), Color.white, 2.9f).transform;
            var fill = Ui.Pic("panel", bar, side, new Vector2(4, 0), new Vector2(0, 30), MeshKit.Hex(0x45B04F), 3.5f).rectTransform;
            fill.pivot = new Vector2(0, 0.5f);
            var levelText = Ui.Label("", bar, side, new Vector2(18 + 100, 0), new Vector2(200, 34), 22, Color.white, TextAnchor.MiddleLeft);
            var xpText = Ui.Label("", bar, right, new Vector2(-18 - 100, 0), new Vector2(200, 34), 21, Color.white, TextAnchor.MiddleRight);
            Transform from = Ui.Node("from", card, corner, new Vector2(from0 + span * 0.5f, -105), new Vector2(span, 38));
            var fromIcon = Ui.Icn("vip", from, side, new Vector2(24, 0), 50);
            var fromText = Ui.Label("", from, side, new Vector2(56 + 198, 0), new Vector2(396, 36), 22, Ui.Gold, TextAnchor.MiddleLeft);

            // Умение: сейчас и на уровне, где число вырастет
            Transform sum = Ui.Pic("kit_well", card, top, new Vector2(0, -222), new Vector2(636, 60), Color.white, 2.2f).transform;
            var strip = new GrowthStrip(sum);
            var about = Ui.Label("", card, corner, new Vector2(from0 + span * 0.5f, -157), new Vector2(span, 58), 21, Color.white, TextAnchor.MiddleLeft, false);

            var use = Ui.Btn("use", box, low, new Vector2(-170, 66), new Vector2(324, 92), Ui.Green, () =>
            {
                PetDef p = Content.Pets[petShown];
                bool with = world.Buddy != null && world.Buddy.Def == p;
                world.SetPet(with ? null : p.Id);
                if (!with) Podium.PetJoy();
                Click();
                Refresh();
            });
            var useText = Ui.Label("", use.targetGraphic.transform, C, Vector2.zero, new Vector2(312, 60), 29, Color.white);
            var feed = Ui.Btn("feed", box, low, new Vector2(170, 66), new Vector2(324, 92), Ui.Ember, FeedPet);
            Transform ff = feed.targetGraphic.transform;
            Ui.Icn("treat", ff, side, new Vector2(40, 2), 60);
            Ui.Label(Lang.T("Угостить"), ff, C, new Vector2(-10, 0), new Vector2(170, 60), 28, Color.white);
            Ui.Icn("crystal", ff, right, new Vector2(-72, 0), 40);
            Ui.Label(Content.PetFeedPrice.ToString(), ff, right, new Vector2(-32, 0), new Vector2(48, 50), 28, Color.white);
            var seek = Ui.Btn("find", box, low, new Vector2(0, 66), new Vector2(520, 92), Ui.Blue, () =>
            {
                PetDef p = Content.Pets[petShown];
                if (p.Vip > 0) { Click(); OpenVip(p.Vip); return; }
                Seek = PetBoss(p);
                Flag = null;
                Click();
                Close();
            });
            var seekIcon = Ui.Icn("lens", seek.targetGraphic.transform, side, new Vector2(48, 0), 58);
            var seekText = Ui.Label("", seek.targetGraphic.transform, C, new Vector2(24, 0), new Vector2(420, 60), 29, Color.white);
            var wait = Ui.Label("", box, low, new Vector2(0, 66), new Vector2(640, 60), 25, Ui.Cream);

            refreshWindow = () =>
            {
                purseText.text = Ui.Num(world.Crystals);
                for (int i = 0; i < n; i++)
                {
                    PetDef q = Content.Pets[i];
                    bool own = world.HasPet(q.Id);
                    frames[i].color = i == petShown ? Color.white : Ui.Ink;
                    Ui.SetCell(cells[i], own ? PetRank(q) : -1);
                    faces[i].color = own ? Color.white : Ui.Absent;
                    levels[i].text = own ? world.PetLevel(q.Id).ToString() : "";
                    locks[i].SetActive(!own);
                    flags[i].SetActive(world.Buddy != null && world.Buddy.Def == q);
                }

                PetDef p = Content.Pets[petShown];
                bool mine = world.HasPet(p.Id), with = world.Buddy != null && world.Buddy.Def == p;
                int into, level = world.PetLevel(p.Id, out into);
                bool grown = level == Content.PetMaxLevel;
                Ui.Tone(cardTone, Ui.RarityColor((Rarity)PetRank(p)), mine);
                Color light = Ui.RarityColor((Rarity)PetRank(p));
                halo.color = new Color(light.r, light.g, light.b, mine ? 0.75f : 0.3f);
                big.sprite = Ui.Icon("pet_" + p.Id);
                big.color = mine ? Color.white : Ui.Absent;
                name.text = p.Name;
                title.text = p.Title;
                blowIcon.sprite = Ui.Icon(Ui.TypeIcon(p.Type));
                damage.text = Ui.Num(world.PetDamage(p));
                bar.gameObject.SetActive(mine);
                from.gameObject.SetActive(!mine);
                float share = grown ? 1 : into / (float)Content.PetNeed(level);
                fill.gameObject.SetActive(share > 0.04f);
                fill.sizeDelta = new Vector2(road * share, 30);
                levelText.text = Lang.T("Уровень ") + level;
                xpText.text = grown ? Lang.T("взрослый") : into + "/" + Content.PetNeed(level);
                if (!mine)
                {
                    fromIcon.sprite = Ui.Icon(p.Vip > 0 ? "vip" : "boss_" + p.Boss);
                    fromText.text = p.Vip > 0 ? Lang.T("Награда за VIP ") + p.Vip : Lang.T("Придёт после ") + Content.Enemy(p.Boss).Of + (p.Circle > 0 ? Lang.T(", круг ") + (p.Circle + 1) : "");
                }

                // Умение растёт не на каждом уровне: показываем ближайший, где число изменится
                string word = PetValue(p, level);
                int next = level + 1;
                while (next <= Content.PetMaxLevel && PetValue(p, next) == word) next++;
                bool more = next <= Content.PetMaxLevel;
                strip.Mark(PetIcon(p));
                strip.Show(PetWord(p), !mine ? "" : more ? word : "", !mine || !more ? word : PetValue(p, next), mine && !more, more && mine && next > level + 1 ? Lang.T("на ур. ") + next : "");
                about.text = PetAbout(p, level);

                use.gameObject.SetActive(mine);
                feed.gameObject.SetActive(mine && !grown);
                ((RectTransform)use.transform).anchoredPosition = new Vector2(grown ? 0 : -170, 61);
                useText.text = with ? Lang.T("Отпустить") : Lang.T("Взять с собой");
                Ui.SetFace(use, with ? Ui.Blue : MeshKit.Hex(0x45B04F));
                Ui.SetFace(feed, world.Crystals >= Content.PetFeedPrice ? Ui.Ember : Ui.Grey);
                Enemy boss = mine ? null : PetBoss(p);
                bool go = !mine && (p.Vip > 0 || boss != null);
                seek.gameObject.SetActive(go);
                if (go)
                {
                    Ui.SetFace(seek, p.Vip > 0 ? MeshKit.Hex(0x8F5BD0) : Ui.Blue);
                    seekIcon.sprite = Ui.Icon(p.Vip > 0 ? "vip" : "lens");
                    seekText.text = p.Vip > 0 ? Lang.T("Посмотреть VIP ") + p.Vip : Lang.T("Найти босса");
                }
                wait.text = mine || go ? "" : p.Circle > world.Circle ? Lang.T("Этот босс приведёт его в круге ") + (p.Circle + 1) : Lang.T("Дорога к этому боссу ещё закрыта");
            };
            refreshWindow();
        }

        /// <summary>Питомцы выходят на поляну, chosen — на помост.</summary>
        void Yard(int chosen)
        {
            int n = Content.Pets.Length;
            var have = new bool[n]; var sizes = new float[n];
            for (int i = 0; i < n; i++) { have[i] = world.HasPet(Content.Pets[i].Id); sizes[i] = Podium.Growth(world.PetLevel(Content.Pets[i].Id)); }
            Podium.ShowPets(have, sizes, chosen, PetColor(Content.Pets[chosen]));
        }

        /// <summary>Праздник: к отряду пришёл новый питомец. В очереди праздников он отмечен этой приставкой.</summary>
        const string PetFeast = "pet:";

        public void PetJoined(string id) { Celebrate(PetFeast + id, 0); }
        /// <summary>Питомец ещё не представлен: до праздника его не видно и рядом с отрядом.</summary>
        public bool PetComing(string id) { return id != null && Awaits(PetFeast + id); }

        void PetArrives(RectTransform area, PetDef p)
        {
            Color glow = PetColor(p);
            Yard(System.Array.IndexOf(Content.Pets, p));
            Podium.ArrivePet();
            feastFrom = Podium.Veiled;
            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0), side = new Vector2(0, 0.5f);
            feastTitle = Ui.Label(Lang.T("Новый питомец!"), area, top, new Vector2(0, -118), new Vector2(700, 90), 64, Ui.Gold).rectTransform;
            feastTitle.localScale = Vector3.zero;
            const float high = 262;
            Transform card = FeastPlate(area, high, glow);
            Ui.Label(p.Name, card, top, new Vector2(0, -42), new Vector2(600, 64), 50, Color.white);
            Ui.Label(p.Title, card, top, new Vector2(0, -84), new Vector2(600, 34), 24, Color.Lerp(glow, Color.white, 0.35f));
            Transform gift = Ui.Pic("kit_well", card, low, new Vector2(0, 76), new Vector2(616, 124), Color.white, 1.7f).transform;
            Ui.Icn("paw", gift, side, new Vector2(62, 0), 84);
            Ui.Label(PetHelp(p, world.PetLevel(p.Id)), gift, C, new Vector2(50, 20), new Vector2(490, 60), 24, Ui.Gold);
            Ui.Label(world.Buddy != null && world.Buddy.Def == p ? Lang.T("Уже идёт с отрядом") : Lang.T("Ждёт тебя в окне питомцев"), gift, C, new Vector2(50, -34), new Vector2(490, 40), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
        }

        void ChoosePet(int k)
        {
            if (petShown == k) { Podium.Strike(false); return; }
            petShown = k;
            Podium.Call(k, PetColor(Content.Pets[k]));
            Click();
            refreshWindow();
        }

        /// <summary>Угощение летит с кнопки к питомцу, а он подрастает, когда поймает.</summary>
        void FeedPet()
        {
            PetDef p = Content.Pets[petShown];
            int before = world.PetLevel(p.Id);
            if (!world.FeedPet(p.Id)) { if (OnSound != null) OnSound("no"); return; }
            if (OnSound != null) OnSound("buy");
            int level = world.PetLevel(p.Id);
            Podium.Treat(TreatFlight, level > before);
            Podium.Raise(petShown, true, Podium.Growth(level));
            float tall = Screen.height / canvas.scaleFactor * (safe.anchorMax.y - safe.anchorMin.y);
            Vector2 start = new Vector2(100, 90), to = new Vector2(0, PetCard + (tall - PetCard) * 0.36f);
            var treat = Ui.Icn("treat", petArea, new Vector2(0.5f, 0), start, 76).rectTransform;
            treat.localScale = Vector3.zero;
            flyers.Add(new Flyer { Rect = treat, From = start, Mid = new Vector2(190, to.y + 60), To = to, Time = TreatFlight, Turn = 260, Coin = true });
            petPop = 1;
            Refresh();
        }

        /// <summary>Питомец вырос прямо в окне: над ним всплывает новый уровень.</summary>
        public void PetRaised(string id, int level)
        {
            if (Content.Pets[petShown].Id != id) return;
            float tall = Screen.height / canvas.scaleFactor * (safe.anchorMax.y - safe.anchorMin.y);
            var at = new Vector2(0, PetCard + (tall - PetCard) * 0.66f);
            var text = Ui.Label(Lang.T("Уровень ") + level + "!", petArea, new Vector2(0.5f, 0), at, new Vector2(600, 80), 52, Ui.Gold);
            text.rectTransform.localScale = Vector3.zero;
            flyers.Add(new Flyer { Rect = text.rectTransform, Text = text, From = at, Mid = at + new Vector2(0, 40), To = at + new Vector2(0, 56), In = TreatFlight, Time = 1.5f });
        }

        void ClosePets()
        {
            petsOpen = false;
            petArea = null;
            petBar = null;
            petPop = 0;
            Stage(false, 0, 0);
        }

        void TickPets(float dt)
        {
            if (petPop <= 0 || petBar == null) return;
            petPop = Mathf.MoveTowards(petPop, 0, dt * 2.6f);
            float s = Mathf.Sin(petPop * Mathf.PI * 3) * petPop * 0.06f;
            petBar.localScale = new Vector3(1 + s * 0.4f, 1 + s * 3, 1);
        }
    }
}
