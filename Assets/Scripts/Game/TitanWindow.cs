using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Окно «Мощь Титана»: сам Титан на помосте, вокруг него семь самоцветов, внизу хранитель выбранного самоцвета и сила Титана.
    /// Здесь же сцена у алтаря, когда все семь собраны: самоцветы влетают в Титана, и камень раскалывается.
    /// </summary>
    public partial class Hud
    {
        const float TitanCard = 566, WakeCard = 486;
        const float FeedFrom = 0.7f, FeedStep = 0.26f;

        /// <summary>Чем Титан силён: значок, название, нынешнее число и число на следующем уровне.</summary>
        class Might { public string Icon, Name, Now, Next; public Color Tone; }
        /// <summary>Кнопка поверх самоцвета и значок в её углу.</summary>
        class GemMark { public RectTransform Rect; public Image State; public GameObject Plate; }

        bool titanOpen;
        int titanGem;
        readonly List<GemMark> gemMarks = new List<GemMark>();
        /// <summary>Самоцветы в оправах поверх сцены и сияние вокруг выбранного. Картинки рисует art/jewels.py.</summary>
        Image[] jewels;
        RectTransform jewelPick;

        GameObject wakeSheet;
        CanvasGroup wakeLook;
        RectTransform wakeTitle, wakeTap, wakeBox;
        Image wakeFlash;
        int wakeFrom, wakeLevel, wakeFed;
        float wakeAge, wakeIn;
        bool wakeDone;

        /// <summary>Во весь экран показывают пробуждение Титана.</summary>
        public bool Waking { get { return wakeSheet != null; } }

        static List<Might> Mights(int level)
        {
            int was = Mathf.Max(1, level), next = was + 1;
            bool more = level > 0 && level < Content.TitanMaxLevel;
            return new List<Might>
            {
                new Might { Tone = CritTone, Icon = "melee", Name = Lang.T("Удар по всем рядом"), Now = Blow(was), Next = more ? Blow(next) : null },
                new Might { Tone = WareOf(Stat.Ranged), Icon = "clock", Name = Lang.T("Держится"), Now = Lasts(was), Next = more ? Lasts(next) : null },
                new Might { Tone = WareOf(Stat.Melee), Icon = "armor", Name = Lang.T("Урон по отряду"), Now = "-" + Percent(Content.TitanGuard) },
                new Might { Tone = WareOf(Stat.Regen), Icon = "regen", Name = Lang.T("Лечит отряд"), Now = "+" + Percent(Content.TitanHeal) }
            };
        }

        static string Blow(int level) { return "×" + Lang.Dot((Content.TitanBlow + Content.TitanBlowStep * (level - 1)).ToString("0.#")); }
        static string Lasts(int level) { return Mathf.RoundToInt(Content.TitanTime + Content.TitanTimeStep * (level - 1)) + Lang.T(" с"); }

        /// <summary>Плитка силы. was — прежнее число, с ним плитка показывает рост, иначе подсказывает, что даст следующий круг.</summary>
        static RectTransform MightTile(Transform box, Vector2 anchor, Vector2 at, Vector2 size, Might m, string was)
        {
            var side = new Vector2(0, 0.5f);
            RectTransform tile = Ui.Pic("panel", box, anchor, at, size, was != null ? Ui.Gold : Ui.Ink, 2.1f).rectTransform;
            Ui.Lux(tile, C, Vector2.zero, size - new Vector2(5, 5), 2.2f, m.Tone);
            Ui.Icn(m.Icon, tile, side, new Vector2(40, 0), 54);
            float room = size.x - 84;
            Ui.Label(m.Name, tile, side, new Vector2(76 + room * 0.5f, 17), new Vector2(room, 28), 18, Ui.Cream, TextAnchor.MiddleLeft, false);
            float x = 76;
            if (was != null)
            {
                float old = Ui.Wide(was, 24) + 8;
                Ui.Label(was, tile, side, new Vector2(x + old * 0.5f, -14), new Vector2(old + 8, 36), 24, new Color(0.74f, 0.79f, 0.86f, 1), TextAnchor.MiddleLeft);
                x += old;
                Ui.Icn("arrow", tile, side, new Vector2(x + 13, -14), 24).rectTransform.localRotation = Quaternion.Euler(0, 0, -90);
                x += 34;
            }
            float wide = Ui.Wide(m.Now, 28) + 8;
            Ui.Label(m.Now, tile, side, new Vector2(x + wide * 0.5f, -14), new Vector2(wide + 10, 38), 28, was != null ? Ui.Green : Color.white, TextAnchor.MiddleLeft);
            if (was != null || m.Next == null) return tile;
            var chip = Ui.Pic("kit_well", tile, new Vector2(1, 0.5f), new Vector2(-50, -14), new Vector2(86, 30), Color.white, 3.4f).transform;
            Ui.Icn("up", chip, side, new Vector2(16, 0), 22);
            Ui.Label(m.Next, chip, side, new Vector2(56, 0), new Vector2(60, 28), 18, Ui.Green);
            return tile;
        }

        void OpenTitan()
        {
            Close();
            if (OnSound != null) OnSound("open");
            Stick.Release();
            HideToast();
            titanOpen = true;
            bool awake = world.TitanLevel > 0;
            titanGem = FirstGem();

            RectTransform area = Sheet("titan window", out window);
            Opened = "titan";
            Stage(true, TitanCard + 26, 150);
            Podium.ShowTitan(awake, world.Gems, false);
            Podium.Choose(titanGem);

            var turn = Ui.Fill("turntable", area);
            turn.offsetMin = new Vector2(0, TitanCard);
            turn.gameObject.AddComponent<Image>().color = Color.clear;
            var table = turn.gameObject.AddComponent<Turntable>();
            table.Podium = Podium;
            table.Canvas = canvas;

            Vector2 top = new Vector2(0.5f, 1), side = new Vector2(0, 0.5f);
            Ui.Label(Lang.T("Мощь Титана"), area, top, new Vector2(0, -58), new Vector2(540, 70), 50, Color.white);
            Ui.Label(awake ? Lang.T("Уровень ") + world.TitanLevel : Lang.T("Спит в камне"), area, top, new Vector2(0, -102), new Vector2(560, 36), 25, awake ? Ui.Gold : MeshKit.Hex(0xA9B6DA));
            var x = Ui.Btn("close", area, new Vector2(1, 1), new Vector2(-54, -56), new Vector2(68, 68), Ui.Red, () => { Click(); Close(); });
            Ui.Icn("close", x.targetGraphic.transform, C, Vector2.zero, 44);

            Jewels(area);
            gemMarks.Clear();
            for (int i = 0; i < Content.GemCount; i++)
            {
                int gem = i;
                var b = Ui.Btn("gem " + i, area, Vector2.zero, new Vector2(-500, 0), new Vector2(104, 104), Color.clear, () => { titanGem = gem; Podium.Choose(gem); Click(); refreshWindow(); });
                b.GetComponent<Image>().color = Color.clear;
                b.targetGraphic.color = Color.clear;
                var plate = Ui.Icn("circle", b.targetGraphic.transform, C, new Vector2(30, -30), 38);
                plate.color = Ui.Ink;
                gemMarks.Add(new GemMark { Rect = (RectTransform)b.transform, Plate = plate.gameObject, State = Ui.Icn("lock", plate.transform, C, Vector2.zero, 26) });
            }

            Image rim;
            Transform box = Ui.Window(area, new Vector2(0.5f, 0), new Vector2(0, TitanCard * 0.5f - 4), new Vector2(700, TitanCard), out rim, false);
            rim.raycastTarget = true;

            // Сколько самоцветов собрано: табличка лежит на краю карточки
            Transform tally = Ui.Pic("kit_well", box, top, new Vector2(0, -2), new Vector2(364, 56), Color.white, 2f).transform;
            Text found = Ui.Label("", tally, C, Vector2.zero, new Vector2(350, 44), 25, Ui.Gold);

            // Хранитель выбранного самоцвета
            Image cardTone = Ui.Lux(box, top, new Vector2(0, -132), new Vector2(664, 176), 1.7f);
            Transform card = cardTone.transform;
            Image edge = Ui.Pic("panel", card, side, new Vector2(92, 0), new Vector2(156, 156), Color.white, 1.9f);
            Transform plate2 = Ui.Pic("panel", card, side, new Vector2(92, 0), new Vector2(146, 146), MeshKit.Hex(0x2B2A3C), 2f).transform;
            Image face = Ui.Icn("star", plate2, C, Vector2.zero, 134);
            Image jewel = Ui.Icn("gem_0", card, side, new Vector2(156, -56), 62);
            RectTransform about = null;
            Button find = Ui.Btn("find", card, new Vector2(1, 0.5f), new Vector2(-92, 42), new Vector2(160, 68), Ui.Blue, () => { Seek = Guardian(titanGem); Flag = null; Click(); Close(); });
            Ui.Icn("lens", find.targetGraphic.transform, side, new Vector2(32, 0), 42);
            Ui.Label(Lang.T("Найти"), find.targetGraphic.transform, C, new Vector2(19, 0), new Vector2(110, 50), 24, Color.white);

            // Сила
            var mights = Mights(world.TitanLevel);
            for (int i = 0; i < mights.Count; i++) MightTile(box, top, new Vector2((i % 2 * 2 - 1) * 168, -268 - i / 2 * 84), new Vector2(328, 78), mights[i], null);

            // Заряд: кнопка с полосой, полная зовёт превращаться
            const float road = 658;
            Ui.Pic("kit_well", box, top, new Vector2(0, -421), new Vector2(664, 40), Color.white, 2.9f);
            RectTransform fill = Ui.Pic("panel", box, top, new Vector2(-road * 0.5f, -421), new Vector2(0, 34), Ui.Ember, 3.4f).rectTransform;
            fill.pivot = new Vector2(0, 0.5f);
            Text charge = Ui.Label("", box, top, new Vector2(0, -421), new Vector2(640, 36), 21, Color.white);
            Text foot = Ui.Label("", box, new Vector2(0.5f, 0), new Vector2(0, 62), new Vector2(640, 84), 21, Ui.Gold, TextAnchor.MiddleCenter, false);

            refreshWindow = () =>
            {
                Enemy g = Guardian(titanGem);
                EnemyDef d = Content.Guard(titanGem);
                Color c = Altar.Colors[titanGem];
                int land = Core.Map.ZoneOf(g.Home);
                bool have = world.Gems[titanGem], shut = land > world.OpenGates;
                found.text = world.AltarLit ? Lang.T("Все семь в алтаре") : Lang.T("Самоцветы: ") + world.GemsFound + Lang.T(" из ") + Content.GemCount;
                Ui.Tone(cardTone, c, !shut);
                edge.color = c;
                face.sprite = Ui.Icon(FoeFace(d));
                face.color = shut ? new Color(0.13f, 0.12f, 0.18f, 1) : Color.white;
                jewel.sprite = Ui.Icon("gem_" + titanGem);
                jewel.color = have ? Color.white : new Color(0.32f, 0.34f, 0.42f, 1);
                find.gameObject.SetActive(!have && !shut && g.Alive);
                if (about != null) Object.Destroy(about.gameObject);
                about = Ui.Node("about", card, C, Vector2.zero, new Vector2(664, 176));
                const float left = 192;
                bool go = !have && !shut && g.Alive;
                float room = go ? 296 : 460, mid = left + room * 0.5f, size = 30;
                while (size > 19 && Ui.Wide(d.Name, size) > room) size--;
                Ui.Label(Content.GemNames[titanGem] + Lang.T(" самоцвет"), about, side, new Vector2(mid, 62), new Vector2(room, 30), 20, Color.Lerp(c, Color.white, 0.65f), TextAnchor.MiddleLeft);
                Ui.Label(d.Name, about, side, new Vector2(mid, 32), new Vector2(room + 6, 42), (int)size, Color.white, TextAnchor.MiddleLeft);
                Ui.Label(Story.Lands[land], about, side, new Vector2(mid, 2), new Vector2(room, 30), 19, Ui.Cream, TextAnchor.MiddleLeft, false);
                if (go)
                {
                    Ui.Icn("heart", about, side, new Vector2(left + 292, -20), 32);
                    Ui.Label(Ui.Num(g.MaxHp), about, side, new Vector2(left + 376, -20), new Vector2(124, 34), 22, Color.white, TextAnchor.MiddleLeft);
                    Traits(about, left, d);
                }
                else
                {
                    string say = world.Placed[titanGem] ? Lang.T("Стоит в алтаре") : have ? Lang.T("Найден, отнеси его к алтарю") : shut ? Lang.T("Откроется после ") + Content.GateBoss(land).Of : Lang.T("Хранитель вернётся ") + (g.RevivesLeft > 0 ? Lang.T("через ") + Ui.Clock(g.RespawnLeft) : Lang.T("завтра"));
                    Ui.Icn(have ? "check" : shut ? "lock" : "clock", about, side, new Vector2(left + 18, -42), 36);
                    Ui.Label(say, about, side, new Vector2(left + 42 + 210, -42), new Vector2(420, 60), 22, have ? Ui.Green : Ui.Gold, TextAnchor.MiddleLeft);
                }

                fill.gameObject.SetActive(awake && world.Rage > 0.02f);
                fill.sizeDelta = new Vector2(road * Mathf.Clamp01(world.Rage), 34);
                charge.text = awake ? Lang.T("Заряд ") + Mathf.FloorToInt(world.Rage * 100) + Lang.T("%, победа даёт ") + Percent(1f / Content.RageWins) + Lang.T(", босс ") + Percent(Content.RageBoss) : Lang.T("Заряд появится, когда Титан проснётся");
                foot.text = world.AltarLit ? (world.TitanLevel < Content.TitanMaxLevel ? Lang.T("В следующем круге самоцветы появятся снова,\nи Титан станет сильнее") : Lang.T("Титан вырос до конца"))
                    : world.GemsReady ? Lang.T("Все семь собраны! Отнеси их к алтарю в лесу\nи встань в круг") : awake ? Lang.T("Собери семь самоцветов этого круга,\nи Титан поднимется на уровень") : Lang.T("Семь самоцветов разбудят Титана: ведущий сможет\nненадолго превращаться в каменного великана");
                for (int i = 0; i < gemMarks.Count; i++)
                {
                    Enemy w = Guardian(i);
                    bool got = world.Gems[i], closed = Core.Map.ZoneOf(w.Home) > world.OpenGates;
                    gemMarks[i].Plate.SetActive(got || closed);
                    gemMarks[i].State.sprite = Ui.Icon(got ? "check" : "lock");
                }
            };
            refreshWindow();
        }

        /// <summary>Чем бьёт хранитель и чем бить его.</summary>
        static void Traits(Transform card, float left, EnemyDef d)
        {
            float x = left;
            if (d.Damage > 0) x = Trait(card, x, Lang.T("Его удар"), MeshKit.Hex(0xFFA79A), Ui.TypeIcon(d.Hits)) + 22;
            for (int pass = 0; pass < 2; pass++)
            {
                string first = null;
                float best = pass == 0 ? 1.05f : 0.95f;
                for (int t = 0; t < 3; t++)
                {
                    float k = d.Versus((DamageType)t);
                    if (pass == 0 ? k > best : k < best) { best = k; first = Ui.TypeIcon((DamageType)t); }
                }
                if (first == null) continue;
                Trait(card, x, pass == 0 ? Lang.T("Слабость") : Lang.T("Почти не берёт"), pass == 0 ? Ui.Green : Ui.Cream, first);
                return;
            }
        }

        /// <summary>Самоцвет, о котором окно расскажет сразу: к которому идём, иначе первый доступный.</summary>
        int FirstGem()
        {
            if (Seek != null && Seek.Def.Gem > 0 && !world.Gems[Seek.Def.Gem - 1]) return Seek.Def.Gem - 1;
            int later = -1;
            for (int i = 0; i < Content.GemCount; i++)
            {
                if (world.Gems[i]) continue;
                Enemy g = Guardian(i);
                if (Core.Map.ZoneOf(g.Home) <= world.OpenGates && g.Alive) return i;
                if (later < 0) later = i;
            }
            return later < 0 ? Content.GemCount - 1 : later;
        }

        void Jewels(Transform area)
        {
            RectTransform layer = Ui.Fill("jewels", area);
            jewelPick = Ui.Icn("gift_pick", layer, Vector2.zero, new Vector2(-500, 0), 100).rectTransform;
            jewels = new Image[Content.GemCount];
            for (int i = 0; i < jewels.Length; i++) jewels[i] = Ui.Icn("jewel_" + i, layer, Vector2.zero, new Vector2(-500, 0), 100);
        }

        void TickJewels(float time, Camera cam)
        {
            if (jewels == null || jewels[0] == null || !Podium.TitanShown) return;
            float scale = canvas.scaleFactor;
            for (int i = 0; i < jewels.Length; i++)
            {
                Vector3 at; float wide; bool have;
                bool here = Podium.GemLook(i, out at, out wide, out have);
                if (jewels[i].gameObject.activeSelf != here) jewels[i].gameObject.SetActive(here);
                if (!here) continue;
                Vector3 s = cam.WorldToScreenPoint(at), edge = cam.WorldToScreenPoint(at + new Vector3(wide, 0, 0));
                RectTransform r = jewels[i].rectTransform;
                r.anchoredPosition = new Vector2(s.x, s.y) / scale - Corner();
                r.localScale = Vector3.one * ((edge.x - s.x) / scale * 0.01f);
                r.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(time * 1.1f + i * 1.7f) * (have ? 5 : 2));
                jewels[i].color = have ? Color.white : new Color(0.36f, 0.38f, 0.5f, 1); // ненайденный камень спит
                if (!titanOpen || i != titanGem) continue;
                jewelPick.anchoredPosition = r.anchoredPosition;
                jewelPick.localScale = r.localScale * (1.62f + Mathf.Sin(time * 4) * 0.04f);
                jewelPick.localRotation = Quaternion.Euler(0, 0, time * -14);
            }
        }

        void CloseTitan()
        {
            titanOpen = false;
            gemMarks.Clear();
            Stage(false, 0, 0);
        }

        // ---------- Пробуждение ----------

        /// <summary>Все семь самоцветов встали в алтарь: скоро на весь экран покажут, как Титан просыпается.</summary>
        public void TitanWoke(int before, int level)
        {
            wakeFrom = before;
            wakeLevel = level;
            wakeIn = 1.5f; // сначала видно, как загорается сам алтарь
        }

        void OpenWake()
        {
            Close();
            Stick.Release();
            HideToast();
            RectTransform area = Sheet("titan wakes", out wakeSheet);
            wakeAge = 0;
            wakeFed = 0;
            wakeDone = false;
            Stage(true, WakeCard + 60, 210);
            var all = new bool[Content.GemCount];
            for (int i = 0; i < all.Length; i++) all[i] = true;
            Podium.ShowTitan(wakeFrom > 0, all, true);
            Jewels(area);

            Vector2 top = new Vector2(0.5f, 1), low = new Vector2(0.5f, 0);
            wakeTitle = Ui.Label(wakeFrom > 0 && wakeLevel > wakeFrom ? Lang.T("Титан стал сильнее!") : Lang.T("Титан пробудился!"), area, top, new Vector2(0, -112), new Vector2(700, 90), 60, Ui.Gold).rectTransform;
            wakeTitle.localScale = Vector3.zero;
            wakeBox = Ui.Node("card", area, low, new Vector2(0, 130 + 150), new Vector2(680, 330));
            wakeLook = wakeBox.gameObject.AddComponent<CanvasGroup>();
            wakeLook.alpha = 0;
            Image rim;
            Transform box = Ui.Window(wakeBox, C, Vector2.zero, new Vector2(680, 330), out rim, false);
            Ui.Label(Lang.T("Мощь Титана: уровень ") + wakeLevel, box, top, new Vector2(0, -36), new Vector2(620, 48), 32, Color.white);
            List<Might> now = Mights(wakeLevel), was = Mights(wakeFrom);
            for (int i = 0; i < now.Count; i++)
            {
                bool grew = wakeFrom > 0 && now[i].Now != was[i].Now;
                now[i].Next = null;
                MightTile(box, top, new Vector2((i % 2 * 2 - 1) * 164, -108 - i / 2 * 86), new Vector2(320, 80), now[i], grew ? was[i].Now : null);
            }
            Ui.Label(Lang.T("Круглая кнопка справа внизу превратит\nведущего в Титана, она уже заряжена"), box, low, new Vector2(0, 46), new Vector2(620, 64), 22, Ui.Cream, TextAnchor.MiddleCenter, false);
            wakeTap = Ui.Label(Lang.T("Нажми, чтобы продолжить"), area, low, new Vector2(0, 76), new Vector2(600, 50), 27, Color.white).rectTransform;
            wakeTap.gameObject.SetActive(false);
            wakeFlash = Ui.Pic(Ui.Flat, wakeSheet.transform, C, Vector2.zero, new Vector2(3000, 3000), Color.clear);
            var tap = Ui.Btn("titan done", wakeSheet.transform, C, Vector2.zero, new Vector2(2000, 3000), Color.clear, EndWake);
            tap.targetGraphic.color = Color.clear;
            tap.GetComponent<Image>().color = Color.clear;
            if (OnSound != null) OnSound("open");
        }

        void EndWake()
        {
            if (wakeSheet == null) return;
            float ready = FeedFrom + FeedStep * Content.GemCount;
            if (!wakeDone) { if (wakeAge > 0.6f && wakeAge < ready) wakeAge = ready; return; } // нетерпеливому самоцветы долетят сразу
            if (wakeAge < 0.9f) return;
            Click();
            Object.Destroy(wakeSheet);
            wakeSheet = null;
            Stage(false, 0, 0);
            Refresh();
        }

        void TickTitanWindow(float dt, float time, Camera cam)
        {
            TickJewels(time, cam);
            if (titanOpen && Podium.TitanShown)
                for (int i = 0; i < gemMarks.Count; i++)
                {
                    Vector3 s = cam.WorldToScreenPoint(Podium.GemAt(i));
                    gemMarks[i].Rect.anchoredPosition = new Vector2(s.x, s.y) / canvas.scaleFactor - Corner();
                }
            if (wakeLevel > 0 && wakeSheet == null && feast == null && unbox == null && vipSheet == null && window == null && !Unpacking && !Scene && !world.Dead && (wakeIn -= dt) <= 0) OpenWake();
            if (wakeSheet == null) return;
            wakeAge += dt;
            // Пока самоцветы летят, Титан стоит посередине экрана, а потом камера освобождает место карточке
            float room = wakeDone ? 1 - Mathf.Exp(-wakeAge * 4.5f) : 0;
            Podium.Bottom = Mathf.Lerp(250, WakeCard + 60, room) / (Screen.height / canvas.scaleFactor);
            if (!wakeDone)
            {
                // Самоцветы влетают по одному, потом короткая тишина и треск камня
                while (wakeFed < Content.GemCount && wakeAge >= FeedFrom + FeedStep * wakeFed) Podium.Feed(wakeFed++);
                float k = Mathf.Clamp01((wakeAge - FeedFrom - FeedStep * Content.GemCount) / 0.7f);
                wakeFlash.color = new Color(1f, 0.86f, 0.6f, k * k * 0.75f);
                if (k < 1) return;
                wakeDone = true;
                wakeAge = 0;
                wakeLevel = 0;
                Podium.Crack();
                if (OnSound != null) OnSound("titan_on");
                return;
            }
            wakeFlash.color = new Color(1f, 0.9f, 0.7f, Mathf.Clamp01(1 - wakeAge * 2.4f) * 0.75f);
            float t = Mathf.Clamp01(wakeAge / 0.32f);
            wakeTitle.localScale = Vector3.one * (t * (1 + Mathf.Sin(t * Mathf.PI) * 0.4f) + 0.001f);
            float up = Mathf.Clamp01((wakeAge - 0.35f) / 0.4f), ease = 1 - (1 - up) * (1 - up);
            wakeLook.alpha = up;
            wakeBox.anchoredPosition = new Vector2(0, 280 - (1 - ease) * 120);
            wakeTap.gameObject.SetActive(wakeAge > 1.4f);
            wakeTap.localScale = Vector3.one * (1 + Mathf.Sin(time * 4) * 0.03f);
        }

        /// <summary>Левый нижний угол безопасной области: от него считаются места внутри окна.</summary>
        Vector2 Corner() { return new Vector2(safe.anchorMin.x * Screen.width, safe.anchorMin.y * Screen.height) / canvas.scaleFactor; }
    }
}
