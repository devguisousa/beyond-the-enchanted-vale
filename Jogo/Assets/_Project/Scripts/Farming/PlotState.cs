namespace EnchantedVale.Farming
{
    /// <summary>Estado de um canteiro. Cresce um dia por vez, e só se foi regado.</summary>
    public sealed class PlotState
    {
        public CropData Crop { get; private set; }
        public int GrownDays { get; private set; }
        public bool Watered { get; private set; }

        public bool IsEmpty => Crop == null;
        public bool IsMature => !IsEmpty && GrownDays >= Crop.DaysToGrow;
        public bool NeedsWater => !IsEmpty && !IsMature && !Watered;

        public bool Plant(CropData crop)
        {
            if (!IsEmpty) return false;
            Crop = crop;
            GrownDays = 0;
            return true;
        }

        public bool Water()
        {
            if (!NeedsWater) return false;
            Watered = true;
            return true;
        }

        /// <summary>Esvazia o canteiro e devolve o que estava maduro, ou nulo.</summary>
        public CropData TakeHarvest()
        {
            if (!IsMature) return null;
            var crop = Crop;
            Crop = null;
            GrownDays = 0;
            Watered = false;
            return crop;
        }

        public void Load(CropData crop, int grownDays, bool watered)
        {
            Crop = crop;
            GrownDays = crop == null ? 0 : grownDays;
            Watered = crop != null && watered;
        }

        public void StartNewDay()
        {
            if (!IsEmpty && !IsMature && Watered) GrownDays++;
            Watered = false;
        }
    }
}
