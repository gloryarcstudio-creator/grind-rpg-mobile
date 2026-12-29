using System;

namespace Ember.Core
{
    /// <summary>
    /// Старый погост: часовня без крыши, ряды надгробий, склепы и круг некроманта с порталом за ним.
    /// Враги добавлены в самый конец списка, после меченых зверей и лагерей горы: сохранения помнят их по номеру.
    /// </summary>
    public partial class Map
    {
        /// <summary>Середина часовни. Вход с запада, от тропы, святыня у восточной стены.</summary>
        public static readonly V2 Chapel = new V2(13.5f, 222.2f);
        /// <summary>Круг некроманта: в нём ничего не растёт.</summary>
        public static readonly V2 Ring = new V2(0, 249.5f);
        public const float RingRadius = 7.4f;

        void Graves()
        {
            Shrine();
            Ruins();

            // Босс и клетки первыми, чтобы стая расступилась вокруг них
            Spawn("necro", Ring.x, Ring.y);
            Spawn("cage_zola2", -22, 216); Spawn("cage_bulat2", 21.2f, 233.5f); Spawn("cage_mara", -21, 243.5f);

            Late("paledeer", 5, 10, 229.5f, 6); Late("paledeer", 4, -12, 238, 5);
            Late("skeleton", 5, -16, 221, 6); Late("skeleton", 4, 9, 236, 5);
            Late("bonearcher", 5, -15, 231, 6); Late("bonearcher", 4, 14, 240, 5);
            Late("ghost", 5, 13, 245, 6); Late("ghost", 4, -10, 245, 5);
            Late("gravebeetle", 4, -20, 234, 5); Late("gravebeetle", 3, 21, 218, 5);
            Late("boneturtle", 3, 3, 233, 6); Late("boneturtle", 2, 13, 253, 5);
            Late("graveowl", 3, 8, 217, 5); Late("graveowl", 2, -13, 251, 5);
            Late("butcher", 3, 19.5f, 253.5f, 4); Late("butcher", 3, -19, 254, 4);

            var dice = new Random(20271);
            foreach (var near in new[] { new V2(22.5f, 224.5f), new V2(-22.5f, 226) }) Hoard(near, dice);
            foreach (var def in Content.Dens) if (Strip(def.At) == 5) Lair(def, dice);
            for (int i = 0; i < Content.Marks.Length; i++) if (Strip(Content.Marks[i].At) == 5) MarkBeast(i, dice);

            // Ряды надгробий: между ними проходит весь отряд
            Row(-19, 219, 5, 4, 8, dice); Row(-14, 230.5f, 4, 3, -6, dice); Row(17.5f, 216, 5, 2, 0, dice);
            Row(8.5f, 230, 4, 3, 10, dice); Row(13.5f, 243.5f, 5, 4, -8, dice); Row(-9.5f, 243, 4, 3, 5, dice);
            Row(17, 253, 4, 3, 0, dice); Row(-17, 254, 5, 2, 4, dice);

            int most = Props.Count + 74;
            for (int i = 0; i < 3000 && Props.Count < most; i++)
            {
                var p = new V2(MinX + 1.5f + (float)dice.NextDouble() * (MaxX - MinX - 3), Zone6 + 2 + (float)dice.NextDouble() * (MaxY - Zone6 - 6.4f));
                double roll = dice.NextDouble();
                float scale = 0.8f + (float)dice.NextDouble() * 0.5f;
                if (roll < 0.34) Bury(PropKind.DeadTree, p, 0.42f, scale, 360, dice, 1.35f);
                else if (roll < 0.58) Bury(PropKind.Yew, p, 0.5f * scale, scale, 360, dice, 1.35f);
                else if (roll < 0.76) Bury(PropKind.Rock, p, 0.8f * scale, scale, 360, dice, 1.35f);
                else if (roll < 0.94) Bury(PropKind.Grave, p, 0.4f, 0.9f + scale * 0.1f, 20, dice, 1.1f);
                else Bury(PropKind.Stump, p, 0.4f, scale, 360, dice, 1.35f);
            }
        }

        /// <summary>Часовня: стены стоят по пояс и выше, крыши нет, внутри можно ходить. Числа повторяют модель chapel0.</summary>
        void Shrine()
        {
            var s = See("chapel0", Chapel.x, Chapel.y, 0);
            Hard(s, 0.3f, -4, 2.8f, 4, 2.8f, true); Hard(s, 0.3f, -4, -2.8f, -4, 2.8f, true);
            Hard(s, 0.3f, -4, -2.8f, 0.4f, -2.8f, true); Hard(s, 0.3f, 2.5f, -2.8f, 4, -2.8f, true);
            Hard(s, 0.34f, 4, 1.7f, 4, 2.8f, true); Hard(s, 0.34f, 4, -1.7f, 4, -2.8f, true);
            Statue(1, 8.2f, 225.4f, 245); Statue(1, 8.2f, 219.2f, 295);
        }

