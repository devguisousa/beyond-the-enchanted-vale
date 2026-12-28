using System;
using System.Linq;
using EnchantedVale.Items;

namespace EnchantedVale.Progress
{
    /// <summary>
    /// Nível, experiência e talentos do herói. Cada nível traz vida, energia e força, e um ponto
    /// para escolher um talento. Regra pura, sem Unity.
    /// </summary>
    public sealed class HeroGrowth
    {
        public const int MaxLevel = 200;
        const float HealthPerLevel = 6f, EnergyPerLevel = 3f, LateEnergyPerLevel = 1f;
        // daqui em diante a energia cresce devagar: os custos não mudam com o nível, e ela viraria infinita
        const int EnergySlowsAt = 30;
        const float FirstHealth = 40f, FirstEnergy = 60f, StrengthPerLevel = 0.03f;
        // criatura muito abaixo do herói ensina pouco
        const int EasyGap = 4;
        const float EasyShare = 0.25f;
        public const float CriticalPower = 1.6f;

        readonly int[] ranks = new int[TalentInfo.All.Count];

        public int Level { get; private set; } = 1;
        public int Experience { get; private set; }
        /// <summary>Pontos ainda sem uso.</summary>
        public int Points => Level - 1 - ranks.Sum();
        public int Needed => NeededAt(Level);
        public bool IsAtTop => Level >= MaxLevel;
        public int[] Ranks => (int[])ranks.Clone();

        public event Action Changed;
        /// <summary>Quantos níveis subiu de uma vez.</summary>
        public event Action<int> LeveledUp;

        /// <summary>Experiência para sair de um nível. Cresce mais depressa que a das criaturas: cada nível pede mais lutas que o anterior.</summary>
        public static int NeededAt(int level) => 50 + 30 * (level - 1) + 6 * (level - 1) * (level - 1);

        public static float HealthAt(int level) => FirstHealth + HealthPerLevel * (level - 1);
        public static float EnergyAt(int level) => FirstEnergy + EnergyPerLevel * (Math.Min(level, EnergySlowsAt) - 1) + LateEnergyPerLevel * Math.Max(0, level - EnergySlowsAt);

        public int RankOf(Talent talent) => ranks[(int)talent];
        public int SpentIn(Branch branch) => TalentInfo.All.Where(t => t.Branch == branch).Sum(t => RankOf(t.Id));

        // ---------------------------------------------------------------- o que o combate usa
        public float MaxHealth => HealthAt(Level) + Bonus(Talent.ThickSkin);
        public float MaxEnergy => EnergyAt(Level) + Bonus(Talent.DeepLungs);
        public float DamageWith(ItemKind kind) => (1f + StrengthPerLevel * (Level - 1)) * (1f + Bonus(kind == ItemKind.Staff ? Talent.InnerFlame : Talent.FirmHand));
        /// <summary>Multiplica o tempo de cada golpe: menor é mais rápido.</summary>
        public float BlowPace => 1f / (1f + Bonus(Talent.LightArm));
        public float SpellCost => 1f - Bonus(Talent.LongBreath);
        public float DodgeCost => 1f - Bonus(Talent.LightFeet);
        public float CriticalChance => Bonus(Talent.KeenEye);
        public float LastBlow => 1f + Bonus(Talent.LastWord);
        public float ChargeTime => 1f / (1f + Bonus(Talent.QuickRunes));
        public float CircleSize => 1f + Bonus(Talent.WideCircle);
        public float FoodPower => 1f + Bonus(Talent.GoodStomach);

        float Bonus(Talent talent) => TalentInfo.Of(talent).At(RankOf(talent));

        // ---------------------------------------------------------------- aprender
        public void Gain(int experience)
        {
            if (experience <= 0 || IsAtTop) return;
            Experience += experience;
            int before = Level;
            while (!IsAtTop && Experience >= Needed)
            {
                Experience -= Needed;
                Level++;
            }
            if (IsAtTop) Experience = 0;
            Changed?.Invoke();
            if (Level > before) LeveledUp?.Invoke(Level - before);
        }

        /// <summary>Experiência por vencer uma criatura, conforme a diferença de nível.</summary>
        public int WorthOf(int experience, int enemyLevel) =>
            Level - enemyLevel > EasyGap ? (int)Math.Ceiling(experience * EasyShare) : experience;

        public bool CanLearn(Talent talent)
        {
            var info = TalentInfo.Of(talent);
            return Points > 0 && RankOf(talent) < TalentInfo.MaxRank && SpentIn(info.Branch) >= info.Needs;
        }

        public bool Learn(Talent talent)
        {
            if (!CanLearn(talent)) return false;
            ranks[(int)talent]++;
            Changed?.Invoke();
            return true;
        }

        /// <summary>Jogos salvos antes dos níveis começam do primeiro. Pontos que não fecham voltam para o jogador.</summary>
        public void Load(int level, int experience, int[] saved)
        {
            Level = Math.Clamp(level, 1, MaxLevel);
            Experience = IsAtTop ? 0 : Math.Clamp(experience, 0, Needed - 1);
            for (int i = 0; i < ranks.Length; i++) ranks[i] = saved != null && i < saved.Length ? Math.Clamp(saved[i], 0, TalentInfo.MaxRank) : 0;
            if (Points < 0) Array.Clear(ranks, 0, ranks.Length);
            Changed?.Invoke();
        }
    }
}
