using System;

namespace EnchantedVale.Items
{
    /// <summary>As moedas do herói.</summary>
    public sealed class Wallet
    {
        public const int StartingCoins = 30;

        public int Coins { get; private set; } = StartingCoins;
        public event Action Changed;

        public void Load(int coins) => Set(Math.Max(0, coins));
        public void Add(int amount) => Set(Coins + Math.Max(0, amount));

        public bool Spend(int amount)
        {
            if (amount < 0 || amount > Coins) return false;
            Set(Coins - amount);
            return true;
        }

        void Set(int coins)
        {
            Coins = coins;
            Changed?.Invoke();
        }
    }
}
