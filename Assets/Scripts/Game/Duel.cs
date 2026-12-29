using Ember.Core;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Бой с боссом: выход босса, крупная полоса здоровья наверху и слова о приёме, который он готовит.</summary>
    public partial class Hud
    {
        const float EnterTurn = 38, DuelWidth = 516, DuelBar = 380, CueLasts = 1.9f, CueRead = 0.8f, MeetGo = 0.85f, MeetHold = 2.9f, MeetBack = 0.6f;

        RectTransform duel, duelFill, duelTrail, duelNotch, cue;
        RectTransform[] aside; // задание, кристаллы и сила: на время боя уступают место полосе
        Vector2[] asideAt;
        Text duelName, duelHp, duelState, cueTitle, cueText;
        Image duelFace, duelPlate, duelFillLook, duelStateBack;
        readonly Image[] duelVersus = new Image[3], duelMark = new Image[3];
        Enemy duelOf;
        Aspect duelForm;
        float duelIn, duelTrailAt = 1, duelHit, duelLast = 1, cueAge = 99;

        GameObject meet;
        RectTransform meetTop, meetLow, meetCard;
        CanvasGroup meetLook;
        float meetAge;
        bool meetRoared;
        Enemy meetOf;

        /// <summary>Камера ближе к боссу, пока он выходит (0..1).</summary>
        public float Zoom { get { return meet != null ? Far : 0; } }
        /// <summary>Кто сейчас выходит на сцену, или null. Камера стоит низко и смотрит ему в лицо.</summary>
        public Enemy Entering { get { return meet != null ? meetOf : null; } }
        /// <summary>Как далеко зашёл показ: 0 — камера только полетела, 1 — пора назад. По нему она медленно наезжает и обходит босса.</summary>
        public float EnterAt { get { return Mathf.Clamp01(meetAge / (MeetGo + MeetHold)); } }
        /// <summary>С какой стороны стоит отряд, если смотреть на босса: туда же повёрнута камера, градусы.</summary>
        public float EnterSide { get; private set; }
        /// <summary>Босс вышел, пора рычать.</summary>
        public UnityAction<Enemy> OnMeet;
        /// <summary>Полоса босса на экране.</summary>
        public bool DuelShown { get { return duelIn > 0; } }

        void BuildDuel(params RectTransform[] makeRoom)
        {
            aside = makeRoom;
            asideAt = new Vector2[aside.Length];
            for (int i = 0; i < aside.Length; i++) asideAt[i] = aside[i].anchoredPosition;

            var left = new Vector2(0, 0.5f);
            duel = Ui.Node("duel", safe, new Vector2(1, 1), Vector2.zero, new Vector2(DuelWidth, 132));
            Ui.Pic("panel", duel, C, new Vector2(0, 0), new Vector2(DuelWidth, 128), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.82f), 1.7f);
            duelPlate = Ui.Pic("panel", duel, left, new Vector2(60, 0), new Vector2(108, 112), MeshKit.Hex(0x8E2F33), 1.9f);
            duelFace = Ui.Icn("skull", duelPlate.transform, C, new Vector2(0, 1), 104);
            duelName = Ui.Label("", duel, left, new Vector2(262, 38), new Vector2(280, 40), 29, Color.white, TextAnchor.MiddleLeft);
            const float bar = 122;
            Ui.Pic("panel", duel, left, new Vector2(bar + DuelBar * 0.5f, -1), new Vector2(DuelBar + 8, 38), MeshKit.Hex(0x0F151D), 3f);
            duelTrail = Strip(new Vector2(bar, -1), Color.white);
            duelFill = Strip(new Vector2(bar, -1), Ui.Red);
            duelFillLook = duelFill.GetComponent<Image>();
            // Отметка, на которой босс придёт в ярость
            duelNotch = Ui.Pic("panel", duel, left, new Vector2(bar, -1), new Vector2(4, 38), new Color(1, 1, 1, 0.75f), 20f).rectTransform;
            Ui.Icn("fire", duelNotch, new Vector2(0.5f, 0), new Vector2(0, -3), 27);
            duelHp = Ui.Label("", duel, left, new Vector2(bar + DuelBar * 0.5f, 0), new Vector2(DuelBar, 34), 22, Color.white);
            duelStateBack = Ui.Pic("panel", duel, left, new Vector2(bar + DuelBar * 0.5f, -41), new Vector2(DuelBar, 32), Ui.Ember, 3f);
            duelState = Ui.Label("", duelStateBack.transform, C, Vector2.zero, new Vector2(DuelBar, 30), 20, Color.white);
            for (int i = 0; i < duelVersus.Length; i++)
            {
                duelVersus[i] = Ui.Icn("melee", duel, new Vector2(1, 0.5f), new Vector2(-30 - i * 48, 38), 40);
                duelMark[i] = Ui.Icn("strong", duelVersus[i].transform, new Vector2(1, 0), new Vector2(-4, 6), 23);
            }
            duel.gameObject.SetActive(false);

            // Приём, который босс готовит прямо сейчас
            cue = Ui.Node("cue", safe, new Vector2(0.5f, 1), new Vector2(0, -330), new Vector2(720, 130));
            cueTitle = Ui.Label("", cue, C, new Vector2(0, 28), new Vector2(720, 76), 58, Ui.Red);
            Image under = Ui.Pic("panel", cue, C, new Vector2(0, -30), new Vector2(580, 46), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.84f), 2.4f);
            cueText = Ui.Label("", under.transform, C, Vector2.zero, new Vector2(580, 40), 24, Ui.Cream);
            cue.gameObject.SetActive(false);
        }

        RectTransform Strip(Vector2 at, Color color)
        {
            RectTransform r = Ui.Pic("panel", duel, new Vector2(0, 0.5f), at, new Vector2(DuelBar, 30), color, 3.8f).rectTransform;
            r.pivot = new Vector2(0, 0.5f);
            return r;
        }

        void FillDuel(Enemy e)
        {
            duelOf = e;
            duelTrailAt = duelLast = e.Hp / e.MaxHp;
            duelName.text = world.NameOf(e);
            duelName.fontSize = Mathf.Min(29, Mathf.FloorToInt(29f * 270 / Mathf.Max(1, Ui.Wide(duelName.text, 29)))); // «Багровый Хозяин Стужи» длиннее обычного
            duelForm = Aspect.Of(world.FormOf(e));
            duelFace.sprite = Ui.Icon("boss_" + e.Def.Id);
            duelNotch.anchoredPosition = new Vector2(122 + DuelBar * e.Def.FuryAt, -1);
            int n = 0;
            for (int t = 0; t < 3; t++)
            {
                float k = e.Def.Versus((DamageType)t);
                if (Mathf.Approximately(k, 1f)) continue;
                duelVersus[n].sprite = Ui.Icon(Ui.TypeIcon((DamageType)t));
                duelMark[n].sprite = Ui.Icon(Ui.EdgeIcon(k));
                duelVersus[n++].gameObject.SetActive(true);
            }
            for (; n < 3; n++) duelVersus[n].gameObject.SetActive(false);
        }

        /// <summary>Что босс делает сейчас, словами. null — просто дерётся.</summary>
        static string DuelState(Enemy e, out Color color)
        {
            color = MeshKit.Hex(0xC23A2E);
            if (!e.Alive) { color = Ui.Grey; return Lang.T("Повержен"); }
            if (e.Stun > 0) { color = MeshKit.Hex(0xD9912B); return Lang.T("Оглушён: урон ×") + Ui.Num(Content.StunHurt); }
            if (e.Roar > 0) return Lang.T("Впадает в ярость!");
            if (e.Act == BossMove.Rush) return Lang.T("Рывок");
            if (e.Act == BossMove.Cracks) return Lang.T("Трещины");
            if (e.Act == BossMove.Ring) return Lang.T("Ледяное кольцо");
            if (e.Act == BossMove.Burrow) return e.Step >= 3 ? Lang.T("Удар снизу") : Lang.T("Под песком");
            if (e.Act == BossMove.Grasp) return Lang.T("Руки мертвецов");
            if (e.Act == BossMove.Raise) return e.Under ? Lang.T("Исчез") : Lang.T("Поднимает мёртвых");
            if (e.Act >= BossMove.Shards) return Content.FormOf(e.Act).Trick;
            if (e.Rain > 0) return Lang.T("Огненный дождь");
            if (e.Breath > 0) return Lang.T("Огненное дыхание");
            if (e.SlamWarn > 0) return Lang.T("Удар по земле");
            color = MeshKit.Hex(0x8A2A30);
            return e.Enraged ? Lang.T("В ярости") : null;
        }

        void TickDuel(float dt, float time)
        {
            Enemy now = world.Dead ? null : world.Duel;
            if (now != null && now != duelOf) { if (duelIn <= 0 || duelOf == null || !duelOf.Alive) FillDuel(now); else now = null; }
            bool fell = duelOf != null && !duelOf.Alive && duelIn > 0 && !world.Dead;
            duelHit = Mathf.MoveTowards(duelHit, 0, dt * 6);
            // Пустая полоса ещё миг видна: победу успевают разглядеть
            float want = now != null ? 1 : 0;
            duelIn = Mathf.MoveTowards(duelIn, want, dt * (want > 0 ? 3.2f : fell ? 0.55f : 3.2f));
            bool on = duelIn > 0;
            if (duel.gameObject.activeSelf != on) duel.gameObject.SetActive(on);
            float shown = fell ? Smooth(Mathf.Clamp01(duelIn * 4)) : Smooth(duelIn);
            for (int i = 0; i < aside.Length; i++) aside[i].anchoredPosition = asideAt[i] + new Vector2(0, shown * 230);
            TickCue(dt);
            if (!on) { duelOf = null; return; }

            duel.anchoredPosition = new Vector2(-14 - DuelWidth * 0.5f + Mathf.Sin(time * 90) * 5 * duelHit * duelHit, -80 + (1 - shown) * 190);
            Enemy e = duelOf;
            float k = e.Alive ? Mathf.Clamp01(e.Hp / e.MaxHp) : 0;
            if (k < duelLast - 0.0001f) duelHit = Mathf.Min(1, duelHit + 0.25f + (duelLast - k) * 6);
            duelLast = k;
            duelTrailAt = k > duelTrailAt ? k : Mathf.MoveTowards(duelTrailAt, k, dt * 0.22f + (duelTrailAt - k) * dt * 1.4f);
            duelFill.gameObject.SetActive(k > 0.012f);
            duelFill.sizeDelta = new Vector2(DuelBar * k, 30);
            duelTrail.gameObject.SetActive(duelTrailAt > 0.012f);
            duelTrail.sizeDelta = new Vector2(DuelBar * duelTrailAt, 30);
            string hp = Ui.Num(Mathf.Ceil(e.Alive ? e.Hp : 0)) + " / " + Ui.Num(e.MaxHp);
            if (duelHp.text != hp) duelHp.text = hp;
            if (duelNotch.gameObject.activeSelf == e.Enraged) duelNotch.gameObject.SetActive(!e.Enraged);
            float beat = 0.5f + 0.5f * Mathf.Sin(time * 8);
            duelFillLook.color = e.Stun > 0 ? Ui.Gold : e.Enraged ? new Color(1f, 0.28f + 0.22f * beat, 0.12f, 1) : MeshKit.Hex(0xE8424F);
            duelPlate.color = e.Enraged && e.Alive ? new Color(0.78f + 0.2f * beat, 0.2f, 0.12f, 1) : duelForm != null ? duelForm.Deep : MeshKit.Hex(0x8E2F33);
            duelFace.color = e.Alive ? Color.white : new Color(0.45f, 0.48f, 0.55f, 1);
            duelPlate.transform.localScale = Vector3.one * (1 + 0.08f * duelHit);

            Color tint;
            string state = DuelState(e, out tint);
            // Слуги принимают на себе часть ран, поэтому важнее сказать о них, чем о ярости
            if (world.Shielded(e) && e.Stun <= 0 && e.Act == BossMove.None && e.SlamWarn <= 0) { state = Lang.T("Прикрыт: мертвецов ") + world.ThrallsLeft; tint = MeshKit.Hex(0x2E7A50); }
            if (duelStateBack.gameObject.activeSelf != (state != null)) duelStateBack.gameObject.SetActive(state != null);
            if (state == null) return;
            if (duelState.text != state) duelState.text = state;
            duelStateBack.color = tint;
        }

        /// <summary>Крупные слова о приёме: что это и куда бежать.</summary>
        public void Cue(string head, string text) { Cue(head, text, Ui.Red, 0); }

        /// <summary>wait — сколько слова ждут, пока экран залит светом.</summary>
        public void Cue(string head, string text, Color color, float wait)
        {
            HideToast();
            HideTitle();
            cueAge = -wait;
            cueTitle.text = head;
            cueTitle.color = color;
            cueText.text = text;
            if (text != null) cueText.fontSize = Mathf.Min(24, Mathf.FloorToInt(1000f / text.Length)); // длинное мельче, чтобы осталось в одной строке
            cueText.transform.parent.gameObject.SetActive(text != null);
            cue.gameObject.SetActive(true);
        }

        void TickCue(float dt)
        {
            if (!cue.gameObject.activeSelf) return;
            cueAge += dt;
            if (cueAge > CueLasts || world.Dead || duelOf != null && !duelOf.Alive) { cue.gameObject.SetActive(false); return; }
            if (cueAge < 0) { cue.localScale = Vector3.one * 0.01f; return; }
            float k = Mathf.Clamp01(cueAge / 0.16f), end = Mathf.Clamp01((CueLasts - cueAge) / 0.2f);
            float big = Mathf.Lerp(1.7f, 1, k * k);
            cue.localScale = Vector3.one * Mathf.Max(0.01f, big * end);
            cueText.transform.parent.localScale = Vector3.one * Mathf.Min(1, 1.12f / big); // слова влетают крупными, а табличка под ними не шире экрана
        }

        // ---------- Выход босса ----------
        /// <summary>Первая встреча: камера летит к боссу, он рычит, внизу его имя и слабость. Мир в это время стоит.</summary>
        public void Meet(Enemy e)
        {
            HideToast();
            HideTitle();
            Stick.Release();
            meetAge = 0;
            meetOf = e;
            meetRoared = false;
            FarGoal = e.Pos;
            V2 way = e.Pos - world.Pos; // отряд остаётся на переднем плане, спиной к камере
            EnterSide = Mathf.Clamp(Mathf.Atan2(way.x, way.y) * Mathf.Rad2Deg, -EnterTurn, EnterTurn);
            RectTransform area = Sheet("meet", out meet);
            var tap = meet.AddComponent<Button>();
            tap.targetGraphic = meet.GetComponent<Image>();
            tap.transition = Selectable.Transition.None;
            tap.onClick.AddListener(() => { if (meetAge > 0.8f && meetAge < MeetGo + MeetHold) meetAge = MeetGo + MeetHold; });
            meetTop = Curtain(meet, 1);
            meetLow = Curtain(meet, 0);

            meetCard = Ui.Node("card", area, new Vector2(0.5f, 0), new Vector2(0, 262), new Vector2(720, 260));
            meetLook = meetCard.gameObject.AddComponent<CanvasGroup>();
            Ui.Pic("glow", meetCard, C, new Vector2(0, -30), new Vector2(1250, 560), new Color(0.03f, 0.04f, 0.07f, 0.9f)); // за словами спина ведущего, без тени их не прочесть
            string name = world.NameOf(e);
            FormDef form = world.FormOf(e);
            if (form != null) meetCard.anchoredPosition = new Vector2(0, 300);
            Ui.Label(name.ToUpperInvariant(), meetCard, C, new Vector2(0, 66), new Vector2(720, 90), Mathf.Min(74, Mathf.FloorToInt(960f / name.Length)), form == null ? Color.white : Aspect.Of(form).Pale);
            Ui.Pic("panel", meetCard, C, new Vector2(0, 17), new Vector2(420, 5), Ui.Red, 20f);
            Ui.Label(Story.BossTitle(e.Def.Id), meetCard, C, new Vector2(0, -14), new Vector2(700, 44), 30, Ui.Gold);
            // Чем бить и чем не стоит
            int n = 0;
            for (int t = 0; t < 3; t++) if (!Mathf.Approximately(e.Def.Versus((DamageType)t), 1f)) n++;
            float x = -(n - 1) * 128;
            for (int t = 0; t < 3; t++)
            {
                float k = e.Def.Versus((DamageType)t);
                if (Mathf.Approximately(k, 1f)) continue;
                Transform chip = Ui.Pic("panel", meetCard, C, new Vector2(x, -72), new Vector2(244, 54), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.9f), 2.2f).transform;
                Ui.Icn(Ui.TypeIcon((DamageType)t), chip, new Vector2(0, 0.5f), new Vector2(34, 0), 44);
                Ui.Label(k > 1 ? Lang.T("Слабость") : Lang.T("Не берёт"), chip, C, new Vector2(26, 0), new Vector2(180, 44), 25, k > 1 ? Ui.Green : Ui.Cream);
                x += 256;
            }
            if (form != null)
            {
                // Чем этот облик отличается от знакомого босса
                string news = form.News;
                Ui.Label(news, Ui.Pic("panel", meetCard, C, new Vector2(0, -136), new Vector2(Ui.Wide(news, 25) + 56, 50), Aspect.Of(form).Deep, 2.3f).transform, C, Vector2.zero, new Vector2(660, 44), 25, Color.white);
            }
            HideWorldUi(true);
        }

        static RectTransform Curtain(GameObject sheet, float side)
        {
            Image bar = Ui.Pic("panel", sheet.transform, new Vector2(0.5f, side), Vector2.zero, new Vector2(4000, 340), new Color(0.03f, 0.04f, 0.07f, 1));
            bar.sprite = null;
            bar.type = Image.Type.Simple;
            return bar.rectTransform;
        }

        void TickMeet(float dt)
        {
            if (meet == null) return;
            meetAge += dt;
            float back = Mathf.Clamp01((meetAge - MeetGo - MeetHold) / MeetBack), go = Mathf.Clamp01(meetAge / MeetGo);
            Far = Smooth(go) * (1 - Smooth(back));
            float shut = Smooth(Mathf.Clamp01(meetAge / 0.3f)) * (1 - Smooth(back));
            meetTop.anchoredPosition = new Vector2(0, 170 - 120 * shut);
            meetLow.anchoredPosition = new Vector2(0, -170 + 120 * shut);
            float k = Mathf.Clamp01((meetAge - MeetGo - 0.25f) / 0.22f);
            meetLook.alpha = k * (1 - Mathf.Clamp01(back * 2));
            meetCard.localScale = Vector3.one * Mathf.Lerp(1.5f, 1, Smooth(k));
            if (!meetRoared && meetAge > MeetGo - 0.2f) { meetRoared = true; if (OnMeet != null) OnMeet(meetOf); }
            if (back < 1) return;
            Object.Destroy(meet);
            meet = null;
            Far = 0;
            HideWorldUi(false);
        }
    }
}
