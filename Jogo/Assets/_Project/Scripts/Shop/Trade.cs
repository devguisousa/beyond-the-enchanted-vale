using EnchantedVale.Items;

namespace EnchantedVale.Shop
{
    public enum TradeResult { Done, NoCoins, NoRoom, NoItem }

    /// <summary>Fecha negócio. Nada muda pela metade: ou troca a cesta inteira, ou não troca nada.</summary>
    public static class Trade
    {
        public static TradeResult Buy(Inventory bag, Wallet wallet, Basket basket)
        {
            if (basket.IsEmpty) return TradeResult.NoItem;
            if (wallet.Coins < basket.Total) return TradeResult.NoCoins;
            // ensaia em uma cópia: produtos diferentes disputam os mesmos espaços
            var trial = bag.Copy();
            foreach (var line in basket.Lines) if (trial.Add(line.Item, line.Count) > 0) return TradeResult.NoRoom;

            wallet.Spend(basket.Total);
            foreach (var line in basket.Lines) bag.Add(line.Item, line.Count);
            basket.Clear();
            return TradeResult.Done;
        }

        public static TradeResult Sell(Inventory bag, Wallet wallet, Basket basket)
        {
            if (basket.IsEmpty) return TradeResult.NoItem;
            foreach (var line in basket.Lines) if (bag.CountOf(line.Item) < line.Count) return TradeResult.NoItem;
            foreach (var line in basket.Lines) bag.Remove(line.Item, line.Count);
            wallet.Add(basket.Total);
            basket.Clear();
            return TradeResult.Done;
        }
    }
}
