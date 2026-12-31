using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Во что одет герой: убор, то, что дали звёзды, а на ведущем ещё и вещи отряда. Шлем надевается вместо своего убора.
    /// Щит держит тот, у кого рука свободна, остальные вешают его за спину. Клинок отряда в бою берёт в руки только Искра,
    /// остальные бьют своим оружием, а его носят за спиной или на поясе.
    /// </summary>
    public class Attire
    {
        const string Twin = "iskra";
        /// <summary>То, что висит за спиной, держится за верх плаща: на бегу плащ взлетает и поднимает вещь вместе с собой, а не протыкается ею.</summary>
        const string Cloak = "Cape1";
        static readonly string[] WithShield = { "Rend", "Skewer", "Shove" };

        /// <summary>За что берут клинок и щит, когда вешают их за спину: рукоять и середина щита у стоящего героя.</summary>
        static readonly Vector3 Hilt = new Vector3(0.695f, 1.408f, 0.032f), Boss = new Vector3(-0.505f, 1.5f, 0.035f);

        /// <summary>Клинок наискось через спину: рукоять над правым плечом.</summary>
        static readonly Sling Back = Blade(new Vector3(0.2f, 1.58f, -0.24f), Quaternion.Euler(0, 0, -42) * Quaternion.Euler(90, 0, 0));
        /// <summary>У стрелков за спиной колчан, поэтому клинок висит на левом боку остриём назад.</summary>
        static readonly Sling Hip = Blade(new Vector3(-0.24f, 1.02f, 0.1f), Quaternion.Euler(0, 12, 0) * Quaternion.Euler(152, 0, 0));
        /// <summary>Щит за спиной поверх клинка, верхом к голове.</summary>
        static readonly Sling Shell = new Sling { From = "LowerArm.L", Hold = Boss, At = new Vector3(0, 1.3f, -0.33f), Turn = Quaternion.Euler(0, -90, 0) * Quaternion.Euler(0, 0, 90) };

        static readonly HashSet<string> archers = new HashSet<string> { "lisa", "klyk" }, bothHands = new HashSet<string> { "grom", "yara", "bulat", "mara", "vikhr", "voron" };

        static Sling Blade(Vector3 at, Quaternion turn) { return new Sling { From = "Wrist.R", Hold = Hilt, At = at, Turn = turn }; }

        class Kept { public int Stars; public readonly GearDef[] Gear = new GearDef[3]; public Suit Suit; }

        readonly World world;
        readonly Dictionary<string, Kept> kept = new Dictionary<string, Kept>(), led = new Dictionary<string, Kept>();
        readonly GearDef[] seen = new GearDef[3];
        int seenParty = -1;
        bool seenHelm;

        const string HelmKey = "ember.helm";
        static int helm = -1;

        /// <summary>
        /// Виден ли в походе шлем ведущего. Шлем закрывает причёску и половину лица, и ведущего не отличить от другого героя,
        /// поэтому сначала он спрятан: сила остаётся, а герой похож на свой портрет. Переключает глаз в окне снаряжения.
        /// </summary>
        public static bool HelmSeen
        {
            get { if (helm < 0) helm = PlayerPrefs.GetInt(HelmKey, 0); return helm == 1; }
            set { helm = value ? 1 : 0; PlayerPrefs.SetInt(HelmKey, helm); }
        }

        public Attire(World world) { this.world = world; }

        /// <summary>Вещи, которые ведущий примеряет в окне снаряжения. null — на нём то, что надето на самом деле.</summary>
        public GearDef[] Trial;

        /// <summary>Каким боком повернуть героя, чтобы вещь было видно: клинок и щит часто висят за спиной.</summary>
        public static float Side(string hero, GearSlot slot)
        {
            if (slot == GearSlot.Weapon) return hero == Twin ? 24 : archers.Contains(hero) ? 78 : 158;
            return slot == GearSlot.Shield ? (bothHands.Contains(hero) ? 164 : 34) : 14;
        }

        /// <summary>Вещь, которую герой сейчас показывает. Когда ведёт другой, у Искры в руках простые клинки: без них ей нечем бить.</summary>
        GearDef Thing(HeroDef h, int slot, bool leads)
        {
            if (leads) return Trial != null ? Trial[slot] : slot == (int)GearSlot.Helmet && !HelmSeen ? null : world.Worn[slot];
            return slot == (int)GearSlot.Weapon && h.Id == Twin ? Content.Gear[0] : null;
        }

        /// <summary>Одевает героя, если на нём не то. field — это боец на поле: его наряд хранится, чтобы смена ведущего не ждала.</summary>
        public void PutOn(Actor a, HeroDef h, int stars, bool leads, bool field)
        {
            bool same = a.Stars == stars;
            for (int i = 0; i < a.Gear.Length; i++) { GearDef g = Thing(h, i, leads); same &= a.Gear[i] == g; a.Gear[i] = g; }
            if (same) return;
            a.Stars = stars;
            a.Dress(field ? Of(h, stars, leads) : Make(h, stars, leads), h.Id == Twin && a.Gear[(int)GearSlot.Shield] != null ? WithShield : null);
        }

        /// <summary>Наряд для поля, из запаса или новый. Прежний пропадает, когда его снимет последний, кто в нём ходит.</summary>
        public Suit Of(HeroDef h, int stars, bool leads)
        {
            Dictionary<string, Kept> shelf = leads ? led : kept;
            Kept k;
            if (!shelf.TryGetValue(h.Id, out k)) shelf[h.Id] = k = new Kept();
            bool same = k.Suit != null && k.Stars == stars;
            for (int i = 0; i < k.Gear.Length; i++) { GearDef g = Thing(h, i, leads); same &= k.Gear[i] == g; k.Gear[i] = g; }
            if (same) return k.Suit;
            Suit old = k.Suit;
            k.Stars = stars;
            k.Suit = Make(h, stars, leads);
            k.Suit.Shared = true;
            if (old != null && old != Models.Hero(h.Id).Dressed) { old.Shared = false; if (old.Users <= 0) old.Drop(); }
            return k.Suit;
        }

        Suit Make(HeroDef h, int stars, bool leads)
        {
            GearDef weapon = Thing(h, (int)GearSlot.Weapon, leads), helmet = Thing(h, (int)GearSlot.Helmet, leads), shield = Thing(h, (int)GearSlot.Shield, leads);
            Look look = Models.Hero(h.Id);
            if (stars <= 0 && weapon == null && helmet == null && shield == null) return look.Dressed;
            var worn = new List<Worn>();
            Models.Head(h.Id, helmet != null, worn);
            Models.Stars(h.Id, stars, helmet != null, worn);
            bool archer = archers.Contains(h.Id);
            if (weapon != null)
            {
                bool hand = h.Id == Twin;
                worn.Add(new Worn { Model = Models.Env("gear_" + weapon.Id), Bone = hand ? "Wrist.R" : archer ? "Hips" : Cloak, Sling = hand ? null : archer ? Hip : Back });
                if (hand && shield == null) worn.Add(new Worn { Model = Models.Env("gear_" + weapon.Id + "_l"), Bone = "Wrist.L" });
            }
            if (helmet != null) worn.Add(new Worn { Model = Models.Env("gear_" + helmet.Id), Bone = "Head", Shell = Models.Shell(helmet.Id) });
            if (shield != null) { bool back = bothHands.Contains(h.Id); worn.Add(new Worn { Model = Models.Env("gear_" + shield.Id), Bone = back ? Cloak : "LowerArm.L", Sling = back ? Shell : null }); }
            return new Suit(look.Model, worn, null);
        }

        /// <summary>Сменились ли с прошлого раза вещи, состав отряда или чьи-то звёзды.</summary>
        public bool Changed()
        {
            int party = world.Party.Count;
            foreach (var u in world.Party) party = party * 31 + u.Hero.Id.GetHashCode() * 7 + world.StarsOf(u.Hero);
            bool same = party == seenParty && seenHelm == HelmSeen;
            seenHelm = HelmSeen;
            for (int i = 0; i < seen.Length; i++) { same &= seen[i] == world.Worn[i]; seen[i] = world.Worn[i]; }
            seenParty = party;
            return !same;
        }
    }
}
