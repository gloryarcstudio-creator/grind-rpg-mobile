using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Победа над боссом в два шага. Сначала добыча: кристаллы, сила, души и вещь появляются по одной на листе сцены, см. Triumph.cs, а на башне в окне.
    /// Если за победой новая земля или портал, камера летит туда, см. Passage.cs, и над живой землёй выезжает лист: герои, с чьих клеток снят замок, и кто там живёт, см. Unveil.cs. Если открылось что-то другое, обычное окно «Путь открыт!».
    /// </summary>
    public partial class Hud
    {
        const float SpoilsWait = 2.5f, SpoilRow = 116, CountTime = 0.7f;

        /// <summary>Часть окна, которая появляется не сразу: at — через сколько секунд.</summary>
        class Entry { public Transform What; public float At; public string Sound; public bool Done; }
        /// <summary>Число, которое набегает от нуля.</summary>
        class Count { public Text Text; public float At, Value; public System.Func<float, string> Write; public bool Done; }
        /// <summary>Замок на портрете, который отваливается: тень под ним уходит, лицо становится ярким.</summary>
        class Lock { public Image Look, Shade, Bust; public Vector2 From; public float At; public bool Rung; }

        List<string[]> spoils;
        EnemyDef spoilsOf;
        string spoilQuest, spoilHeroes;
        Stat spoilStat;
        float spoilAmount, spoilGems, spoilsIn, spoilsAt;
        int spoilFloor, spoilSouls, spoilLand, spoilCircle;
        bool collecting, dealing;
        Transform spoilRays;
        readonly List<Entry> entries = new List<Entry>();
        readonly List<Count> counts = new List<Count>();
        readonly List<Lock> locks = new List<Lock>();

        /// <summary>Босс только что пал: баннеры этого мига копятся для окна победы.</summary>
        public bool Collecting { get { return collecting; } }

        public void BeginSpoils(EnemyDef boss)
        {
            collecting = true;
            spoilsOf = boss;
            spoils = new List<string[]>();
            spoilAmount = 0;
            spoilFloor = spoilSouls = spoilLand = spoilCircle = 0;
            spoilQuest = spoilHeroes = null;
            spoilGems = boss.Crystals;
            spoilsIn = SpoilsWait;
        }

        /// <summary>Сила с босса.</summary>
        public void SpoilStat(Stat s, float value) { spoilStat = s; spoilAmount = value; }
        /// <summary>Этаж башни и кристаллы за него, если босс пал наверху.</summary>
        public void SpoilTower(int floor, float gems) { spoilFloor = floor; spoilGems = gems; }
        public void SpoilSouls(int souls) { spoilSouls += souls; }
        /// <summary>Победа заодно закрыла задание: его кристаллы складываются с кристаллами босса.</summary>
        public void SpoilQuest(string title, float gems) { spoilQuest = title; spoilGems += gems; }
        /// <summary>Открылась земля с этим номером.</summary>
        public void SpoilLand(int land) { spoilLand = land; passBroke = false; }
        /// <summary>Сняты замки с клеток тех героев, кого держал этот босс.</summary>
        public void SpoilHeroes(string boss) { spoilHeroes = boss; }
        /// <summary>Загорелся портал в круг с этим номером, счёт с единицы.</summary>
        public void SpoilPortal(int circle) { spoilCircle = circle; passBroke = false; }

        public void EndSpoils() { collecting = false; }

        void TickSpoils(float dt)
        {
            TickEntries();
            if (win != null || spoils == null || collecting || world.Dead || !Free || toastLeft > 0) return; // в сцене победы лист открывает она сама
            spoilsIn -= dt;
            if (spoilsIn <= 0) OpenSpoils();
        }

        // ---------- Появление по одному ----------
        T Appear<T>(T what, float at, string sound = null) where T : Component
        {
            what.transform.localScale = Vector3.zero;
            entries.Add(new Entry { What = what.transform, At = at, Sound = sound });
            return what;
        }

        void TickEntries()
        {
            if (!dealing) return;
            if (Opened != "spoils") { dealing = false; spoilRays = null; entries.Clear(); counts.Clear(); locks.Clear(); return; }
            float age = Time.unscaledTime - spoilsAt;
            if (spoilRays != null) spoilRays.localRotation = Quaternion.Euler(0, 0, -age * 9);
            foreach (var e in entries)
            {
                float k = (age - e.At) / 0.26f;
                if (e.Done || k <= 0) continue;
                if (e.Sound != null && OnSound != null) OnSound(e.Sound);
                e.Sound = null;
                e.Done = k >= 1;
                // Чуть перелетает свой размер и садится на место
                e.What.localScale = Vector3.one * (e.Done ? 1 : k < 0.6f ? Mathf.Lerp(0.3f, 1.12f, k / 0.6f) : Mathf.Lerp(1.12f, 1, (k - 0.6f) / 0.4f));
            }
            foreach (var c in counts)
            {
                float k = (age - c.At) / CountTime;
                if (c.Done || k <= 0) continue;
                c.Done = k >= 1;
                float left = 1 - Mathf.Clamp01(k);
                c.Text.text = c.Write(c.Done ? c.Value : c.Value * (1 - left * left));
            }
            foreach (var l in locks) Unlock(l, age - l.At);
        }

        void Deal()
        {
            dealing = true;
            spoilsAt = Time.unscaledTime;
            entries.Clear();
            counts.Clear();
            locks.Clear();
        }

        /// <summary>Окно победы. Лучи за ним крутятся, портрет или картинка лежат на верхнем крае.</summary>
        Transform SpoilBox(string title, float height, string sound, float raysAt)
        {
            Transform box = Open(title, height, sound);
            Opened = "spoils";
            Deal();
            Image rays = Ui.Pic("rays", window.transform, C, new Vector2(0, height * 0.5f - raysAt), new Vector2(1180, 1180), new Color(1f, 0.78f, 0.3f, 0.55f));
            rays.transform.SetAsFirstSibling();
            spoilRays = rays.transform;
            return box;
        }

        void SpoilButton(Transform box, float at, string word, UnityEngine.Events.UnityAction click)
        {
            var go = Ui.Btn("onward", box, new Vector2(0.5f, 0), new Vector2(0, 60), new Vector2(380, 84), MeshKit.Hex(0x45B04F), click);
            Ui.Label(word, go.targetGraphic.transform, C, Vector2.zero, new Vector2(360, 60), 36, Color.white);
            Appear(go, at);
        }

        // ---------- Шаг первый: добыча ----------
        void OpenSpoils()
        {
            List<string[]> rows = spoils, later = new List<string[]>();
            spoils = null;
            EnemyDef boss = spoilsOf;
            bool tower = spoilFloor > 0;
            for (int i = rows.Count - 1; i >= 0; i--) if (rows[i][0] == "tower" || rows[i][0] == "tree") { later.Insert(0, rows[i]); rows.RemoveAt(i); } // новые места, а не добыча
            bool opened = spoilLand > 0 || spoilHeroes != null || spoilCircle > 0 || later.Count > 0;

            bool scene = win != null; // босс на карте: добыча лежит на листе под отрядом
            float head = scene ? WinHead : spoilQuest != null ? 306 : 270;
            Transform box;
            Vector2 top = new Vector2(0.5f, 1);
            if (scene) { box = WinBox(head + rows.Count * SpoilRow + WinFoot); Deal(); }
            else
            {
                box = SpoilBox("", head + rows.Count * SpoilRow + (tower ? 200 : 126), "win", 40);

                Transform plate = Ui.Pic("panel", box, top, new Vector2(0, -26), new Vector2(188, 188), Ui.Gold, 1.6f).transform;
                Transform inner = Ui.Pic("panel", plate, C, Vector2.zero, new Vector2(174, 174), MeshKit.Hex(0x8E2F33), 1.7f).transform;
                Ui.Icn("boss_" + boss.Id, inner, C, new Vector2(0, 2), 166);
                Appear(Ui.Icn("skull", plate, new Vector2(1, 0), new Vector2(-8, 10), 68), 0.25f, "stone");
                string title = tower ? Lang.T("Этаж ") + spoilFloor + Lang.T(" пройден!") : world.NameOf(boss) + Lang.T(" повержен!");
                Ui.Label(title, box, top, new Vector2(0, -152), new Vector2(640, 60), Mathf.Min(46, Mathf.FloorToInt(1000f / title.Length)), Ui.Gold);
                if (spoilQuest != null) Ui.Label(Lang.T("Задание выполнено: ") + spoilQuest, box, top, new Vector2(0, -194), new Vector2(620, 32), 22, Ui.Cream);
            }

            // Кристаллы, сила и души набегают от нуля
            int chips = 1 + (spoilAmount > 0 ? 1 : 0) + (spoilSouls > 0 ? 1 : 0), n = 0;
            float wide = chips == 3 ? 200 : 290, y = -head + 38;
            Stat stat = spoilStat;
            Prize(box, n++, chips, wide, y, "crystal", spoilGems, v => "+" + Ui.Num(Mathf.Round(v)), MeshKit.Hex(0x7DEBEE));
            if (spoilAmount > 0) Prize(box, n++, chips, wide, y, Ui.StatIcon(stat), spoilAmount, v => Ui.Amount(stat, v), Ui.Green);
            if (spoilSouls > 0) Prize(box, n++, chips, wide, y, "soul", spoilSouls, v => "+" + Mathf.RoundToInt(v), MeshKit.Hex(0x9CF6FF));

            float at = 0.45f + chips * 0.16f;
            for (int i = 0; i < rows.Count; i++, at += 0.32f) Appear(SpoilCard(box, -head - (i + 0.5f) * SpoilRow, rows[i]), at, "pick");
            if (tower) { NextStep(box); return; }
            UnityEngine.Events.UnityAction next = null;
            if (spoilLand > 0 || spoilCircle > 0) next = () => BeginPassage(later); else if (opened) next = () => OpenPath(later);
            UnityEngine.Events.UnityAction take = () => { Click(); if (scene) LeaveTriumph(next); else if (next != null) next(); else Close(); };
            winPress = scene ? take : null;
            SpoilButton(box, at, opened ? Lang.T("Дальше") : Lang.T("Забрать"), take);
        }

        void Prize(Transform box, int i, int all, float wide, float y, string icon, float value, System.Func<float, string> write, Color color)
        {
            float at = 0.4f + i * 0.16f;
            Transform chip = Ui.Pic("kit_well", box, new Vector2(0.5f, 1), new Vector2((i - (all - 1) * 0.5f) * (wide + 8), y), new Vector2(wide, 64), Color.white, 2f).transform;
            Ui.Icn(icon, chip, new Vector2(0, 0.5f), new Vector2(wide > 250 ? 54 : 36, 0), wide > 250 ? 54 : 48);
            Text text = Ui.Label(write(0), chip, C, new Vector2(wide > 250 ? 28 : 24, 0), new Vector2(wide - 60, 50), wide > 250 ? 34 : 29, color);
            counts.Add(new Count { Text = text, At = at + 0.1f, Value = value, Write = write });
            Appear(chip, at, "gem");
        }

        /// <summary>Крупная строка: рисунок на цвете редкости, имя и что это даёт.</summary>
        Transform SpoilCard(Transform box, float y, string[] news)
        {
            Vector2 left = new Vector2(0, 0.5f);
            Transform row = Ui.Pic("kit_card", box, new Vector2(0.5f, 1), new Vector2(0, y), new Vector2(624, SpoilRow - 10), Color.white, 1.9f).transform;
            bool thing = news[0].StartsWith("gear_"), pet = news[0].StartsWith("pet_");
            if (thing || pet) Ui.Pic(Ui.Cell(thing ? (int)Content.GearItem(news[0].Substring(5)).Rarity : 1), row, left, new Vector2(58, 0), new Vector2(96, 96), Color.white, 1.35f);
            Ui.Icn(news[0], row, left, new Vector2(58, 0), thing || pet ? 80 : 78);
            Ui.Label(news[1], row, left, new Vector2(366, 25), new Vector2(500, 38), Mathf.Min(28, Mathf.FloorToInt(500 / (news[1].Length * 0.62f))), Ui.Gold, TextAnchor.MiddleLeft);
            Ui.Tiny(Ui.Label(news[2], row, left, new Vector2(366, -18), new Vector2(500, 52), 21, Ui.Cream, TextAnchor.MiddleLeft, false), news[2].Length > 82 ? 18 : 21);
            return row;
        }

        // ---------- Шаг второй: что открылось ----------
        void OpenPath(List<string[]> rows)
        {
            var heroes = new List<HeroDef>();
            if (spoilHeroes != null) foreach (var h in Content.Heroes) if (h.Boss == spoilHeroes) heroes.Add(h);
            if (pass != null) { Unveil(heroes, rows); return; }
            float y = -88;
            Transform box = SpoilBox(Lang.T("Путь открыт!"), 88 + (heroes.Count > 0 ? 218 : 0) + rows.Count * SpoilRow + 126, "gate", 60);
            Vector2 top = new Vector2(0.5f, 1);
            float at = 0.15f;
            if (heroes.Count > 0)
            {
                at = Freed(box, y, heroes, at);
                y -= 218;
            }
            for (int i = 0; i < rows.Count; i++, at += 0.32f, y -= SpoilRow) Appear(SpoilCard(box, y - SpoilRow * 0.5f, rows[i]), at, "pick");
            SpoilButton(box, at, Lang.T("Вперёд!"), () => { Click(); Close(); });
        }

        /// <summary>Герои, с чьих клеток снят замок. Возвращает, когда показывать следующее.</summary>
        float Freed(Transform box, float y, List<HeroDef> heroes, float at)
        {
            Ui.Label(heroes.Count > 1 ? Lang.T("Новые герои: замки с клеток сняты") : Lang.T("Новый герой: замок с клетки снят"), box, new Vector2(0.5f, 1), new Vector2(0, y - 14), new Vector2(620, 34), 24, Ui.Cream);
            float w = heroes.Count > 1 ? 306 : 440;
            bool bust = heroes.TrueForAll(Painted);
            for (int i = 0; i < heroes.Count; i++, at += 0.35f) Appear(HeroNews(box, new Vector2((i - (heroes.Count - 1) * 0.5f) * (w + 12), y - 120), w, heroes[i], at + 0.7f, bust), at, "hero");
            return at;
        }

        /// <summary>t — секунды с того мига, как замок лопнул. До него он вздрагивает.</summary>
        void Unlock(Lock l, float t)
        {
            if (l.Bust != null && t < 0) l.Bust.color = new Color(0.30f, 0.32f, 0.46f, 1);
            if (t < -0.25f) return;
            if (t >= 0 && !l.Rung) { l.Rung = true; if (OnSound != null) OnSound("clink"); }
            float fall = Mathf.Clamp01(t / 0.5f);
            l.Look.rectTransform.anchoredPosition = l.From + new Vector2(fall * 26, 40 * fall - 190 * fall * fall);
            l.Look.rectTransform.localRotation = Quaternion.Euler(0, 0, t < 0 ? Mathf.Sin(t * 60) * 12 : -70 * fall);
            l.Look.color = new Color(1, 1, 1, 1 - fall * fall);
            float dark = 1 - Mathf.Clamp01(t / 0.25f);
            if (l.Bust != null) l.Bust.color = new Color(1 - 0.70f * dark, 1 - 0.68f * dark, 1 - 0.54f * dark, 1);
            else l.Shade.color = new Color(0.04f, 0.06f, 0.1f, 0.62f * dark);
        }

        /// <summary>Портрет, имя, кто он и в какой земле стоит его клетка. free — когда с портрета спадёт замок.</summary>
        Transform HeroNews(Transform box, Vector2 pos, float wide, HeroDef h, float free, bool bust)
        {
            Vector2 left = new Vector2(0, 0.5f);
            Color tone = Ui.RarityColor(h.Rarity);
            Transform card = Ui.Pic("kit_card", box, new Vector2(0.5f, 1), pos, new Vector2(wide, 160), Color.white, 1.7f).transform;
            Image shade = null, face = null;
            if (bust)
            {
                // Герой по пояс стоит в карточке и чуть выглядывает из неё сверху
                Ui.Pic("glow", card, left, new Vector2(60, 4), new Vector2(184, 170), new Color(tone.r, tone.g, tone.b, 0.75f));
                face = Ui.Icn("bust_" + h.Id, card, left, new Vector2(58, 4), 164);
            }
            else
            {
                Ui.Icn("hero_" + h.Id, card, left, new Vector2(64, 0), 118);
                shade = Ui.Pic("panel", card, left, new Vector2(64, 0), new Vector2(116, 116), new Color(0.04f, 0.06f, 0.1f, 0.62f), 1.8f);
            }
            locks.Add(new Lock { Look = Ui.Icn("lock", card, left, new Vector2(60, -10), 74), Shade = shade, Bust = face, From = new Vector2(60, -10), At = free });
            const float from = 130, sign = 27;
            bool slim = wide < 400; // двое в ряд: вид оружия показывает один значок рядом с именем
            float room = wide - from - 6, x = from + room * 0.5f;
            float spare = slim ? room - 36 : room; // справа от имени стоит значок
            Ui.Label(h.Name, card, left, new Vector2(x, slim ? 47 : 54), new Vector2(room, 40), Mathf.Min(31, Mathf.FloorToInt(31 * spare / Ui.Wide(h.Name, 31))), Ui.Gold, TextAnchor.MiddleLeft);
            Ui.Label(RarityName(h.Rarity), card, left, new Vector2(x, slim ? 15 : 23), new Vector2(room, 28), 21, tone, TextAnchor.MiddleLeft);
            Ui.Icn(Ui.TypeIcon(h.Type), card, left, slim ? new Vector2(wide - 28, 48) : new Vector2(from + 11, -7), slim ? 32 : 26);
            if (!slim) Ui.Label(KindName(h.Type), card, left, new Vector2(x + sign * 0.5f, -7), new Vector2(room - sign, 28), 21, Color.white, TextAnchor.MiddleLeft);
            Enemy cage = world.Enemies.Find(e => e.Def.Static && e.Def.Hero == h.Id);
            if (cage != null)
            {
                float low = slim ? -32 : -42;
                Ui.Icn("cage", card, left, new Vector2(from + 9, low), 26);
                Ui.Label(Story.Lands[Ember.Core.Map.ZoneOf(cage.Home)], card, left, new Vector2(x + sign * 0.5f, low), new Vector2(room - sign, 54), 21, Ui.Cream, TextAnchor.MiddleLeft, false);
            }
            return card;
        }
    }
}
