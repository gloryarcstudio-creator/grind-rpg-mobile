namespace Ember.Core
{
    /// <summary>Перенос между горящими очагами: карта длинная, а алтарь, жители и сундуки нужны не один раз.</summary>
    public partial class World
    {
        /// <summary>Пока кто-то гонится, перенестись нельзя: сначала надо оторваться. Охота на мирных зверей у костра не мешает.</summary>
        public bool CanTravel { get { return !Dead && !chased && !IsTitan && !InTower; } }

        public bool Travel(int hearth)
        {
            if (hearth < 0 || hearth >= Lit.Length || !Lit[hearth] || !CanTravel) return false;
            V2 from = Pos, to = Map.Hearths[hearth].Pos + new V2(0, -2);
            LastHearth = hearth;
            Gather(to);
            Shots.Clear();
            Feats.Clear();
            Emit(new GameEvent { Type = Ev.Traveled, From = from, To = to, Value = hearth });
            return true;
        }
    }
}
