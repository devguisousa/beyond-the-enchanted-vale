using System.Linq;
using EnchantedVale.Farming;
using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>Encontra itens e plantas pelo id que está no jogo salvo.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Catalog")]
    public sealed class GameCatalog : ScriptableObject
    {
        [SerializeField] ItemData[] items;
        [SerializeField] CropData[] crops;

        public ItemData Item(string id) => string.IsNullOrEmpty(id) ? null : items.FirstOrDefault(i => i.Id == id);
        public CropData Crop(string id) => string.IsNullOrEmpty(id) ? null : crops.FirstOrDefault(c => c.Id == id);
    }
}
