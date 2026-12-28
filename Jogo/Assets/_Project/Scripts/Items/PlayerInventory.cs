using System;
using EnchantedVale.Saving;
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
        [Tooltip("No lugar de startingItems, quando se joga a história.")]
        [SerializeField] StartingItem[] storyItems;
        [Tooltip("Só no modo de teste: o que na história ainda vai ser encontrado.")]
        [SerializeField] StartingItem[] testItems;

        public Inventory Items { get; } = new(Capacity);
        public Wallet Wallet { get; } = new();
        public int SelectedIndex { get; private set; }
        public ItemStack Selected => Items[SelectedIndex];
        public event Action SelectionChanged;
        /// <summary>Algo entrou na mochila durante o jogo: item, quantidade e moedas.</summary>
        public event Action<ItemData, int, int> Received;
        /// <summary>Um recado curto para o jogador.</summary>
        public event Action<string> Warned;

        void Awake()
        {
            // na história, o resto é encontrado: regador no barril, espada e escudo no baú do pai
            if (GameSession.IsStory)
            {
                foreach (var s in storyItems) Items.Add(s.item, s.count);
                return;
            }
            foreach (var s in startingItems) Items.Add(s.item, s.count);
            foreach (var s in testItems) Items.Add(s.item, s.count);
        }

        public void Warn(string message) => Warned?.Invoke(message);
        public void Announce(ItemData item, int count, int coins = 0) => Received?.Invoke(item, count, coins);

        /// <summary>O melhor item de um tipo que ainda serve, ou -1. Empatados, vale o primeiro.</summary>
        public int FindUsable(ItemKind kind)
        {
            int best = -1;
            for (int i = 0; i < Items.Capacity; i++)
                if (!Items[i].IsEmpty && Items[i].Item.Kind == kind && !Items[i].IsBroken && (best < 0 || Items[i].Item.Tier > Items[best].Item.Tier)) best = i;
            return best;
        }

        public void Select(int index)
        {
            SelectedIndex = (index % HotbarSize + HotbarSize) % HotbarSize;
            SelectionChanged?.Invoke();
        }
    }
}
