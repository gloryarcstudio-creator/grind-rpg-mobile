using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Подготовка к сильному врагу в табличке задания: что сделать сейчас и насколько отряд готов к бою.</summary>
    public sealed partial class Hud
    {
        const float PrepWide = 272, PrepRoom = 274, QuestTall = 100, PrepTall = 114;

        RectTransform prepFill;
        GameObject prepBar;
        Image prepLook;
        Text prepText, prepNote;
        StepDef prepStep;
        int prepCount;
        bool prepOn, prepReady;
        float prepAt, prepRest;

        void BuildPrep()
        {
            var back = Ui.Pic("kit_well", questBox, new Vector2(0, 0), new Vector2(212, 21), new Vector2(PrepWide, 24), Color.white, 3.4f);
            prepBar = back.gameObject;
            prepLook = Ui.Pic("panel", back.transform, new Vector2(0, 0.5f), Vector2.zero, new Vector2(18, 18), Color.white, 3.8f);
            prepFill = prepLook.rectTransform;
            prepText = Ui.Label("", back.transform, C, new Vector2(0, 0), new Vector2(PrepWide, 24), 17, Color.white);
            prepNote = Ui.Label("", questBox, new Vector2(1, 1), new Vector2(-46, -24), new Vector2(72, 30), 21, Color.white, TextAnchor.MiddleRight);
            prepBar.SetActive(false);
        }

        /// <summary>Полоска нужна, когда отряд готовится, а не идёт на разговор или к алтарю.</summary>
        bool PrepShown { get { return world.Preparing && world.Waiting == null && !world.GemsReady; } }

        /// <summary>Отряд готов: полная зелёная полоска стоит ещё три секунды и уступает место словам задания.</summary>
        bool PrepBar { get { return PrepShown && (world.Ready < 1 || prepOn && prepRest < 3); } }

        string PrepIcon()
        {
            StepDef s = world.Errand;
            if (s == null) return QuestFace(world.CurrentQuest);
            switch (s.Kind)
            {
                case StepKind.Rout: return "den";
                case StepKind.Shrine: return Sights.Sign(int.Parse(s.Target));
                case StepKind.Boon: return "tree";
                case StepKind.Mark: return "paw";
                case StepKind.Floor: return "tower";
            }
            if (s.Target == null) return "melee";
            EnemyDef d = Content.Enemy(s.Target);
            return d.Rooted ? "chop" : Ui.StatIcon(d.Stat);
        }

        void RefreshPrep(QuestDef q)
        {
            prepOn = PrepBar;
            prepStep = world.Errand;
            prepCount = world.ErrandCount;
            prepReady = world.Ready >= 1;
            if (prepBar.activeSelf != prepOn)
            {
                prepBar.SetActive(prepOn);
                float tall = prepOn ? PrepTall : QuestTall;
                questBox.sizeDelta = new Vector2(questBox.sizeDelta.x, tall);
                questBox.anchoredPosition = new Vector2(questBox.anchoredPosition.x, -14 - (tall - (prepOn ? 8 : 0)) * 0.5f);
                prepAt = world.Ready;
            }
            Lines(false);
            if (!prepOn) { prepNote.text = ""; return; }
            SetMark(QuestMark());
            questText.text = world.Errand != null ? world.Errand.Text : q.Text;
            int need = world.Errand != null ? world.Errand.Count : q.Count;
            string count = need > 1 ? (world.Errand != null ? world.ErrandCount : world.QuestCount) + "/" + need : "";
            bool two = questText.text.Length * 13.2f > PrepRoom;
            Lines(two);
            if (two && count != "") questText.text += "  " + count;
            prepNote.text = two ? "" : count;
        }

        /// <summary>Полоска оставляет словам мало места. Когда шаг длиннее строки, имя задания уступает ему свою: что делать, важнее.</summary>
        void Lines(bool two)
        {
            questTitle.gameObject.SetActive(!two);
            questText.rectTransform.anchoredPosition = new Vector2(217, two ? -40 : prepOn ? -54 : -66);
        }

        void TickPrep(float dt)
        {
            prepRest = world.Ready < 1 ? 0 : prepRest + dt;
            if (PrepBar != prepOn || world.Errand != prepStep || world.ErrandCount != prepCount || prepOn && prepReady != world.Ready >= 1) Refresh();
            if (!prepOn) return;
            prepAt = Mathf.MoveTowards(prepAt, world.Ready, dt * 0.25f);
            float wide = Mathf.Max(18, (PrepWide - 6) * prepAt);
            prepFill.sizeDelta = new Vector2(wide, 18);
            prepFill.anchoredPosition = new Vector2(3 + wide * 0.5f, 0);
            prepLook.color = prepReady ? MeshKit.Hex(0x3C9A48) : prepAt > 0.7f ? MeshKit.Hex(0x8A8A2E) : prepAt > 0.4f ? MeshKit.Hex(0xC07A22) : MeshKit.Hex(0xB23A33);
            prepText.text = prepReady ? Lang.T("Отряд готов к бою") : Lang.T("Готовность ") + PrepPercent + "%";
        }

        int PrepPercent { get { return Mathf.Clamp(Mathf.FloorToInt(world.Ready * 100), 1, 99); } }
    }
}
