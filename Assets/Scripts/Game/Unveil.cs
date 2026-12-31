using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Лист под новой землёй. Раньше здесь было окно с картинкой, и оно закрывало саму землю.
    /// Теперь земля живёт над листом, а на нём герои, с которых спадают замки, хозяин земли с его слабостью и все, кто в ней водится.
    /// </summary>
    public partial class Hud
    {
        const float LocalsTall = 158, NewsTall = 116;

        void Unveil(List<HeroDef> heroes, List<string[]> rows)
        {
            bool land = !AtRing;
            if (!land) rows.InsertRange(0, CircleNews());
            // Два коротких известия встают рядом, иначе лист закрыл бы половину земли
            int lines = rows.Count == 2 && land ? 1 : rows.Count;
            passTall = 22 + (heroes.Count > 0 ? 214 : 0) + (land ? LocalsTall : 0) + lines * NewsTall + 118;
            passSheet = LowSheet(passCard.parent, passTall);
            passIn = 0;
            Opened = "spoils";
            Deal();
            if (OnSound != null) OnSound(land ? "luck" : "gate");
            float y = -18, at = 0.45f;
            if (heroes.Count > 0) { at = Freed(passSheet, y, heroes, at); y -= 214; }
            if (land) { at = Locals(y - LocalsTall * 0.5f, at); y -= LocalsTall; }
            if (lines < rows.Count) for (int i = 0; i < 2; i++, at += 0.25f) Appear(ShortNews(passSheet, new Vector2(i * 318 - 159, y - NewsTall * 0.5f), rows[i]), at, "pick");
            else for (int i = 0; i < rows.Count; i++, at += 0.3f, y -= NewsTall) Appear(SpoilCard(passSheet, y - NewsTall * 0.5f, rows[i]), at, "pick");
            SpoilButton(passSheet, at, Lang.T("Вперёд!"), LeavePassage);
        }

        /// <summary>Чем новый круг отличается от этого, двумя строками.</summary>
        List<string[]> CircleNews()
        {
            int next = spoilCircle - 1;
            FormDef form = Content.Form(next);
            string habit, beasts = HabitNews(next, out habit);
            return new List<string[]>
            {
                new[] { "star", Lang.T("Облик: ") + form.Name.ToLowerInvariant(), form.News },
                new[] { habit, Lang.T("Награды ×") + Ui.Num(Content.CircleReward(next) / Content.CircleReward(next - 1)), beasts }
            };
        }

        /// <summary>Хозяин земли, чем его брать, и по кружку на каждого зверя: кто он и что даёт победа.</summary>
        float Locals(float y, float at)
        {
            Vector2 left = new Vector2(0, 0.5f);
            Transform row = Ui.Pic("kit_card", passSheet, new Vector2(0.5f, 1), new Vector2(0, y), new Vector2(624, LocalsTall - 10), Color.white, 1.7f).transform;
            Appear(row, at, "pick");
            at += 0.25f;
            Enemy boss = PassHost;
            float x = 24;
            if (boss != null)
            {
                Transform face = Ui.Node("boss", row, left, new Vector2(74, 0), new Vector2(128, 128));
                Ui.Pic("circle", face, C, Vector2.zero, new Vector2(128, 128), Ui.Ink);
                Ui.Pic("circle", face, C, Vector2.zero, new Vector2(118, 118), DotRed);
                Ui.Pic("circle", face, C, Vector2.zero, new Vector2(106, 106), RimRed);
                Ui.Icn("boss_" + boss.Def.Id, face, C, new Vector2(0, 2), 116);
                Appear(face, at, "warn");
                at += 0.2f;
                string name = world.NameOf(boss);
                x = 150;
                Ui.Label(name, row, left, new Vector2(x + 150, 48), new Vector2(300, 38), Mathf.Min(27, Mathf.FloorToInt(27f * 290 / Mathf.Max(1, Ui.Wide(name, 27)))), Ui.Gold, TextAnchor.MiddleLeft);
                Ui.Label(Lang.T("Хозяин земли"), row, left, new Vector2(x + 150, 20), new Vector2(300, 28), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
                // Чем его брать. Слабости нет — тогда хотя бы чем не стоит
                var weak = new List<DamageType>();
                var tough = new List<DamageType>();
                for (int t = 0; t < 3; t++) { float k = boss.Def.Versus((DamageType)t); if (k > 1.05f) weak.Add((DamageType)t); else if (k < 0.95f) tough.Add((DamageType)t); }
                bool soft = weak.Count > 0;
                if (!soft) weak = tough;
                if (weak.Count > 0)
                {
                    Ui.Label(soft ? Lang.T("Слабость") : Lang.T("Почти не берёт"), row, left, new Vector2(502 - weak.Count * 40, 21), new Vector2(180, 30), 21, soft ? Ui.Green : Ui.Cream, TextAnchor.MiddleRight);
                    for (int i = 0; i < weak.Count; i++) Ui.Icn(Ui.TypeIcon(weak[i]), row, left, new Vector2(620 - (weak.Count - i) * 40, 21), 38);
                }
            }
            List<Enemy> all = Natives(spoilLand);
            float size = 58, step = Mathf.Min(size + 8, (606 - x) / Mathf.Max(1, all.Count));
            size = Mathf.Min(size, step - 2);
            for (int i = 0; i < all.Count; i++, at += 0.07f)
            {
                Transform chip = Ui.Node("local", row, left, new Vector2(x + size * 0.5f + step * i, -32), new Vector2(size, size));
                FaceChip(chip, size, all[i], true);
                Appear(chip, at, i % 2 == 0 ? "gem" : null);
            }
            return at + 0.1f;
        }

        /// <summary>Все, кто водится в земле, по одному от вида, в том порядке, в каком они встретятся по дороге.</summary>
        List<Enemy> Natives(int land)
        {
            var all = new List<Enemy>();
            foreach (var e in world.Enemies)
            {
                if (e.Bare || e.Tower || e.Raid || e.Def.Boss || e.Def.Static || e.Def.Rooted || e.Def.Hero != null || e.Def.Gem > 0 || e.Def.Den > 0 || e.Def.Vip > 0 || Ember.Core.Map.ZoneOf(e.Home) != land) continue;
                int same = all.FindIndex(o => o.Def == e.Def);
                if (same < 0) all.Add(e); else if (e.Home.y < all[same].Home.y) all[same] = e;
            }
            all.Sort((a, b) => a.Home.y.CompareTo(b.Home.y));
            return all;
        }

        /// <summary>Известие в полстроки.</summary>
        Transform ShortNews(Transform box, Vector2 pos, string[] news)
        {
            Vector2 left = new Vector2(0, 0.5f);
            Transform card = Ui.Pic("kit_card", box, new Vector2(0.5f, 1), pos, new Vector2(306, NewsTall - 10), Color.white, 1.9f).transform;
            Ui.Icn(news[0], card, left, new Vector2(38, 0), 60);
            // Полный заголовок в полстроки не помещается, а «открыто» и так сказано выше: хватает имени места
            string name = news[0] == "tower" ? Lang.T("Башня боссов") : news[0] == "tree" ? Lang.T("Древо душ") : news[1];
            Ui.Label(name, card, left, new Vector2(188, 36), new Vector2(228, 30), 22, Ui.Gold, TextAnchor.MiddleLeft);
            Ui.Label(news[2], card, left, new Vector2(188, -16), new Vector2(228, 76), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            return card;
        }
    }
}
