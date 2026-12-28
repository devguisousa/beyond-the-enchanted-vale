using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.Farming
{
    /// <summary>Um canteiro na cena. O botão planta, rega ou colhe, conforme o estado e o item na mão.</summary>
    public sealed class SoilPlot : MonoBehaviour, IInteractable
    {
        enum Action { None, Plant, Water, Harvest, BagFull }

        [SerializeField] SpriteRenderer soil;
        [SerializeField] SpriteRenderer plant;
        [SerializeField] SpriteRenderer selection;
        [SerializeField] Sprite drySoil;
        [SerializeField] Sprite wetSoil;
        [SerializeField] Sprite waterIcon;
        [SerializeField] Garden garden;

        public PlotState State { get; } = new();
        public Vector2 Position => transform.position;

        void Awake()
        {
            selection.enabled = false;
            Refresh();
        }

        public void SetHighlighted(bool highlighted) => selection.enabled = highlighted;

        public string HintFor(PlayerController player) => ActionFor(player.Inventory) switch
        {
            Action.Plant => "Plantar " + garden.CropForSeed(player.Inventory.Selected.Item).Harvest.DisplayName.ToLower(),
            Action.Water => "Regar",
            Action.Harvest => "Colher " + State.Crop.Harvest.DisplayName.ToLower(),
            Action.BagFull => "Mochila cheia",
            _ => null
        };

        public void Interact(PlayerController player)
        {
            var inventory = player.Inventory;
            switch (ActionFor(inventory))
            {
                case Action.Plant:
                    var seed = garden.CropForSeed(inventory.Selected.Item);
                    int slot = inventory.SelectedIndex;
                    player.Actions.Play(HeroAction.Plant, Position, () =>
                    {
                        State.Plant(seed);
                        player.Story.Add("Plantou");
                        SoundPlayer.Play(Sfx.Plant);
                        inventory.Items.RemoveAt(slot);
                        Refresh();
                    });
                    break;
                case Action.Water:
                    player.Actions.Play(HeroAction.Water, Position, () =>
                    {
                        State.Water();
                        player.Story.Add("Regou");
                        SoundPlayer.Play(Sfx.Water);
                        // com a animação ligada, a água já aparece no desenho
                        if (!GameSettings.ActionAnimations) FloatingIcon.Show(waterIcon, Position, falls: true);
                        Refresh();
                    });
                    break;
                case Action.Harvest:
                    var crop = State.TakeHarvest();
                    player.Story.Add("Colheu");
                    inventory.Items.Add(crop.Harvest, crop.HarvestCount);
                    if (crop.SeedsReturned > 0) inventory.Items.Add(crop.Seed, crop.SeedsReturned);
                    FloatingIcon.Show(crop.Harvest.Icon, Position);
                    player.Growth.Gain(crop.Experience);
                    SoundPlayer.Play(Sfx.Harvest);
                    break;
            }
            Refresh();
        }

        public void Load(CropData crop, int grownDays, bool watered)
        {
            State.Load(crop, grownDays, watered);
            Refresh();
        }

        public void StartNewDay()
        {
            State.StartNewDay();
            Refresh();
        }

        Action ActionFor(PlayerInventory inventory)
        {
            if (State.IsMature)
                return Fits(inventory.Items, State.Crop) ? Action.Harvest : Action.BagFull;
            var held = inventory.Selected;
            if (held.IsEmpty) return Action.None;
            if (State.IsEmpty) return held.Item.Kind == ItemKind.Seed && garden.CropForSeed(held.Item) != null ? Action.Plant : Action.None;
            return State.NeedsWater && held.Item.Kind == ItemKind.WateringCan ? Action.Water : Action.None;
        }

        /// <summary>Se cabem o legume e a semente que volta, os dois juntos.</summary>
        static bool Fits(Inventory bag, CropData crop)
        {
            var test = bag.Copy();
            return test.Add(crop.Harvest, crop.HarvestCount) == 0 && (crop.SeedsReturned <= 0 || test.Add(crop.Seed, crop.SeedsReturned) == 0);
        }

        void Refresh()
        {
            soil.sprite = State.Watered ? wetSoil : drySoil;
            plant.enabled = !State.IsEmpty;
            if (!State.IsEmpty) plant.sprite = State.Crop.StageSprite(State.GrownDays);
        }
    }
}
