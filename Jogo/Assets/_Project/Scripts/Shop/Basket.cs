using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Items;

namespace EnchantedVale.Shop
{
    public readonly struct BasketLine
    {
        public readonly ItemData Item;
        public readonly int Price;
        public readonly int Count;

        public BasketLine(ItemData item, int price, int count)
        {
            Item = item;
            Price = price;
            Count = count;
        }

        public int Total => Price * Count;
    }

    /// <summary>O que foi separado para comprar ou vender, antes de fechar negócio.</summary>
    public sealed class Basket
    {
        readonly List<BasketLine> lines = new();

        public IReadOnlyList<BasketLine> Lines => lines;
        public int Total => lines.Sum(l => l.Total);
        public bool IsEmpty => lines.Count == 0;
        public int CountOf(ItemData item) => lines.Where(l => l.Item == item).Sum(l => l.Count);

        public void Add(ItemData item, int price, int count)
        {
            if (count <= 0) return;
            int index = lines.FindIndex(l => l.Item == item);
            if (index < 0) lines.Add(new BasketLine(item, price, count));
            else lines[index] = new BasketLine(item, price, lines[index].Count + count);
        }

        public void Remove(ItemData item) => lines.RemoveAll(l => l.Item == item);
        public void Clear() => lines.Clear();
    }
}
