using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Советы новичку. Показываются по одному, в тот момент, когда они нужны, и каждый только один раз.
    /// Игру не останавливают и нажатиям не мешают.
    /// </summary>
    public class Guide
    {
        public enum Tip { None, Slam, Fire, Move, Hunt, Grow, Back, Quest, Weak, Chest, Squad, Hoard, Gear, Gem, Titan, Talk, Map, Mark, Shrine, Chop, Day, Board, Lead }

        const string Key = "ember.guide";
        const float Rest = 16; // секунд тишины между советами
        static readonly Vector2 Low = new Vector2(0.5f, 0);

        readonly World world;
        readonly Hud hud;
        readonly RectTransform bubble, hand, ring, knob;
        readonly Text text;
        readonly Image icon;
        int seen;
        float age, pop, moved, quiet, held;
        V2 was;
        Tip now;
        string leader; // кто вёл отряд, когда появился совет

        /// <summary>Сколько раз за игру напомнить про красный круг тому, кто из него не уходит.</summary>
        const int Lessons = 5;
        int lessons;
        bool learned, praised;

        /// <summary>Чей удар сейчас учит уворачиваться: пока отряд стоит в красном круге, уголки на земле показывают, куда из него выйти.</summary>
        public Enemy Flee
        {
            get
            {
                if (now != Tip.Slam || hud.WindowOpen || world.Dead) return null;
                foreach (var e in world.Enemies) if (e.SlamWarn > 0 && V2.Dist(e.SlamAt, world.Pos) < World.SlamRadius + World.PlayerRadius) return e;
                return null;
            }
        }

        /// <summary>Отряд ушёл из-под удара: про красный круг больше не говорим.</summary>
        public void Learned()
        {
            if (now == Tip.Slam && !learned && !praised) { praised = true; age = 0; pop = 0.16f; text.text = Lang.T("Так и уходи от сильных ударов!"); icon.sprite = Ui.Icon("speed"); }
            learned = true;
            if (New(Tip.Slam) && now != Tip.Slam) { seen |= Bit(Tip.Slam); PlayerPrefs.SetInt(Key, seen); }
        }

        /// <summary>Совет зовёт к костру: дорожка на земле должна вести туда же.</summary>
        public bool ToFire { get { return now == Tip.Fire; } }
        public Tip Now { get { return now; } }

        public Guide(World world, Hud hud, Transform canvas, Transform safe)
        {
            this.world = world;
            this.hud = hud;
            seen = PlayerPrefs.GetInt(Key, 0);
            // Кто уже играл, начало знает
            if (world.Quest > 1 || world.Circle > 0) seen |= Bit(Tip.Move) | Bit(Tip.Hunt) | Bit(Tip.Grow) | Bit(Tip.Quest);
            was = world.Pos;

            bubble = Ui.Pic("panel", safe, Low, new Vector2(0, 176), new Vector2(640, 78), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.9f), 2f).rectTransform;
            icon = Ui.Icn("play", bubble, new Vector2(0, 0.5f), new Vector2(44, 0), 54);
            text = Ui.Label("", bubble, new Vector2(0.5f, 0.5f), new Vector2(32, 0), new Vector2(540, 70), 24, Ui.Cream, TextAnchor.MiddleLeft, false);
            ring = Ui.Pic("joy", safe, Low, new Vector2(0, 350), new Vector2(190, 190), new Color(1, 1, 1, 0.6f)).rectTransform;
            knob = Ui.Pic("circle", ring, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(84, 84), new Color(1, 1, 1, 0.7f)).rectTransform;
            hand = Ui.Icn("hand", safe, Low, Vector2.zero, 104).rectTransform;
            Hide();
        }

        /// <summary>Забыть все показанные советы: игру начали заново.</summary>
        public static void Forget() { PlayerPrefs.DeleteKey(Key); }

        static int Bit(Tip t) { return 1 << (int)t; }
        bool New(Tip t) { return (seen & Bit(t)) == 0; }

        void Hide()
        {
            bubble.gameObject.SetActive(false);
            ring.gameObject.SetActive(false);
            hand.gameObject.SetActive(false);
        }

        void Done()
        {
            if (now == Tip.None) return;
            // Не ушёл из круга, значит, на следующем ударе подскажем ещё раз
            if (now != Tip.Slam || learned || ++lessons >= Lessons) seen |= Bit(now);
            PlayerPrefs.SetInt(Key, seen);
            // Первые шаги идут подряд, остальные советы дают время поиграть
            quiet = now <= Tip.Grow ? 1.6f : Rest;
            now = Tip.None;
            Hide();
        }

        /// <summary>Какой совет нужен прямо сейчас.</summary>
        Tip Pick()
        {
            if (New(Tip.Slam)) foreach (var e in world.Enemies) if (e.SlamWarn > 0 && V2.Dist(e.Pos, world.Pos) < 9) return Tip.Slam;
            if (world.InTower) return Tip.None; // наверху ни костров, ни зверей для советов
            if (New(Tip.Fire) && world.Hp < world.MaxHp * 0.45f && !world.AtFire) return Tip.Fire;
            if (quiet > 0 || hud.DuelShown || hud.Introducing) return Tip.None; // в бою с боссом нужны только срочные советы
            if (New(Tip.Move)) return Tip.Move;
            if (New(Tip.Talk) && world.Waiting != null && !world.InCombat) return Tip.Talk;
            if (New(Tip.Hunt)) return Tip.Hunt;
            if (New(Tip.Grow)) return Tip.Grow;
            if (New(Tip.Back)) foreach (var e in world.Enemies) if (!e.Alive && !e.Bare && !e.Def.Static && !e.Def.Boss && e.RevivesLeft > 0 && V2.Dist(e.Home, world.Pos) < 5) return Tip.Back;
            if (New(Tip.Quest) && world.Quest > 0) return Tip.Quest;
            if (New(Tip.Titan) && world.TitanReady && hud.Placed("titan")) return Tip.Titan;
            if (New(Tip.Gem) && !world.InCombat) foreach (var e in world.Enemies) if (e.Alive && world.HoldsGem(e) && V2.Dist(e.Pos, world.Pos) < 8) return Tip.Gem;
            if (New(Tip.Mark) && !world.InCombat && world.Quest > 0) foreach (var e in world.Enemies) if (e.Alive && e.Def.Kin != null && V2.Dist(e.Pos, world.Pos) < 7) return Tip.Mark;
            if (world.InCombat) return Tip.None;
            if (New(Tip.Shrine)) for (int i = 0; i < Content.Shrines.Length; i++) if (world.ShrineReady(i) && V2.Dist(Content.Shrines[i].Front, world.Pos) < 7.5f) return Tip.Shrine;
            if (New(Tip.Board) && world.Quest > 1) foreach (var b in world.Map.Boards) if (!world.BoardRead(b.Land) && V2.Dist(b.Front, world.Pos) < 7.5f) return Tip.Board;
            if (New(Tip.Chop) && world.Quest > 0) foreach (var e in world.Growths) if (e.Alive && V2.Dist(e.Pos, world.Pos) < 6) return Tip.Chop;
            if (New(Tip.Hoard)) foreach (var c in world.Caches) if (!c.Open && V2.Dist(c.Pos, world.Pos) < 6.5f) return Tip.Hoard;
            if (New(Tip.Gear) && world.Gear.Count > 1 && hud.Placed("gear")) return Tip.Gear;
            if (New(Tip.Chest) && world.Crystals >= Content.ChestPrice && hud.Placed("shop")) return Tip.Chest;
            if (New(Tip.Squad) && world.Copies.Count > world.Team.Count && hud.Placed("squad")) return Tip.Squad;
            if (New(Tip.Lead) && world.Team.Count > 1 && world.Kills > 0) return Tip.Lead;
            if (New(Tip.Map) && Lit > 1) return Tip.Map;
            if (New(Tip.Day) && hud.TodayShown && world.Quest > 1) return Tip.Day;
            if (New(Tip.Weak) && world.Quest > 1) foreach (var e in world.Enemies) if (e.Alive && !e.Def.Rooted && V2.Dist(e.Pos, world.Pos) < 6 && (e.Def.VsMelee != 1 || e.Def.VsRanged != 1 || e.Def.VsMagic != 1)) return Tip.Weak;
            return Tip.None;
        }

        int Lit { get { int n = 0; foreach (bool on in world.Lit) if (on) n++; return n; } }

        bool Finished()
        {
            switch (now)
            {
                case Tip.Slam: return age > 2.2f;
                case Tip.Fire: return age > 15 || world.Hp > world.MaxHp * 0.7f;
                case Tip.Move: return moved > 2.2f;
                case Tip.Hunt: return world.Kills > 0;
                case Tip.Talk: return age > 25 || world.Waiting == null;
                case Tip.Chest: return age > 14 || hud.Opened == "shop";
                case Tip.Squad: return age > 14 || hud.Opened == "squad";
                case Tip.Lead: return age > 12 || world.Team[0] != leader;
                case Tip.Grow: return age > 4.5f;
                case Tip.Hoard: return age > 12 || world.CacheProgress > 0.6f;
                case Tip.Gear: return age > 12 || hud.Opened == "gear";
                case Tip.Map: return age > 14 || hud.Opened == "map";
                case Tip.Day: return age > 12 || hud.Opened == "today";
                case Tip.Titan: return age > 20 || world.IsTitan;
                case Tip.Gem: return age > 9 || world.GemsFound > 0;
                case Tip.Mark: return age > 8;
                case Tip.Board: return age > 9 || hud.Opened == "board";
                case Tip.Chop: return age > 9 || world.Growths.Exists(e => !e.Alive && V2.Dist(e.Pos, world.Pos) < 4);
                case Tip.Shrine: return age > 8 || age > 1.5f && System.Array.Exists(world.Blessed, b => b > 0);
                case Tip.Quest: return age > 12 || hud.Asked;
                default: return age > 6;
            }
        }

        static string Words(Tip t)
        {
            switch (t)
            {
                case Tip.Slam: return Lang.T("Выйди из красного круга!");
                case Tip.Fire: return Lang.T("Здоровья мало. Оторвись от врагов, потом отдохни у костра");
                case Tip.Move: return Lang.T("Веди пальцем по экрану");
                case Tip.Hunt: return Lang.T("Подойди к зверю: Искра ударит сама");
                case Tip.Talk: return Lang.T("Подойди к жителю со знаком вопроса: у него есть дело");
                case Tip.Grow: return Lang.T("Каждая победа навсегда усиливает отряд");
                case Tip.Back: return Lang.T("Зверь ещё вернётся. На кружке видно, сколько раз за сегодня");
                case Tip.Quest: return Lang.T("Это задание. Нажми на него: камера покажет, куда идти");
                case Tip.Weak: return Lang.T("Зелёный знак у врага: такой удар сильнее. Красный: слабее");
                case Tip.Chest: return Lang.T("Кристаллов хватает на сундук с героем");
                case Tip.Squad: return Lang.T("Герой ждёт в запасе. Выбери, кто пойдёт в бой");
                case Tip.Hoard: return Lang.T("Сундук с вещью! Постой рядом, и он откроется");
                case Tip.Gear: return Lang.T("Вещь уже надета. Здесь видно, что она даёт");
                case Tip.Gem: return Lang.T("Хранитель самоцвета! Победи его: самоцвет нужен алтарю Титана");
                case Tip.Chop: return Lang.T("Это можно срубить: подойди вплотную. Сила навсегда, а добыча вырастет снова");
                case Tip.Shrine: return Lang.T("Это святыня. Подойди, и она усилит отряд на 4 минуты. Просыпается раз в день");
                case Tip.Mark: return Lang.T("Меченый зверь силён! Победишь его, и герой с портрета получит копию");
                case Tip.Day: return Lang.T("Здесь видно, сколько врагов осталось на сегодня и что можно забрать");
                case Tip.Board: return Lang.T("Доска заказов! Подойди: посёлок платит за охоту силой и кристаллами");
                case Tip.Lead: return Lang.T("Нажми на портрет: этот герой поведёт отряд");
                case Tip.Map: return Lang.T("Открой карту: между горящими очагами можно переноситься");
                case Tip.Titan: return Lang.T("Сила накоплена. Нажми и стань Титаном!");
                default: return "";
            }
        }

        static string Face(Tip t)
        {
            switch (t)
            {
                case Tip.Slam: return "skull";
                case Tip.Fire: return "fire";
                case Tip.Hunt: case Tip.Weak: return "melee";
                case Tip.Grow: return "up";
                case Tip.Back: return "moon";
                case Tip.Quest: return "quest";
                case Tip.Talk: return "ask";
                case Tip.Chest: return "chest";
                case Tip.Squad: return "squad";
                case Tip.Hoard: return "gear_hoard";
                case Tip.Gear: return "armor";
                case Tip.Gem: return "gem_0";
                case Tip.Lead: return "lead";
                case Tip.Map: return "lens";
                case Tip.Day: return "today";
                case Tip.Mark: return "paw";
                case Tip.Board: return "board";
                case Tip.Chop: return "chop";
                case Tip.Shrine: return "shrine";
                case Tip.Titan: return "titan";
                default: return "speed";
            }
        }

        public void Tick(float dt, float time)
        {
            float step = V2.Dist(world.Pos, was);
            was = world.Pos;
            if (step < 1.5f) moved += step; // перенос к очагу шагом не считается
            quiet -= dt;
            if (hud.WindowOpen || world.Dead)
            {
                if (now != Tip.None && (Finished() || now > Tip.Grow && age > 6)) Done(); // прочитали, второй раз не показываем
                if (bubble.gameObject.activeSelf) Hide();
                pop = 0; // время показа не обнуляется: иначе совет висел бы, пока игрок открывает окна
                return;
            }
            if (now != Tip.None && Finished()) Done();
            if (hud.DuelShown && now > Tip.Fire) { now = Tip.None; Hide(); } // остальные покажем после боя
            Tip want = now == Tip.None || now > Tip.Fire ? Pick() : now;
            // Срочный совет вытесняет обычный, обычный дожидается своей очереди
            if (want != Tip.None && want != now && (now == Tip.None || want <= Tip.Fire)) { now = want; age = pop = 0; leader = world.Team[0]; text.text = Words(now); icon.sprite = Ui.Icon(Face(now)); }
            // Совет о кнопке или находке подождёт конца драки: рука и табличка не должны закрывать бой
            bool wait = world.InCombat && now > Tip.Quest && now != Tip.Titan && now != Tip.Weak || hud.Brawl && (now == Tip.Grow || now == Tip.Back || now == Tip.Quest);
            if (wait && (held += dt) > 0.3f) { if (bubble.gameObject.activeSelf) Hide(); pop = 0; }
            else if (!wait) held = 0;
            hud.Advised = now != Tip.None && now != Tip.Move && !wait;
            hud.Pointed = !wait && (now == Tip.Chest || now == Tip.Day);
            if (now == Tip.None || wait && held > 0.3f) return;

            age += dt;
            pop += dt;
            // Рука у нижних кнопок занимает место, поэтому табличка поднимается над ней
            bubble.anchoredPosition = new Vector2(0, now == Tip.Gear || now == Tip.Squad || now == Tip.Lead ? 404 : 176);
            if (!bubble.gameObject.activeSelf) bubble.gameObject.SetActive(true);
            bubble.localScale = Vector3.one * (pop < 0.16f ? Mathf.Lerp(0.5f, 1.06f, pop / 0.16f) : pop < 0.26f ? Mathf.Lerp(1.06f, 1, (pop - 0.16f) * 10) : 1);

            bool ghost = now == Tip.Move && !hud.Stick.Held;
            if (ring.gameObject.activeSelf != ghost) ring.gameObject.SetActive(ghost);
            bool point = ghost || now == Tip.Chest || now == Tip.Squad || now == Tip.Gear || now == Tip.Quest || now == Tip.Titan || now == Tip.Map || now == Tip.Day || now == Tip.Lead;
            if (hand.gameObject.activeSelf != point) hand.gameObject.SetActive(point);
            if (!point) return;
            float tap = Mathf.Abs(Mathf.Sin(time * 3.4f));
            if (ghost)
            {
                // Рука водит пальцем по кругу, как будет водить игрок
                float a = age * 2.1f;
                var at = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (58 * Mathf.Clamp01(age * 2));
                knob.anchoredPosition = at;
                Put(Low, new Vector2(22, 350 - 46) + at, 0);
            }
            else if (now == Tip.Quest) Put(new Vector2(1, 1), new Vector2(-432 - tap * 12, -64), -90);
            else if (now == Tip.Map) Put(new Vector2(0, 1), new Vector2(244 + tap * 14, -98), 90);
            else if (now == Tip.Day) Put(new Vector2(0, 0.5f), new Vector2(174 + tap * 14, Hud.ShopAt), 90);
            else if (now == Tip.Chest) Put(new Vector2(1, 0.5f), new Vector2(-174 - tap * 14, Hud.ShopAt), -90);
            else if (now == Tip.Titan) Put(new Vector2(1, 0), Hud.TitanAt + new Vector2(-112 - tap * 14, 0), -90);
            else if (now == Tip.Lead) Put(new Vector2(0, 0), new Vector2(129, 172 + tap * 16), 180);
            else Put(new Vector2(1, 0), new Vector2(now == Tip.Squad ? -57 : -158, 172 + tap * 16), 180);
        }

        void Put(Vector2 anchor, Vector2 at, float turn)
        {
            hand.anchorMin = hand.anchorMax = anchor;
            hand.anchoredPosition = at;
            hand.localRotation = Quaternion.Euler(0, 0, turn);
        }
    }
}
