using System;
using EnchantedVale.Items;

namespace EnchantedVale.Shop
{
    public enum TradeResult { Done, NoCoins, NoRoom, NoItem }

    /// <summary>Regras de compra e venda. Nada muda pela metade: ou troca tudo, ou não troca nada.</summary>
    public static class Trade
    {
        public static TradeResult Buy(Inventory bag, Wallet wallet, ShopOffer offer, int count = 1)
        {
            if (wallet.Coins < offer.price * count) return TradeResult.NoCoins;
            if (!bag.CanAdd(offer.item, count)) return TradeResult.NoRoom;
            wallet.Spend(offer.price * count);
            bag.Add(offer.item, count);
            return TradeResult.Done;
        }

        /// <summary>Vende até a quantidade pedida. Devolve quantas saíram.</summary>
        public static int Sell(Inventory bag, Wallet wallet, ItemData item, int count = 1)
        {
            if (item.SellPrice <= 0) return 0;
            int sold = Math.Min(count, bag.CountOf(item));
            if (sold <= 0 || !bag.Remove(item, sold)) return 0;
            wallet.Add(item.SellPrice * sold);
            return sold;
        }
    }
}
