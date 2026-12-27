using System;
using UnityEngine;

namespace EnchantedVale.Items
{
    /// <summary>Inventário do herói e o item escolhido na barra rápida.</summary>
    public sealed class PlayerInventory : MonoBehaviour
    {
        public const int Capacity = 32;
        public const int HotbarSize = 8;

        [Serializable] struct StartingItem { public ItemData item; public int count; }

        [SerializeField] StartingItem[] startingItems;

        public Inventory Items { get; } = new(Capacity);
        public Wallet Wallet { get; } = new();
        public int SelectedIndex { get; private set; }
        public ItemStack Selected => Items[SelectedIndex];
        public event Action SelectionChanged;

        void Awake()
        {
            foreach (var s in startingItems) Items.Add(s.item, s.count);
        }

        public void Select(int index)
        {
            SelectedIndex = (index % HotbarSize + HotbarSize) % HotbarSize;
            SelectionChanged?.Invoke();
        }
    }
}
