using System;

namespace EnchantedVale.Combat
{
    /// <summary>Barra de especial: enche lutando, e um bloqueio no momento certo enche mais.</summary>
    public sealed class SpecialGauge
    {
        public const float Max = 100f, PerHit = 7f, PerBlock = 24f, PerHurt = 5f;

        public float Value { get; private set; }
        public bool IsFull => Value >= Max;

        public void Add(float amount) => Value = Math.Min(Max, Value + amount);

        /// <summary>Só gasta quando está cheia.</summary>
        public bool Use()
        {
            if (!IsFull) return false;
            Value = 0f;
            return true;
        }

        public void Clear() => Value = 0f;
    }
}
