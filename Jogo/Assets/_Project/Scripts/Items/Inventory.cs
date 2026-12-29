using System;

namespace EnchantedVale.Items
{
    public readonly struct ItemStack
    {
        public readonly ItemData Item;
        public readonly int Count;
        /// <summary>Quanto já gastou, em golpes ou bloqueios.</summary>
        public readonly int Wear;
        /// <summary>Qualidade dada na ferraria, de 0 a Quality.Max.</summary>
        public readonly int Level;

        public ItemStack(ItemData item, int count, int wear = 0, int level = 0)
        {
            Item = item;
            Count = count;
            Wear = wear;
            Level = level;
        }

        public bool IsEmpty => Item == null || Count <= 0;
        public int Endurance => IsEmpty ? 0 : Quality.Endurance(Item.Endurance, Level);
        public float Damage => IsEmpty ? 0f : Item.Damage * Quality.Damage(Level);
        /// <summary>Gasta até o fim: continua na mochila, mas não serve até ser consertada.</summary>
        public bool IsBroken => Endurance > 0 && Wear >= Endurance;
        /// <summary>De 1, nova, a 0, sem uso.</summary>
        public float Condition => Endurance == 0 ? 1f : Math.Max(0f, 1f - Wear / (float)Endurance);
        public string Name => IsEmpty ? string.Empty : Level > 0 ? $"{Item.DisplayName} +{Level}" : Item.DisplayName;
    }

    /// <summary>Espaços com itens empilhados. Regra pura, sem interface.</summary>
    public sealed class Inventory
    {
        readonly ItemStack[] slots;

        public Inventory(int capacity) => slots = new ItemStack[capacity];

        public event Action Changed;
        public int Capacity => slots.Length;
        public ItemStack this[int index] => slots[index];

        /// <summary>Troca todo o conteúdo de uma vez, ao carregar um jogo.</summary>
        public void Load(ItemStack[] stacks)
        {
            for (int i = 0; i < slots.Length; i++) slots[i] = i < stacks.Length ? stacks[i] : default;
            Changed?.Invoke();
        }

        public Inventory Copy()
        {
            var copy = new Inventory(slots.Length);
            copy.Load(slots);
            return copy;
        }

        public int CountOf(ItemData item)
        {
            int total = 0;
            foreach (var s in slots) if (s.Item == item) total += s.Count;
            return total;
        }

        public bool CanAdd(ItemData item, int count)
        {
            int room = 0;
            foreach (var s in slots) room += s.IsEmpty ? item.MaxStack : s.Item == item ? item.MaxStack - s.Count : 0;
            return room >= count;
        }

        /// <summary>Completa pilhas existentes antes de abrir espaço novo. Devolve o que não coube.</summary>
        public int Add(ItemData item, int count)
        {
            int left = Fill(item, count, onlyExisting: true);
            left = Fill(item, left, onlyExisting: false);
            if (left != count) Changed?.Invoke();
            return left;
        }

        /// <summary>Põe uma pilha sem perder o desgaste e a qualidade da peça. Devolve quantos não couberam.</summary>
        public int Add(ItemStack stack)
        {
            if (stack.IsEmpty) return 0;
            if (stack.Wear == 0 && stack.Level == 0) return Add(stack.Item, stack.Count);
            int free = Array.FindIndex(slots, s => s.IsEmpty);
            if (free < 0) return stack.Count;
            Replace(free, stack);
            return 0;
        }

        /// <summary>Passa parte de uma pilha, ou toda, para outro lugar. O que não couber fica. Devolve quantos passaram.</summary>
        public int Give(int index, Inventory other, int count)
        {
            var s = slots[index];
            count = Math.Min(count, s.Count);
            if (s.IsEmpty || count <= 0) return 0;
            int moved = count - other.Add(new ItemStack(s.Item, count, s.Wear, s.Level));
            if (moved > 0) RemoveAt(index, moved);
            return moved;
        }

        /// <summary>Tira de várias pilhas, se preciso. Sem o suficiente, não tira nada.</summary>
        public bool Remove(ItemData item, int count)
        {
            if (CountOf(item) < count) return false;
            for (int i = slots.Length - 1; i >= 0 && count > 0; i--)
            {
                if (slots[i].IsEmpty || slots[i].Item != item) continue;
                int taken = Math.Min(count, slots[i].Count);
                slots[i] = slots[i].Count == taken ? default : new ItemStack(item, slots[i].Count - taken);
                count -= taken;
            }
            Changed?.Invoke();
            return true;
        }

        public bool RemoveAt(int index, int count = 1)
        {
            var s = slots[index];
            if (s.IsEmpty || s.Count < count) return false;
            slots[index] = s.Count == count ? default : new ItemStack(s.Item, s.Count - count, s.Wear, s.Level);
            Changed?.Invoke();
            return true;
        }

        /// <summary>Troca a pilha de um espaço por outra: gastar, consertar e melhorar.</summary>
        public void Replace(int index, ItemStack stack)
        {
            slots[index] = stack;
            Changed?.Invoke();
        }

        /// <summary>Gasta uma arma ou um escudo. Devolve verdadeiro no golpe em que ela chega ao fim.</summary>
        public bool WearOut(int index, int amount = 1)
        {
            var s = slots[index];
            if (s.Endurance == 0 || s.IsBroken) return false;
            var worn = new ItemStack(s.Item, s.Count, Math.Min(s.Endurance, s.Wear + amount), s.Level);
            Replace(index, worn);
            return worn.IsBroken;
        }

        /// <summary>Move de um espaço para outro: junta se for o mesmo item, troca se não for.</summary>
        public void Move(int from, int to)
        {
            if (from == to || slots[from].IsEmpty) return;
            var (a, b) = (slots[from], slots[to]);
            if (a.Item == b.Item && b.Count < b.Item.MaxStack)
            {
                int moved = Math.Min(a.Count, b.Item.MaxStack - b.Count);
                slots[to] = new ItemStack(b.Item, b.Count + moved);
                slots[from] = a.Count == moved ? default : new ItemStack(a.Item, a.Count - moved);
            }
            else (slots[from], slots[to]) = (b, a);
            Changed?.Invoke();
        }

        int Fill(ItemData item, int count, bool onlyExisting)
        {
            for (int i = 0; i < slots.Length && count > 0; i++)
            {
                var s = slots[i];
                if (onlyExisting ? s.IsEmpty || s.Item != item : !s.IsEmpty) continue;
                int current = s.IsEmpty ? 0 : s.Count;
                int added = Math.Min(count, item.MaxStack - current);
                if (added <= 0) continue;
                slots[i] = new ItemStack(item, current + added);
                count -= added;
            }
            return count;
        }
    }
}
