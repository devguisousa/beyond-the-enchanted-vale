using System;

namespace EnchantedVale.World
{
    /// <summary>Dia e hora do jogo. O dia vira às 6h, e não à meia-noite: a madrugada ainda é o mesmo dia.</summary>
    public sealed class GameClock
    {
        public const int MorningHour = 6;
        const double MinutesPerDay = 24 * 60;

        double elapsed;   // minutos desde as 6h do primeiro dia

        public GameClock(float startHour) => SetHour(startHour);

        /// <summary>Minutos desde as 6h do primeiro dia: basta isto para salvar e carregar.</summary>
        public double ElapsedMinutes
        {
            get => elapsed;
            set => elapsed = Math.Max(0, value);
        }

        public int Day => (int)Math.Floor(elapsed / MinutesPerDay) + 1;
        public float Hour => (float)((elapsed / 60 + MorningHour) % 24);

        /// <summary>Devolve quantos dias novos começaram.</summary>
        public int Advance(double minutes)
        {
            int before = Day;
            elapsed += minutes;
            return Day - before;
        }

        public void SkipToMorning() => elapsed = Day * MinutesPerDay;

        /// <summary>Muda a hora sem trocar de dia.</summary>
        public void SetHour(float hour) =>
            elapsed = (Math.Floor(elapsed / MinutesPerDay) + (hour - MorningHour + 24d) % 24d / 24d) * MinutesPerDay;
    }
}
