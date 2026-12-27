using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Items;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Farming
{
    /// <summary>Os canteiros da casa: faz todos passarem de dia juntos.</summary>
    public sealed class Garden : MonoBehaviour
    {
        [SerializeField] GameTime time;
        [SerializeField] CropData[] crops;
        [SerializeField] SoilPlot[] plots;

        void OnEnable() => time.DayStarted += StartNewDay;
        void OnDisable() => time.DayStarted -= StartNewDay;

        public IReadOnlyList<SoilPlot> Plots => plots;
        public CropData CropForSeed(ItemData seed) => crops.FirstOrDefault(c => c.Seed == seed);

        void StartNewDay(int day)
        {
            foreach (var plot in plots) plot.StartNewDay();
        }
    }
}
