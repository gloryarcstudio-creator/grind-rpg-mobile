using System;
using System.Collections.Generic;

namespace Ember.Core
{
    /// <summary>Место на карте вместе с тем, кто его держит: чем бьют враги, что их берёт и что почти не берёт.</summary>
    public class Place
    {
        public PlaceDef Def;
        public readonly List<DamageType> Weapons = new List<DamageType>(), Weak = new List<DamageType>(), Tough = new List<DamageType>();

        /// <summary>Слабостью считается удар, который в среднем по месту заметно сильнее обычного.</summary>
        public static Place Of(PlaceDef def, List<SpawnDef> spawns)
        {
            var place = new Place { Def = def };
            var hits = new int[3];
            var versus = new float[3];
            int n = 0;
            foreach (var s in spawns)
            {
                if (s.Def.Damage <= 0 || s.Def.Vip > 0 || s.Def.Gem > 0 || s.Def.Kin != null || V2.Dist(s.Pos, def.At) > def.R) continue;
                int weight = s.Def.Boss ? 20 : 1; // босс важнее своей свиты
                n += weight;
                hits[(int)s.Def.Hits] += weight;
                for (int t = 0; t < 3; t++) versus[t] += s.Def.Versus((DamageType)t) * weight;
            }
            for (int t = 0; t < 3; t++)
            {
                if (hits[t] * 3 >= n && n > 0) place.Weapons.Add((DamageType)t);
                if (n > 0 && versus[t] / n > 1.2f) place.Weak.Add((DamageType)t);
                if (n > 0 && versus[t] / n < 0.8f) place.Tough.Add((DamageType)t);
            }
            return place;
        }
    }

    /// <summary>Жители у очагов и названия мест.</summary>
    public partial class World
    {
        /// <summary>Номер последнего задания, о котором уже рассказали. Меньше текущего и есть разговор — задание ждёт.</summary>
        public int Heard = -1;
        /// <summary>Кто из жителей уже поблагодарил в этом круге.</summary>
        public readonly bool[] Thanked = new bool[Story.Folk.Length];
        /// <summary>Рядом с кем стоит отряд, -1 — ни с кем.</summary>
        public int AtFolk = -1;
        /// <summary>Локация и место, где сейчас отряд.</summary>
        public int Land = -1, Spot = -1;

        readonly float[] left = new float[Content.Dens.Length + Story.Places.Length]; // когда отряд был в этом месте последний раз
        float clock = Story.PlaceAgain;

        /// <summary>Разговор, без которого текущее задание не начнётся.</summary>
        public TalkDef Waiting
        {
            get
            {
                if (Heard >= Quest) return null;
                foreach (var t in Circle == 0 ? Story.Talks : Story.CircleTalks) if (t.Quest == Quest) return t;
                return null;
            }
        }

        /// <summary>Босс этого жителя побеждён, а спасибо ещё не сказано.</summary>
        public bool Grateful(int folk) { return Story.Folk[folk].Boss != null && !Thanked[folk] && BeatenNow(Story.Folk[folk].Boss) > 0; }

        /// <summary>Жителю есть что сказать.</summary>
        public bool Calls(int folk) { var t = Waiting; return t != null && t.Folk == folk || Grateful(folk); }

        /// <summary>Отряд подошёл, никто не гонится: можно начинать разговор.</summary>
        public bool CanTalk { get { return AtFolk >= 0 && !InCombat && !IsTitan && Calls(AtFolk); } }

        /// <summary>Что скажет житель. Благодарность идёт раньше нового задания.</summary>
        public string[] Speech(int folk) { return Grateful(folk) ? Story.Folk[folk].Thanks : Waiting.Lines; }

        /// <summary>Разговор окончен: житель отдаёт подарок или задание. Возвращает true, если началось задание.</summary>
        public bool EndTalk(int folk)
        {
            if (Grateful(folk))
            {
                Thanked[folk] = true;
                Crystals += Story.Folk[folk].Gift;
                Emit(new GameEvent { Type = Ev.Thanked, Unit = folk, Value = Story.Folk[folk].Gift, From = Map.FolkAt(folk) });
                return false;
            }
            var t = Waiting;
            if (t == null || t.Folk != folk) return false;
            Heard = Quest;
            Emit(new GameEvent { Type = Ev.QuestTaken, Id = CurrentQuest.Title, Unit = folk, From = Map.FolkAt(folk) });
            CheckQuest(); // вдруг оно уже выполнено
            return true;
        }

        void TickFolk()
        {
            AtFolk = -1;
            if (Dead) return;
            for (int i = 0; i < Story.Folk.Length; i++) if (V2.Dist(Map.FolkAt(i), Pos) < Story.TalkRadius) AtFolk = i;
        }

        /// <summary>Следит, куда зашёл отряд. Название места не повторяется, пока отряд ходит туда-сюда через край.</summary>
        void TickPlaces(float dt)
        {
            clock += dt;
            if (Dead || InTower) return;
            int land = Map.ZoneOf(Pos);
            if (land != Land)
            {
                Land = land;
                Emit(new GameEvent { Type = Ev.LandEntered, Value = land, From = Pos });
            }
            int now = Map.Places.Count - 1; // лагеря записаны последними, а называются первыми
            while (now >= 0 && V2.Dist(Map.Places[now].Def.At, Pos) > Map.Places[now].Def.R + Map.Places[now].Def.Rim) now--;
            if (Spot >= 0)
            {
                PlaceDef was = Map.Places[Spot].Def;
                left[Spot] = clock;
                if (V2.Dist(was.At, Pos) < was.R + was.Rim + 2.5f && (now <= Spot || now < Story.Places.Length)) return;
            }
            Spot = now;
            if (now < 0) return;
            bool fresh = left[now] == 0 || clock - left[now] > Story.PlaceAgain;
            left[now] = clock;
            if (fresh) Emit(new GameEvent { Type = Ev.PlaceEntered, Unit = now, From = Pos });
        }

        void NewFolk()
        {
            Heard = -1;
            for (int i = 0; i < Thanked.Length; i++) Thanked[i] = false;
        }

        void SaveFolk(System.Text.StringBuilder sb)
        {
            sb.Append(";folk=").Append(Heard).Append(',');
            foreach (bool b in Thanked) sb.Append(b ? '1' : '0');
        }

        /// <summary>В сохранениях до версии 13 жителей не было: текущее задание там уже идёт.</summary>
        void LoadFolk(Dictionary<string, string> map)
        {
            NewFolk();
            string s;
            if (!map.TryGetValue("folk", out s)) { Heard = Quest; return; }
            string[] p = s.Split(',');
            Heard = int.Parse(p[0], System.Globalization.CultureInfo.InvariantCulture);
            for (int i = 0; i < Thanked.Length && i < p[1].Length; i++) Thanked[i] = p[1][i] == '1';
        }
    }
}
