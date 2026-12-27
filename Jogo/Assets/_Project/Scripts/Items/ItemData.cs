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
        [SerializeField] Sprite icon;
        [SerializeField] ItemKind kind;
        [SerializeField, Min(1)] int maxStack = 99;

        public string Id => id;
        public string DisplayName => displayName;
        public Sprite Icon => icon;
        public ItemKind Kind => kind;
        public int MaxStack => maxStack;
    }
}
