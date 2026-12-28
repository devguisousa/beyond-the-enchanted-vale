using System;
using System.Collections.Generic;
using System.Globalization;

namespace EnchantedVale.Progress
{
    public enum Branch { Blows, Spells, Endurance }

    /// <summary>A ordem é a do jogo salvo: talentos novos entram no fim.</summary>
    public enum Talent { FirmHand, LightArm, KeenEye, LastWord, InnerFlame, LongBreath, QuickRunes, WideCircle, ThickSkin, DeepLungs, LightFeet, GoodStomach }

    /// <summary>O que cada talento faz por ponto. Regra pura: os números usados em combate saem daqui.</summary>
    public readonly struct TalentInfo
    {
        public const int MaxRank = 25;
        /// <summary>Pontos no mesmo caminho antes dos talentos de baixo.</summary>
        public const int SecondStep = 10;
        // acima de 1, os primeiros graus rendem mais que os últimos
        const double Front = 1.6;

        public readonly Talent Id;
        public readonly Branch Branch;
        public readonly string Name, Effect, Icon;
        /// <summary>O efeito com todos os graus.</summary>
        public readonly float Full;
        /// <summary>Pontos já gastos no mesmo caminho para poder aprender.</summary>
        public readonly int Needs;

        TalentInfo(Talent id, Branch branch, string name, string icon, float full, int needs, string effect)
        {
            Id = id;
            Branch = branch;
            Name = name;
            Icon = icon;
            Full = full;
            Needs = needs;
            Effect = effect;
        }

        public static readonly IReadOnlyList<TalentInfo> All = new[]
        {
            new TalentInfo(Talent.FirmHand, Branch.Blows, "Mão firme", "espada", 1.5f, 0, "Golpes de arma causam {0}% mais dano."),
            new TalentInfo(Talent.LightArm, Branch.Blows, "Braço leve", "adagas", 0.5f, 0, "Golpes de arma gastam {0}% menos energia."),
            new TalentInfo(Talent.KeenEye, Branch.Blows, "Olho clínico", "facas", 0.35f, SecondStep, "{0}% de chance de um golpe acertar em cheio."),
            new TalentInfo(Talent.LastWord, Branch.Blows, "Última palavra", "martelo", 1.2f, SecondStep, "O último golpe da sequência causa {0}% mais dano."),
            new TalentInfo(Talent.InnerFlame, Branch.Spells, "Chama de dentro", "cajado", 1.5f, 0, "Magias causam {0}% mais dano."),
            new TalentInfo(Talent.LongBreath, Branch.Spells, "Palavra curta", "grimorio_agua", 0.5f, 0, "Magias gastam {0}% menos energia."),
            new TalentInfo(Talent.QuickRunes, Branch.Spells, "Mãos rápidas", "ampulheta", 1.2f, SecondStep, "A orbe carrega {0}% mais depressa."),
            new TalentInfo(Talent.WideCircle, Branch.Spells, "Roda larga", "runa", 0.6f, SecondStep, "O círculo de runas fica {0}% maior."),
            new TalentInfo(Talent.ThickSkin, Branch.Endurance, "Casca grossa", "coracao", 250f, 0, "Mais {0} de vida."),
            new TalentInfo(Talent.DeepLungs, Branch.Endurance, "Fôlego", "folego", 120f, 0, "Mais {0} de energia."),
            new TalentInfo(Talent.LightFeet, Branch.Endurance, "Pé leve", "bota", 0.6f, SecondStep, "Esquivar gasta {0}% menos energia."),
            new TalentInfo(Talent.GoodStomach, Branch.Endurance, "Bom de garfo", "tigela", 1.5f, SecondStep, "Comida recupera {0}% mais vida."),
        };

        public static TalentInfo Of(Talent id) => All[(int)id];
        public static string NameOf(Branch branch) => branch switch { Branch.Blows => "Golpes", Branch.Spells => "Feitiços", _ => "Resistência" };

        /// <summary>Quanto o talento vale em um grau. Cada um soma um pouco menos que o anterior, e nenhum passa do total.</summary>
        public float At(int rank) => (float)(Full * (1.0 - Math.Pow(1.0 - Math.Clamp(rank, 0, MaxRank) / (double)MaxRank, Front)));

        bool IsShare => Full < 10f;

        // com uma casa abaixo de cem: cada ponto precisa aparecer
        string Number(int rank)
        {
            double value = At(rank) * (IsShare ? 100.0 : 1.0);
            return Math.Round(value, value < 100.0 ? 1 : 0).ToString("0.#", CultureInfo.InvariantCulture).Replace('.', ',');
        }

        /// <summary>O efeito com o número de um grau.</summary>
        public string Describe(int rank) => string.Format(Effect, Number(rank));
        public string Amount(int rank) => IsShare ? Number(rank) + "%" : "+" + Number(rank);
    }
}
