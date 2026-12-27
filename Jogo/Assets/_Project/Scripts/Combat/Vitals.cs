using System;

namespace EnchantedVale.Combat
{
    /// <summary>Vida e energia do herói. A energia volta sozinha depois de um instante sem gastar.</summary>
    public sealed class Vitals
    {
        public const float MaxHealth = 100f, MaxEnergy = 100f;
        const float EnergyPerSecond = 24f, RestSeconds = 0.6f;

        float rest;

        public float Health { get; private set; } = MaxHealth;
        public float Energy { get; private set; } = MaxEnergy;
        public bool IsDown => Health <= 0f;
        public bool IsFull => Health >= MaxHealth && Energy >= MaxEnergy;

        public void Tick(float seconds)
        {
            rest -= seconds;
            if (rest <= 0f) Energy = Math.Min(MaxEnergy, Energy + EnergyPerSecond * seconds);
        }

        /// <summary>Sem energia suficiente, não gasta nada.</summary>
        public bool Spend(float energy)
        {
            if (Energy < energy) return false;
            Drain(energy);
            return true;
        }

        public void Drain(float energy)
        {
            Energy = Math.Max(0f, Energy - energy);
            rest = RestSeconds;
        }

        public void Hurt(float damage) => Health = Math.Max(0f, Health - damage);
        public void Heal(float amount) => Health = Math.Min(MaxHealth, Health + amount);
        public void Recover(float energy) => Energy = Math.Min(MaxEnergy, Energy + energy);

        public void Restore()
        {
            Health = MaxHealth;
            Energy = MaxEnergy;
        }
    }
}
