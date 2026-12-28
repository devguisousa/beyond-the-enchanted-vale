using System;
using EnchantedVale.Items;

namespace EnchantedVale.Forge
{
    public enum ForgeResult { Done, NoCoins, NoIngredients, NoRoom, NotNeeded }

    /// <summary>Regras da ferraria. Nada muda pela metade: ou o trabalho sai inteiro, ou nada é gasto.</summary>
    public static class Smithing
    {
        const float WornOut = 0.5f;

        public static bool CanWorkOn(ItemStack stack) => !stack.IsEmpty && stack.Item.IsForged;

        public static ForgeResult Check(Inventory bag, Wallet wallet, ForgeCost cost)
        {
            foreach (var part in cost.ingredients) if (bag.CountOf(part.item) < part.count) return ForgeResult.NoIngredients;
            return wallet.Coins < cost.coins ? ForgeResult.NoCoins : ForgeResult.Done;
        }

        /// <summary>Derreter ou fabricar.</summary>
        public static ForgeResult Make(Inventory bag, Wallet wallet, ForgeRecipe recipe)
        {
            var result = Check(bag, wallet, recipe.cost);
            if (result != ForgeResult.Done) return result;
            // ensaia em uma cópia: o que é gasto pode abrir o espaço que falta
            var trial = bag.Copy();
            foreach (var part in recipe.cost.ingredients) trial.Remove(part.item, part.count);
            if (trial.Add(recipe.result, 1) > 0) return ForgeResult.NoRoom;
            Pay(bag, wallet, recipe.cost);
            bag.Add(recipe.result, 1);
            return ForgeResult.Done;
        }

        /// <summary>Sobe um nível de qualidade. A peça volta inteira.</summary>
        public static ForgeResult Improve(Inventory bag, Wallet wallet, int index, ForgeData forge)
        {
            var stack = bag[index];
            if (!CanWorkOn(stack) || stack.Level >= Quality.Max) return ForgeResult.NotNeeded;
            var cost = forge.Upgrades[stack.Level];
            var result = Check(bag, wallet, cost);
            if (result != ForgeResult.Done) return result;
            Pay(bag, wallet, cost);
            bag.Replace(index, new ItemStack(stack.Item, stack.Count, 0, stack.Level + 1));
            return ForgeResult.Done;
        }

        public static ForgeCost RepairCost(ItemStack stack, ForgeData forge)
        {
            float missing = 1f - stack.Condition;
            return new ForgeCost
            {
                coins = (int)Math.Ceiling(forge.RepairCoins * missing * (1f + stack.Level * 0.5f)),
                ingredients = missing > WornOut ? new[] { new Ingredient { item = forge.RepairMetal, count = 1 } } : Array.Empty<Ingredient>()
            };
        }

        public static ForgeResult Repair(Inventory bag, Wallet wallet, int index, ForgeData forge)
        {
            var stack = bag[index];
            if (!CanWorkOn(stack) || stack.Endurance == 0 || stack.Wear == 0) return ForgeResult.NotNeeded;
            var cost = RepairCost(stack, forge);
            var result = Check(bag, wallet, cost);
            if (result != ForgeResult.Done) return result;
            Pay(bag, wallet, cost);
            bag.Replace(index, new ItemStack(stack.Item, stack.Count, 0, stack.Level));
            return ForgeResult.Done;
        }

        static void Pay(Inventory bag, Wallet wallet, ForgeCost cost)
        {
            foreach (var part in cost.ingredients) bag.Remove(part.item, part.count);
            wallet.Spend(cost.coins);
        }
    }
}
