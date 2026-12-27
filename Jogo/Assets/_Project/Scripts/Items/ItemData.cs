using UnityEngine;

namespace EnchantedVale.Items
{
    public enum ItemKind { Material, Seed, WateringCan }

    /// <summary>Descrição de um item. O id é estável: é ele que vai para o salvamento.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Item")]
    public sealed class ItemData : ScriptableObject
    {
        [SerializeField] string id;
        [SerializeField] string displayName;
        [SerializeField, TextArea] string description;
        [SerializeField] Sprite icon;
        [SerializeField] ItemKind kind;
        [SerializeField, Min(1)] int maxStack = 99;
        [Tooltip("Quanto a banca paga por um. Zero: ela não compra.")]
        [SerializeField, Min(0)] int sellPrice;

        public string Id => id;
        public string DisplayName => displayName;
        public string Description => description;
        public Sprite Icon => icon;
        public ItemKind Kind => kind;
        public int MaxStack => maxStack;
        public int SellPrice => sellPrice;
    }
}
