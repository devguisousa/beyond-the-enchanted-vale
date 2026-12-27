using System.Collections.Generic;

namespace EnchantedVale.Progress
{
    public enum Branch { Blows, Spells, Endurance }

    /// <summary>A ordem é a do jogo salvo: talentos novos entram no fim.</summary>
    public enum Talent { FirmHand, LightArm, KeenEye, LastWord, InnerFlame, LongBreath, QuickRunes, WideCircle, ThickSkin, DeepLungs, LightFeet, GoodStomach }

    /// <summary>O que cada talento faz por ponto. Regra pura: os números usados em combate saem daqui.</summary>
    public readonly struct TalentInfo
    {
        public const int MaxRank = 3;

        public readonly Talent Id;
        public readonly Branch Branch;
        public readonly string Name, Effect, Icon;
        /// <summary>Quanto cada ponto muda.</summary>
        public readonly float PerRank;
        /// <summary>Pontos já gastos no mesmo caminho para poder aprender.</summary>
        public readonly int Needs;

        TalentInfo(Talent id, Branch branch, string name, string icon, float perRank, int needs, string effect)
        {
            Id = id;
            Branch = branch;
            Name = name;
            Icon = icon;
            PerRank = perRank;
            Needs = needs;
            Effect = effect;
        }

        public static readonly IReadOnlyList<TalentInfo> All = new[]
        {
            new TalentInfo(Talent.FirmHand, Branch.Blows, "Mão firme", "espada", 0.08f, 0, "Golpes de arma causam {0}% mais dano."),
            new TalentInfo(Talent.LightArm, Branch.Blows, "Braço leve", "adagas", 0.1f, 0, "Golpes de arma gastam {0}% menos energia."),
            new TalentInfo(Talent.KeenEye, Branch.Blows, "Olho clínico", "facas", 0.06f, 3, "{0}% de chance de um golpe acertar em cheio."),
            new TalentInfo(Talent.LastWord, Branch.Blows, "Última palavra", "martelo", 0.2f, 3, "O último golpe da sequência causa {0}% mais dano."),
            new TalentInfo(Talent.InnerFlame, Branch.Spells, "Chama de dentro", "cajado", 0.08f, 0, "Magias causam {0}% mais dano."),
            new TalentInfo(Talent.LongBreath, Branch.Spells, "Palavra curta", "grimorio_agua", 0.1f, 0, "Magias gastam {0}% menos energia."),
            new TalentInfo(Talent.QuickRunes, Branch.Spells, "Mãos rápidas", "ampulheta", 0.15f, 3, "A orbe carrega {0}% mais depressa."),
            new TalentInfo(Talent.WideCircle, Branch.Spells, "Roda larga", "runa", 0.12f, 3, "O círculo de runas fica {0}% maior."),
            new TalentInfo(Talent.ThickSkin, Branch.Endurance, "Casca grossa", "coracao", 10f, 0, "Mais {0} de vida."),
            new TalentInfo(Talent.DeepLungs, Branch.Endurance, "Fôlego", "folego", 10f, 0, "Mais {0} de energia."),
            new TalentInfo(Talent.LightFeet, Branch.Endurance, "Pé leve", "bota", 0.15f, 3, "Esquivar gasta {0}% menos energia."),
            new TalentInfo(Talent.GoodStomach, Branch.Endurance, "Bom de garfo", "tigela", 0.2f, 3, "Comida recupera {0}% mais vida."),
        };

        public static TalentInfo Of(Talent id) => All[(int)id];
        public static string NameOf(Branch branch) => branch switch { Branch.Blows => "Golpes", Branch.Spells => "Feitiços", _ => "Resistência" };

        /// <summary>O efeito com o número de um grau.</summary>
        public string Describe(int rank) => string.Format(Effect, System.Math.Round(PerRank * rank * (PerRank < 1f ? 100f : 1f)));
    }
}
