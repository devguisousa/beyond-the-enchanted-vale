using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Farming;
using EnchantedVale.Items;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>Encontra itens e plantas pelo id que está no jogo salvo.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Catalog")]
    public sealed class GameCatalog : ScriptableObject
    {
        [SerializeField] ItemData[] items;
        [SerializeField] CropData[] crops;
        [SerializeField] HeroAppearance[] appearances;

        public IReadOnlyList<HeroAppearance> Appearances => appearances;

        public ItemData Item(string id) => string.IsNullOrEmpty(id) ? null : items.FirstOrDefault(i => i.Id == id);
        public CropData Crop(string id) => string.IsNullOrEmpty(id) ? null : crops.FirstOrDefault(c => c.Id == id);
        /// <summary>Jogos salvos antes da escolha não têm aparência: usam a primeira.</summary>
        public HeroAppearance Appearance(string id) => appearances.FirstOrDefault(a => a.Id == id) ?? appearances[0];
    }
}
