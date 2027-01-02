using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Разговор с жителем: портрет, слова по буквам, а в конце облёт камеры к цели задания.</summary>
    public partial class Hud
    {
        const float LettersPerSecond = 46, TalkHeight = 214, FaceWide = 640, FaceTall = 640;

        /// <summary>С кем сейчас разговор, -1 — ни с кем.</summary>
        public int TalkFolk = -1;
        /// <summary>Камера подошла к собеседникам (0..1) и улетела к цели задания (0..1).</summary>
        public float Near, Far;
        public V2 FarGoal;
        /// <summary>Житель начал новую строку: кто и радуется ли он.</summary>
        public System.Action<int, bool> OnLine;
        public UnityAction<int> OnVoice;
        /// <summary>Насколько открыт рот говорящего, от 0 до 1.</summary>
        public System.Action<int, float> OnLips;
        /// <summary>Камера долетела до цели.</summary>
        public UnityAction OnArrive;

        GameObject talk, tour;
        RectTransform talkFace, talkPanel, talkNext, tourText, tourArrow;
        Text talkText;
        string[] talkLines;
        string talkLine;
        int talkPage, talkSaid;
        float talkAge, talkTyped, tourAge, tourGo, tourBack, tourTall;
        bool tourTold;
        /// <summary>Одна поза на портрете: сам снимок и лоскуты с закрытыми веками и открытым ртом.</summary>
        class Pose { public RectTransform Pic; public Image Eyes, Half, Wide; }
        Pose talkSpeaks, talkWaves, talkPose;
        float talkBlinkIn, talkBlink, talkMouth;

        /// <summary>Идёт разговор, облёт или выход босса: мир стоит, обычный интерфейс спрятан.</summary>
        public bool Scene { get { return talk != null || tour != null || meet != null || pass != null && window == null || cross != null || riseSheet != null || front != null || win != null; } }
        /// <summary>Ничего не показывается и не ждёт очереди: можно начинать разговор.</summary>
        public bool Free { get { return !WindowOpen && feasts.Count == 0 && onward == null; } }

        public void OpenTalk(int folk)
        {
            Stick.Release();
            HideToast();
            HideTitle();
            TalkFolk = folk;
            FolkDef d = Story.Folk[folk];
            talkLines = world.Speech(folk);
            talkAge = 0;
            if (OnSound != null) OnSound("open");

            RectTransform area = Sheet("talk", out talk);
            talk.GetComponent<Image>().color = new Color(0.03f, 0.05f, 0.09f, 0.42f);
            var tap = talk.AddComponent<Button>();
            tap.targetGraphic = talk.GetComponent<Image>();
            tap.transition = Selectable.Transition.None;
            tap.onClick.AddListener(TalkTap);

            var low = new Vector2(0.5f, 0);
            talkFace = Ui.Node("folk", area, Vector2.zero, Vector2.zero, new Vector2(FaceWide, FaceTall));
            // За собеседником темнее, чем вокруг, а сбоку на него светит костёр: так же стоит свет и на самом портрете
            Ui.Pic("glow", talkFace, C, new Vector2(10, -10), new Vector2(1080, 1120), new Color(0.03f, 0.04f, 0.08f, 0.88f));
            Ui.Pic("glow", talkFace, C, new Vector2(-150, 60), new Vector2(620, 700), new Color(1f, 0.55f, 0.22f, 0.20f));
            talkSpeaks = Stand("talk_" + d.Id);
            talkWaves = Stand("glad_" + d.Id);
            talkBlinkIn = 1.4f;
            talkBlink = 1;
            talkMouth = 0;
            talkPanel = Ui.Node("talk", area, low, Vector2.zero, new Vector2(700, TalkHeight));
            Image rim;
            Transform box = Ui.Window(talkPanel, C, Vector2.zero, new Vector2(690, TalkHeight - 10), out rim, false);
            // Имя на ленте, которая лежит на верхнем крае таблички
            Transform ribbon = Ui.Pic("kit_ember2", talkPanel, new Vector2(0, 1), new Vector2(178, 4), new Vector2(316, 60), Color.white, 1.9f).transform;
            Ui.Label(d.Name + ", " + d.Trade, ribbon, C, new Vector2(0, 1), new Vector2(306, 44), d.Name.Length + d.Trade.Length > 16 ? 23 : 26, Color.white);
            talkText = Ui.Label("", box, new Vector2(0, 1), new Vector2(350, -110), new Vector2(650, 126), 28, Ui.Cream, TextAnchor.UpperLeft, false);
            talkNext = Ui.Icn("arrow", box, new Vector2(1, 0), new Vector2(-38, 34), 36).rectTransform;
            talkNext.localRotation = Quaternion.Euler(0, 0, 180);
            var skip = Ui.Btn("skip", area, new Vector2(1, 0), new Vector2(-108, 20 + TalkHeight + 40), new Vector2(180, 50), Ui.Panel, () => { Click(); EndTalk(); });
            Ui.Label(Lang.T("Пропустить"), skip.targetGraphic.transform, C, Vector2.zero, new Vector2(176, 40), 22, Ui.Cream);

            HideWorldUi(true);
            TalkLine(0);
            PlaceTalk(0);
        }

        void TalkLine(int page)
        {
            talkPage = page;
            talkLine = EvenText.Split(talkLines[page], talkText.fontSize, talkText.rectTransform.sizeDelta.x); // переносы ставим сразу, чтобы при печати слова не прыгали со строки на строку
            talkTyped = 0;
            talkSaid = 0;
            talkText.text = "";
            talkNext.gameObject.SetActive(false);
            Strike(page == 0 ? talkWaves : talkSpeaks);
            if (OnLine != null) OnLine(TalkFolk, page == 0 && world.Grateful(TalkFolk));
        }

        void TalkTap()
        {
            if (talk == null || talkAge < 0.25f) return; // палец мог лежать на экране: он только что вёл отряд
            if (talkTyped < talkLine.Length) { talkTyped = talkLine.Length; return; }
            Click();
            if (talkPage + 1 < talkLines.Length) TalkLine(talkPage + 1); else EndTalk();
        }

        void EndTalk()
        {
            int folk = TalkFolk;
            Object.Destroy(talk);
            talk = null;
            if (OnLips != null) OnLips(folk, 0);
            TalkFolk = -1;
            HideWorldUi(false);
            world.EndTalk(folk);
        }

        /// <summary>Во время разговора и облёта карта, кнопки и стрелка не нужны.</summary>
        void HideWorldUi(bool on)
        {
            safe.gameObject.SetActive(!on);
            vignette.gameObject.SetActive(!on);
            if (on) arrow.gameObject.SetActive(false);
        }

        /// <summary>Куда на портрете ложатся закрытые веки и открытый рот: середина и размер в долях снимка, печатают art/gallery.py (картины) и art/talkface.py (снимки с моделей).</summary>
        static readonly Dictionary<string, Vector4[]> faces = new Dictionary<string, Vector4[]>
        {
            { "glad_kuzma", new[] { new Vector4(0.5000f, 0.5950f, 0.1600f, 0.0400f), new Vector4(0.5525f, 0.4100f, 0.4550f, 0.2500f) } },
            { "glad_marta", new[] { new Vector4(0.5050f, 0.6675f, 0.1500f, 0.0350f), new Vector4(0.4925f, 0.5375f, 0.1750f, 0.1050f) } },
            { "glad_miron", new[] { new Vector4(0.5075f, 0.6600f, 0.1550f, 0.0600f), new Vector4(0.5075f, 0.5525f, 0.1050f, 0.0650f) } },
            { "glad_rada", new[] { new Vector4(0.4875f, 0.6800f, 0.1650f, 0.0400f), new Vector4(0.4850f, 0.5350f, 0.1900f, 0.1300f) } },
            { "glad_savva", new[] { new Vector4(0.5400f, 0.6075f, 0.1600f, 0.0450f), new Vector4(0.5725f, 0.4050f, 0.3850f, 0.2800f) } },
            { "glad_toivo", new[] { new Vector4(0.4900f, 0.6825f, 0.2000f, 0.0550f), new Vector4(0.5650f, 0.4900f, 0.4300f, 0.2700f) } },
            { "glad_zarina", new[] { new Vector4(0.4625f, 0.7125f, 0.1550f, 0.0450f), new Vector4(0.4950f, 0.5800f, 0.1800f, 0.1100f) } },
            { "talk_kuzma", new[] { new Vector4(0.4550f, 0.6250f, 0.1600f, 0.0500f), new Vector4(0.4900f, 0.4625f, 0.3800f, 0.2050f) } },
            { "talk_marta", new[] { new Vector4(0.4825f, 0.6200f, 0.1450f, 0.0300f), new Vector4(0.4650f, 0.4875f, 0.1800f, 0.1150f) } },
            { "talk_miron", new[] { new Vector4(0.5200f, 0.6350f, 0.1700f, 0.0700f), new Vector4(0.5350f, 0.5150f, 0.1300f, 0.0700f) } },
            { "talk_rada", new[] { new Vector4(0.4925f, 0.6425f, 0.1650f, 0.0450f), new Vector4(0.5275f, 0.5000f, 0.2450f, 0.1300f) } },
            { "talk_savva", new[] { new Vector4(0.4925f, 0.5575f, 0.1650f, 0.0650f), new Vector4(0.5150f, 0.3775f, 0.3100f, 0.3050f) } },
            { "talk_toivo", new[] { new Vector4(0.5150f, 0.6075f, 0.1500f, 0.0450f), new Vector4(0.5450f, 0.4200f, 0.3300f, 0.2400f) } },
            { "talk_zarina", new[] { new Vector4(0.4900f, 0.5750f, 0.1700f, 0.0600f), new Vector4(0.5750f, 0.4150f, 0.2600f, 0.1500f) } },
        };

        Pose Stand(string sprite)
        {
            Vector4[] at = faces[sprite];
            var pose = new Pose { Pic = Ui.Pic(sprite, talkFace, C, Vector2.zero, new Vector2(FaceWide, FaceTall), Color.white).rectTransform };
            pose.Eyes = Patch(sprite + "_blink", pose.Pic, at[0]);
            pose.Half = Patch(sprite + "_half", pose.Pic, at[1]);
            pose.Wide = Patch(sprite + "_wide", pose.Pic, at[1]);
            pose.Pic.gameObject.SetActive(false);
            return pose;
        }

        /// <summary>Здоровается, подняв руку, а дальше рассказывает.</summary>
        void Strike(Pose pose)
        {
            if (talkPose != null && talkPose.Pic != null) talkPose.Pic.gameObject.SetActive(false);
            talkPose = pose;
            pose.Pic.gameObject.SetActive(true);
        }

        static Image Patch(string sprite, Transform face, Vector4 at)
        {
            Image p = Ui.Pic(sprite, face, Vector2.zero, new Vector2(at.x * FaceWide, at.y * FaceTall), new Vector2(at.z * FaceWide, at.w * FaceTall), Color.white);
            p.gameObject.SetActive(false);
            return p;
        }

        /// <summary>Гласные открывают рот широко, согласные чуть-чуть, а на пробелах и знаках он закрыт.</summary>
        static float Lips(char c)
        {
            if (!char.IsLetter(c)) return 0;
            return "аоуэыяёеиюіїєaeiouy".IndexOf(char.ToLowerInvariant(c)) >= 0 ? 1 : 0.35f;
        }

        void TalkFaceTick(float dt)
        {
            talkBlink += dt;
            talkBlinkIn -= dt;
            if (talkBlinkIn <= 0) { talkBlink = 0; talkBlinkIn = Random.value < 0.2f ? 0.26f : 1.6f + Random.value * 3; }
            bool speaks = talkAge > 0.25f && talkTyped < talkLine.Length;
            // Буквы бегут быстрее губ, поэтому рот догоняет их плавно
            talkMouth = Mathf.Lerp(talkMouth, speaks ? Lips(talkLine[(int)talkTyped]) : 0, 1 - Mathf.Exp(-dt * 20));
            Show(talkPose.Eyes, Actor.Blink(talkBlink) > 0.55f);
            Show(talkPose.Wide, talkMouth > 0.62f);
            Show(talkPose.Half, talkMouth > 0.24f && talkMouth <= 0.62f);
            if (OnLips != null) OnLips(TalkFolk, talkMouth);
        }

        static void Show(Image p, bool on) { if (p.gameObject.activeSelf != on) p.gameObject.SetActive(on); }

        void PlaceTalk(float time)
        {
            float k = Mathf.Clamp01(talkAge / 0.32f), ease = 1 - (1 - k) * (1 - k) * (1 - k);
            talkPanel.anchoredPosition = new Vector2(0, Mathf.Lerp(-TalkHeight, 20 + TalkHeight * 0.5f, ease));
            float hop = Mathf.Max(0, 1 - talkTyped / 9f);
            float breath = Mathf.Sin(time * 1.9f);
            talkFace.localScale = new Vector3(1 - breath * 0.002f, 1 + breath * 0.005f, 1);
            talkFace.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(time * 0.8f) * 0.45f - talkMouth * 0.35f); // чуть покачивается и кивает в такт речи
            talkFace.anchoredPosition = new Vector2(Mathf.Lerp(-FaceWide * 0.6f, FaceWide * 0.5f - 22, ease), 20 + TalkHeight + FaceTall * 0.5f - 22 + breath * 2 + Mathf.Sin(hop * Mathf.PI) * 9);
        }

        // ---------- Задание принято ----------
        /// <summary>Заголовок задания и облёт: камера летит к цели, ждёт и возвращается.</summary>
        public void Accept(QuestDef q)
        {
            V2 goal;
            bool fly = world.QuestGoal(out goal);
            Tour(fly, goal);
            Ui.Label(Lang.T("Задание принято!"), Notice(QuestFace(q), 30, q.Title, q.Text, q.Crystals), C, new Vector2(0, 2), new Vector2(400, 50), 32, Color.white);
            if (OnSound != null) OnSound("accept");
        }

        /// <summary>Табличка облёта: слева лицо того, к кому летит камера, справа название и что сделать. gift — сколько кристаллов обещано, меньше нуля — табличка без ленты и награды. Возвращает ленту.</summary>
        Transform Notice(string face, float down, string title, string text, int gift)
        {
            const float Wide = 652, Tall = 156;
            Transform plate = Ui.Pic("hud_plate", tourText, C, new Vector2(0, -down), new Vector2(Wide, Tall), Color.white, 1.9f).transform;
            Ui.Icn(face, plate, new Vector2(0, 0.5f), new Vector2(82, 0), Ui.Framed(face) ? 146 : 112);
            Ui.Label(title, plate, C, new Vector2(76, 30), new Vector2(456, 50), title.Length > 18 ? 30 : 36, Ui.Gold);
            Ui.Label(text, plate, C, new Vector2(76, -26), new Vector2(456, 64), 25, Ui.Cream, TextAnchor.MiddleCenter, false);
            if (gift < 0) return null;
            if (gift > 0)
            {
                Transform pill = Ui.Pic("hud_pill", plate, new Vector2(1, 0), new Vector2(-92, -4), new Vector2(136, 46), Color.white, 1.6f).transform;
                Ui.Icn("crystal", pill, new Vector2(0, 0.5f), new Vector2(20, 1), 48);
                Ui.Label("+" + Ui.Num(gift), pill, C, new Vector2(18, 0), new Vector2(92, 40), 26, Color.white);
            }
            return Ui.Pic("kit_ember2", plate, new Vector2(0.5f, 1), new Vector2(76, 14), new Vector2(424, 62), Color.white, 1.9f).transform;
        }

        /// <summary>Картинка на табличке задания: портрет в рамке крупнее, простой значок мельче.</summary>
        void SetMark(string mark)
        {
            questIcon.sprite = Ui.Icon(mark);
            questIcon.rectTransform.sizeDelta = Vector2.one * (Ui.Framed(mark) ? 73 : 54);
        }

        /// <summary>Чья картинка сейчас на табличке задания: житель, который ждёт разговора, Титан у алтаря, подсказка подготовки или цель.</summary>
        string QuestMark()
        {
            if (world.GemsReady) return "titan";
            if (world.Waiting != null) return "folk_" + Story.Folk[world.Waiting.Folk].Id;
            return PrepBar ? PrepIcon() : QuestFace(world.CurrentQuest);
        }

        /// <summary>Кого показать на табличке задания: зверя или босса, пленника клетки, питомца, а у очага хозяина этого огня.</summary>
        string QuestFace(QuestDef q)
        {
            if (q == null) return "quest";
            switch (q.Kind)
            {
                case QuestKind.KillAny: return "who_rabbit";
                case QuestKind.KillId: return q.Target.StartsWith("cage_", System.StringComparison.Ordinal) ? "hero_" + q.Target.Substring(5) : FoeFace(Content.Enemy(q.Target));
                case QuestKind.LightHearth: foreach (FolkDef f in Story.Folk) if (f.Hearth.ToString() == q.Target) return "folk_" + f.Id; break;
                case QuestKind.EnterPortal: return "portal";
                case QuestKind.PetLevel: if (world.Buddy != null) return "pet_" + world.Buddy.Def.Id; break;
            }
            return "quest";
        }

        /// <summary>Нажали на табличку задания: камера показывает, куда идти, и возвращается. Время при этом стоит.</summary>
        public void ShowGoal()
        {
            V2 goal;
            if (!Free || world.Dead || !world.QuestPoint(out goal)) return;
            Click();
            if (world.InCombat) { Toast("melee", questTitle.text, Lang.T("Покажу дорогу после боя")); return; }
            Asked = true;
            Tour(true, goal);
            Notice(QuestMark(), 16, questTitle.text, questText.text, -1);
        }

        /// <summary>Игрок уже нажимал на табличку задания: учить этому больше не нужно.</summary>
        public bool Asked { get; private set; }

        /// <summary>Камера вот-вот полетит к цели: пора собирать тех, кого она там увидит.</summary>
        public bool Leaving(out V2 goal) { goal = FarGoal; return tour != null && tourGo > 0 && Far <= 0 && tourAge < tourGo; }

        void Tour(bool fly, V2 goal)
        {
            HideToast();
            Stick.Release();
            RectTransform area = Sheet("tour", out tour);
            var tap = tour.AddComponent<Button>();
            tap.targetGraphic = tour.GetComponent<Image>();
            tap.transition = Selectable.Transition.None;
            tap.onClick.AddListener(() => { if (tourAge > 0.5f && tourAge < tourBack) tourAge = tourBack; });
            tourText = Ui.Node("words", area, new Vector2(0.5f, 1), new Vector2(0, -236), new Vector2(700, 220));
            tourArrow = Ui.Icn("arrow", tour.transform, Vector2.zero, Vector2.zero, 74).rectTransform;
            tourArrow.gameObject.SetActive(false);

            FarGoal = goal;
            tourTall = 1.6f;
            foreach (var e in world.Enemies) if (fly && V2.Dist(e.Pos, goal) < 0.1f) tourTall = Models.Enemy(e.Def).Height * e.Def.Scale + 0.3f; // стрелка встаёт над полоской здоровья
            float way = fly ? V2.Dist(goal, world.Pos) : 0;
            tourAge = 0;
            tourTold = !fly;
            tourGo = fly ? 0.35f + Mathf.Clamp(way / 26f, 0.7f, 1.5f) : 0;
            tourBack = tourGo + 1.7f;
            HideWorldUi(true);
        }

        void TickTalk(float dt, float time, Camera cam)
        {
            Near = Mathf.MoveTowards(Near, talk != null ? 1 : 0, dt * 2.6f);
            if (talk != null)
            {
                talkAge += dt;
                if (talkAge > 0.25f && talkTyped < talkLine.Length)
                {
                    talkTyped = Mathf.Min(talkLine.Length, talkTyped + dt * LettersPerSecond);
                    if ((int)talkTyped / 3 > talkSaid) { talkSaid = (int)talkTyped / 3; if (OnVoice != null) OnVoice(TalkFolk); }
                }
                int shown = (int)talkTyped;
                if (talkText.text.Length != shown) talkText.text = talkLine.Substring(0, shown);
                bool ready = shown == talkLine.Length;
                if (talkNext.gameObject.activeSelf != ready) talkNext.gameObject.SetActive(ready);
                talkNext.anchoredPosition = new Vector2(-38, 34 + Mathf.Sin(time * 7) * 4);
                PlaceTalk(time);
                TalkFaceTick(dt);
            }
            if (tour == null) return;

            tourAge += dt;
            float back = Mathf.Max(0.55f, (tourGo - 0.35f) * 0.7f), end = tourBack + back;
            float go = Mathf.Clamp01((tourAge - 0.35f) / Mathf.Max(0.01f, tourGo - 0.35f)), home = Mathf.Clamp01((tourAge - tourBack) / back);
            Far = tourGo > 0 ? Smooth(go) * (1 - Smooth(home)) : 0;
            float pop = tourAge < 0.2f ? Mathf.Lerp(0.3f, 1.08f, tourAge / 0.2f) : tourAge < 0.32f ? Mathf.Lerp(1.08f, 1, (tourAge - 0.2f) / 0.12f) : 1 - Mathf.Clamp01((home - 0.55f) / 0.45f);
            tourText.localScale = Vector3.one * Mathf.Max(0.001f, pop);
            bool there = tourGo > 0 && Far > 0.985f;
            if (there && !tourTold) { tourTold = true; if (OnArrive != null) OnArrive(); }
            if (tourArrow.gameObject.activeSelf != there) tourArrow.gameObject.SetActive(there);
            if (there)
            {
                Vector3 at = cam.WorldToScreenPoint(Gfx.W(FarGoal, tourTall));
                tourArrow.anchoredPosition = new Vector2(at.x, at.y) / canvas.scaleFactor + new Vector2(0, 92 + Mathf.Abs(Mathf.Sin(time * 5)) * 18);
                tourArrow.localRotation = Quaternion.Euler(0, 0, 180);
            }
            if (tourAge < end) return;
            Object.Destroy(tour);
            tour = null;
            Far = 0;
            HideWorldUi(false);
            QuestPulse();
        }

        static float Smooth(float k) { return k * k * (3 - 2 * k); }
    }
}