        /// <summary>Углы старых оград, склепы вдоль стен и каменные плакальщицы у круга.</summary>
        void Ruins()
        {
            Corner(-10.5f, 226.2f, 0); Corner(-24.4f, 231.6f, 90, 0.9f); Corner(22.4f, 242.6f, 180, 0.9f); Corner(8.6f, 247.8f, 270); Corner(-10.2f, 214.6f, 0, 0.85f);
            Low(-20, 227.4f, 4); Low(13.2f, 228.4f, -6, 0.9f); Low(9, 239.5f, 78); Low(-12.6f, 250.8f, 8);
            Vault(-24, 221.5f, 90); Vault(24, 247, 270); Vault(24, 215.4f, 200); Vault(-23.6f, 256.6f, 140);
            Statue(1, -7.4f, 256.3f, 150); Statue(1, 7.4f, 256.3f, 210);
        }

        /// <summary>Угол разрушенной ограды: два плеча по три с половиной метра.</summary>
        void Corner(float x, float y, float turn, float scale = 1)
        {
            var s = See("ruin0", x, y, turn, scale);
            Hard(s, 0.32f, 0, 0, 3.4f, 0, true); Hard(s, 0.32f, 0, 0, 0, 2.6f, true);
        }

        /// <summary>Прямой кусок ограды.</summary>
        void Low(float x, float y, float turn, float scale = 1)
        {
            var s = See("ruin1", x, y, turn, scale);
            Hard(s, 0.32f, -2.4f, 0, 2.4f, 0, true);
        }

        void Vault(float x, float y, float turn) { Props.Add(new Prop { Kind = PropKind.Crypt, A = new V2(x, y), B = new V2(x, y), R = 1.3f, Turn = turn }); }

        /// <summary>Участок с надгробиями ровными рядами. Где стоит что-то другое, могилы нет.</summary>
        void Row(float x, float y, int across, int deep, float turn, Random dice)
        {
            double a = turn * Math.PI / 180;
            var side = new V2((float)Math.Cos(a), -(float)Math.Sin(a));
            var up = new V2((float)Math.Sin(a), (float)Math.Cos(a));
            for (int j = 0; j < deep; j++)
                for (int i = 0; i < across; i++)
                {
                    float loose = ((float)dice.NextDouble() - 0.5f) * 0.3f;
                    V2 p = new V2(x, y) + side * ((i - (across - 1) / 2f) * 2.15f + loose) + up * ((j - (deep - 1) / 2f) * 2.5f);
                    if (dice.NextDouble() < 0.86) Bury(PropKind.Grave, p, 0.4f, 0.92f + (float)dice.NextDouble() * 0.2f, 12, dice, 0.95f, turn);
                }
        }

        void Bury(PropKind kind, V2 p, float r, float scale, float loose, Random dice, float gap, float turn = 0)
        {
            turn += ((float)dice.NextDouble() - 0.5f) * loose;
            if (Math.Abs(p.x) > MaxX - 1.2f || p.y < Zone6 + 1.4f || p.y > MaxY - 4.2f || PathDist(p) < 2.6f || NearSpawn(p, 1.75f) || NearHearth(p, 4.8f) || V2.Dist(p, GraveGate) < 5 || V2.Dist(p, Portal) < 4.6f || V2.Dist(p, Ring) < RingRadius) return;
            foreach (var s in Content.Shrines) if (V2.Dist(s.Front, p) < r + 1.9f) return;
            if (Math.Abs(p.x - Chapel.x) < 4.2f && Math.Abs(p.y - Chapel.y) < 3 || V2.Dist(p, Chapel - new V2(5.4f, 0)) < 2.2f) return; // внутри часовни и у её входа чисто
            foreach (var d in Dens) if (d.Has(p, r + 0.9f) || V2.Dist(p, d.Gate + d.Out * 1.5f) < r + 2.4f) return;
            foreach (var o in Props) if (Close(o, p, o.R + r + gap)) return;
            Props.Add(new Prop { Kind = kind, A = p, B = p, R = r, Scale = scale, Turn = turn });
        }
    }
}
