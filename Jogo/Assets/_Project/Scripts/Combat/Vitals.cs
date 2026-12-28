using System;

namespace EnchantedVale.Combat
{
    /// <summary>Vida e energia do herói. A energia volta sozinha depois de um instante sem gastar.</summary>
    public sealed class Vitals
    {
        const float EnergyPerSecond = 24f, RestSeconds = 0.6f;

        float rest;

        public float MaxHealth { get; private set; }
        public float MaxEnergy { get; private set; }
        public float Health { get; private set; }
        public float Energy { get; private set; }
        public bool IsDown => Health <= 0f;
        public bool IsFull => Health >= MaxHealth && Energy >= MaxEnergy;

        public Vitals(float maxHealth = 100f, float maxEnergy = 100f)
        {
            Health = MaxHealth = maxHealth;
            Energy = MaxEnergy = maxEnergy;
        }

        /// <summary>Muda os limites. O que aumentou já vem cheio.</summary>
        public void Resize(float maxHealth, float maxEnergy)
        {
            if (!IsDown) Health = Math.Clamp(Health + maxHealth - MaxHealth, 1f, maxHealth);
            Energy = Math.Clamp(Energy + maxEnergy - MaxEnergy, 0f, maxEnergy);
            MaxHealth = maxHealth;
            MaxEnergy = maxEnergy;
        }

        public void Tick(float seconds)
        {
            rest -= seconds;
            if (rest <= 0f) Energy = Math.Min(MaxEnergy, Energy + EnergyPerSecond * seconds);
        }

        /// <summary>Sem energia suficiente, não gasta nada.</summary>
        public bool Spend(float energy)
        {
            // o que não custa nada também não atrasa a volta da energia
            if (energy <= 0f) return true;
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

        /// <summary>Depois de carregar. Ninguém volta caído.</summary>
        public void Load(float health, float energy)
        {
            Health = Math.Clamp(health, 1f, MaxHealth);
            Energy = Math.Clamp(energy, 0f, MaxEnergy);
        }

        public void Restore()
        {
            Health = MaxHealth;
            Energy = MaxEnergy;
        }
    }
}
