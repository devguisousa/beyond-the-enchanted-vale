using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Farming
{
    /// <summary>Uma planta: semente, colheita e tempo para crescer.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Crop")]
    public sealed class CropData : ScriptableObject
    {
        [Tooltip("Estável: é ele que vai para o salvamento.")]
        [SerializeField] string id;
        [SerializeField] ItemData seed;
        [SerializeField] ItemData harvest;
        [SerializeField, Min(1)] int harvestCount = 2;
        [Tooltip("Sementes devolvidas ao colher.")]
        [SerializeField, Min(0)] int seedsReturned = 1;
        [Tooltip("Dias regados até amadurecer.")]
        [SerializeField, Min(1)] int daysToGrow = 3;
        [Tooltip("Da semente à planta madura.")]
        [SerializeField] Sprite[] stages;

        public string Id => id;
        public ItemData Seed => seed;
        public ItemData Harvest => harvest;
        /// <summary>Quem espera mais aprende mais.</summary>
        public int Experience => 2 + DaysToGrow * 2;
        public int HarvestCount => harvestCount;
        public int SeedsReturned => seedsReturned;
        public int DaysToGrow => daysToGrow;

        /// <summary>A última imagem só aparece quando está pronta para colher.</summary>
        public Sprite StageSprite(int grownDays)
        {
            int last = stages.Length - 1;
            return stages[grownDays >= daysToGrow ? last : Mathf.Min(last - 1, grownDays * last / daysToGrow)];
        }
    }
}
