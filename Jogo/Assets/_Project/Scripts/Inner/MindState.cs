using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Inner
{
    public enum Feeling { Fear, Guilt, Loneliness }

    /// <summary>O que vai para o jogo salvo. O peso das escolhas não vai: sai das marcas da história.</summary>
    [Serializable]
    public struct MindRecord
    {
        public float fear, loneliness;
        /// <summary>Último dia com um detalhe estranho e último dia com pesadelo. Zero: nunca.</summary>
        public int strangeDay, dreamDay;
        public bool homeTurn;
        /// <summary>Pensamentos que já vieram: cada um vem uma vez.</summary>
        public int[] thoughts;
    }

    /// <summary>
    /// O que o protagonista sente por dentro: medo, culpa e solidão. Nada disto aparece em número nem em barra. Cada um tem um peso,
    /// que vem do que a história deixou, e o que o dia a dia soma ou alivia. Decide se hoje cabe um detalhe estranho, e de que tipo.
    /// Fora da história fica dormindo, e tudo vale como antes.
    /// </summary>
    public sealed class MindState
    {
        public const float Uneasy = 30f, Troubled = 50f, Tormented = 70f, Full = 100f;
        /// <summary>O dia a dia sozinho não atormenta ninguém, e o escuro sozinho só inquieta.</summary>
        const float MostFromDays = 60f, MostFromDark = 45f;
        const float FaintFright = 20f, SleeplessFright = 10f, SleepRelief = 25f, MealRelief = 6f, DreamRelief = 15f, DarkPerHour = 4f;
        const float LonelyDay = 15f, CompanyRelief = 10f, CrowdRelief = 20f, FearPerMeeting = 4f, LonelinessPerMeeting = 6f;
        const int Crowd = 3, DaysBetweenDreams = 4;

        static readonly Feeling[] All = { Feeling.Fear, Feeling.Guilt, Feeling.Loneliness };

        readonly float[] weights = new float[3], days = new float[3];
        readonly HashSet<int> thoughts = new();
        int strangeDay, dreamDay;
        bool homeTurn;

        /// <summary>Só na história.</summary>
        public bool IsAwake { get; set; }
        public int Today { get; set; } = 1;
        /// <summary>Deitou na cama de casa: quem amanhece assim descansou.</summary>
        public bool SleptHome { get; set; }
        /// <summary>O detalhe estranho do dia acabou de acontecer.</summary>
        public event Action Unsettled;

        public float LevelOf(Feeling feeling) => Math.Min(Full, weights[(int)feeling] + days[(int)feeling]);

        /// <summary>O que pesa mais agora, ou nulo quando ele está em paz.</summary>
        public Feeling? Strongest
        {
            get
            {
                Feeling? found = null;
                foreach (var feeling in All)
                    if (LevelOf(feeling) >= Uneasy && (found == null || LevelOf(feeling) > LevelOf(found.Value))) found = feeling;
                return found;
            }
        }

        /// <summary>Quanto a história pesa em cada sentimento, somando as marcas.</summary>
        public void Weigh(Feeling feeling, float weight) => weights[(int)feeling] = weight;

        void Shift(Feeling feeling, float amount) => days[(int)feeling] = Math.Clamp(days[(int)feeling] + amount, 0f, MostFromDays);

        // ---------------------------------------------------------------- o que mexe com ele
        public void Fainted() => Shift(Feeling.Fear, FaintFright);
        public void Ate() => Shift(Feeling.Fear, -MealRelief);

        /// <summary>Um tempo no escuro, na rua de madrugada ou debaixo da terra.</summary>
        public void StayInTheDark(double minutes)
        {
            float room = MostFromDark - days[(int)Feeling.Fear];
            if (room > 0f) Shift(Feeling.Fear, Math.Min(room, (float)minutes / 60f * DarkPerHour));
        }

        /// <summary>Conversou, ficou por perto ou deu um presente a alguém. A Lina vale por duas.</summary>
        public void Met(int times)
        {
            Shift(Feeling.Fear, -FearPerMeeting * times);
            Shift(Feeling.Loneliness, -LonelinessPerMeeting * times);
        }

        /// <summary>Um dia começou.</summary>
        /// <param name="company">Com quantas pessoas ele esteve no dia que acabou.</param>
        /// <param name="rested">Dormiu. Quem vira a noite acordado amanhece pior.</param>
        public void Dawn(int day, int company, bool rested)
        {
            Today = day;
            Shift(Feeling.Fear, rested ? -SleepRelief : SleeplessFright);
            Shift(Feeling.Loneliness, company == 0 ? LonelyDay : company >= Crowd ? -CrowdRelief : -CompanyRelief);
        }

        // ---------------------------------------------------------------- o detalhe estranho do dia
        /// <summary>Quanto mais pesado, menos dias de folga entre um detalhe e outro.</summary>
        int DaysOfPeace => Strongest is not { } feeling ? int.MaxValue : LevelOf(feeling) >= Tormented ? 1 : LevelOf(feeling) >= Troubled ? 2 : 3;

        bool IsDue => Strongest != null && (strangeDay == 0 || Today - strangeDay >= DaysOfPeace);

        /// <summary>Cabe um som sem explicação agora? Fora da história, sempre.</summary>
        public bool AllowsSound => !IsAwake || IsDue;
        /// <summary>O vulto só aparece para quem tem medo.</summary>
        public bool AllowsLurker => !IsAwake || IsDue && Strongest == Feeling.Fear;
        /// <summary>O que já está posto no mapa não depende do que ele sente, só da conta de um por dia.</summary>
        public bool AllowsChange => !IsAwake || strangeDay < Today;

        /// <summary>Amanheceu em casa: é a vez de algo estar fora do lugar ali? Alterna com o que acontece na rua.</summary>
        public bool TakesHomeTurn()
        {
            if (!IsAwake || !IsDue) return false;
            homeTurn = !homeTurn;
            return homeTurn;
        }

        public void Unsettle()
        {
            if (!IsAwake) return;
            strangeDay = Today;
            Unsettled?.Invoke();
        }

        // ---------------------------------------------------------------- pesadelos e pensamentos
        /// <summary>O sentimento que vira pesadelo esta noite, ou nulo.</summary>
        public Feeling? Nightmare => IsAwake && Strongest is { } feeling && LevelOf(feeling) >= Troubled && (dreamDay == 0 || Today - dreamDay >= DaysBetweenDreams) ? feeling : null;

        /// <summary>O pesadelo passou. Ele alivia um pouco, e conta como o detalhe do dia que vai nascer.</summary>
        public void Dreamed()
        {
            dreamDay = Today;
            strangeDay = Today + 1;
            Shift(Feeling.Fear, -DreamRelief);
            Shift(Feeling.Loneliness, -DreamRelief);
        }

        public bool HasThought(int id) => thoughts.Contains(id);
        public void Think(int id) => thoughts.Add(id);

        // ---------------------------------------------------------------- jogo salvo
        public MindRecord ToRecord() => new()
        {
            fear = days[(int)Feeling.Fear], loneliness = days[(int)Feeling.Loneliness], strangeDay = strangeDay, dreamDay = dreamDay, homeTurn = homeTurn, thoughts = thoughts.OrderBy(t => t).ToArray()
        };

        public void Load(MindRecord record)
        {
            days[(int)Feeling.Fear] = record.fear;
            days[(int)Feeling.Loneliness] = record.loneliness;
            (strangeDay, dreamDay, homeTurn) = (record.strangeDay, record.dreamDay, record.homeTurn);
            thoughts.Clear();
            // nulo em jogos salvos antes da mente
            thoughts.UnionWith(record.thoughts ?? Array.Empty<int>());
        }
    }
}
