using System;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Vida e energia do herói. O fôlego (esquiva, escudo, arco) volta logo. O que a magia gasta é cansaço: volta devagar,
    /// e quem quiser mais descansa, come ou bebe algo.
    /// </summary>
    public sealed class Vitals
    {
        const float EnergyPerSecond = 18f, RestSeconds = 0.6f, MagicRestSeconds = 1.5f;
        /// <summary>Quanto tempo leva para a magia devolver a energia inteira, em qualquer nível.</summary>
        const float MagicRefillSeconds = 18f;

        float rest, magicRest;

        /// <summary>A parte da energia que a magia gastou e ainda não voltou.</summary>
        public float Fatigue { get; private set; }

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
            Fatigue = Math.Min(Fatigue, maxEnergy - Energy);
        }

        public void Tick(float seconds)
        {
            rest -= seconds;
            magicRest -= seconds;
            if (magicRest <= 0f) Fatigue = Math.Max(0f, Fatigue - MaxEnergy / MagicRefillSeconds * seconds);
            if (rest <= 0f) Energy = Math.Max(Energy, Math.Min(MaxEnergy - Fatigue, Energy + EnergyPerSecond * seconds));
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

        /// <summary>Como Spend, mas o que sai demora a voltar.</summary>
        public bool Cast(float energy)
        {
            if (!Spend(energy)) return false;
            Fatigue = Math.Min(MaxEnergy - Energy, Fatigue + energy);
            magicRest = MagicRestSeconds;
            return true;
        }

        public void Drain(float energy)
        {
            Energy = Math.Max(0f, Energy - energy);
            rest = RestSeconds;
        }

        public void Hurt(float damage) => Health = Math.Max(0f, Health - damage);
        public void Heal(float amount) => Health = Math.Min(MaxHealth, Health + amount);
        public void Recover(float energy)
        {
            Energy = Math.Min(MaxEnergy, Energy + energy);
            Fatigue = Math.Max(0f, Fatigue - energy);
        }

        /// <summary>Depois de carregar. Ninguém volta caído.</summary>
        public void Load(float health, float energy)
        {
            Health = Math.Clamp(health, 1f, MaxHealth);
            Energy = Math.Clamp(energy, 0f, MaxEnergy);
            Fatigue = MaxEnergy - Energy;
        }

        public void Restore()
        {
            Health = MaxHealth;
            Energy = MaxEnergy;
            Fatigue = 0f;
        }
    }
}
