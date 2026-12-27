namespace EnchantedVale.Combat
{
    public enum GuardResult
    {
        /// <summary>Sem defesa: o golpe entra inteiro.</summary>
        None,
        /// <summary>Escudo erguido: reduz o dano e gasta energia.</summary>
        Held,
        /// <summary>No momento certo: anula o dano e abre o inimigo.</summary>
        Precise,
        /// <summary>No momento certo contra um golpe forte: desequilibra por mais tempo.</summary>
        Impact,
        /// <summary>A energia acabou: a defesa cede.</summary>
        Broken
    }

    /// <summary>As três formas de bloqueio, decididas pelo tempo entre erguer o escudo e o golpe.</summary>
    public static class Guard
    {
        public const float PreciseSeconds = 0.2f;
        const float DamageLet = 0.25f, EnergyPerDamage = 1.1f;

        public static GuardResult Resolve(bool raised, bool facing, float raisedSeconds, bool heavy, float damage, float energy)
        {
            if (!raised || !facing) return GuardResult.None;
            if (raisedSeconds <= PreciseSeconds) return heavy ? GuardResult.Impact : GuardResult.Precise;
            return energy >= EnergyCost(damage) ? GuardResult.Held : GuardResult.Broken;
        }

        public static float EnergyCost(float damage) => damage * EnergyPerDamage;

        public static float DamageAfter(GuardResult result, float damage) => result switch
        {
            GuardResult.Precise or GuardResult.Impact => 0f,
            GuardResult.Held => damage * DamageLet,
            _ => damage
        };

        /// <summary>Quanto tempo o inimigo fica aberto.</summary>
        public static float StunSeconds(GuardResult result) => result switch
        {
            GuardResult.Precise => 1.1f,
            GuardResult.Impact => 2.2f,
            _ => 0f
        };
    }
}
