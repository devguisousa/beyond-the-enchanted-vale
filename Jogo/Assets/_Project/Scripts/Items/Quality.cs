namespace EnchantedVale.Items
{
    /// <summary>O que cada nível de qualidade muda em uma arma ou escudo. Regra pura.</summary>
    public static class Quality
    {
        public const int Max = 3;
        static readonly string[] Names = { "Comum", "Reforçada", "Temperada", "Obra-prima" };
        static readonly float[] DamageBy = { 1f, 1.2f, 1.45f, 1.75f }, EnduranceBy = { 1f, 1.25f, 1.6f, 2f };

        public static string Name(int level) => Names[Clamp(level)];
        public static float Damage(int level) => DamageBy[Clamp(level)];
        public static int Endurance(int basis, int level) => (int)System.Math.Round(basis * EnduranceBy[Clamp(level)]);

        // um jogo salvo pode trazer um número fora da tabela
        static int Clamp(int level) => System.Math.Clamp(level, 0, Max);
    }
}
