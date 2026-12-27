using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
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
            Action.BagFull => "Inventário cheio",
            _ => null
        };

        public void Interact(PlayerController player)
        {
            var inventory = player.Inventory;
            switch (ActionFor(inventory))
            {
                case Action.Plant:
                    State.Plant(garden.CropForSeed(inventory.Selected.Item));
                    inventory.Items.RemoveAt(inventory.SelectedIndex);
                    break;
                case Action.Water:
                    State.Water();
                    FloatingIcon.Show(waterIcon, Position, falls: true);
                    break;
                case Action.Harvest:
                    var crop = State.TakeHarvest();
                    inventory.Items.Add(crop.Harvest, crop.HarvestCount);
                    if (crop.SeedsReturned > 0) inventory.Items.Add(crop.Seed, crop.SeedsReturned);
                    FloatingIcon.Show(crop.Harvest.Icon, Position);
                    break;
            }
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
                return inventory.Items.CanAdd(State.Crop.Harvest, State.Crop.HarvestCount) ? Action.Harvest : Action.BagFull;
            var held = inventory.Selected;
            if (held.IsEmpty) return Action.None;
            if (State.IsEmpty) return held.Item.Kind == ItemKind.Seed && garden.CropForSeed(held.Item) != null ? Action.Plant : Action.None;
            return State.NeedsWater && held.Item.Kind == ItemKind.WateringCan ? Action.Water : Action.None;
        }

        void Refresh()
        {
            soil.sprite = State.Watered ? wetSoil : drySoil;
            plant.enabled = !State.IsEmpty;
            if (!State.IsEmpty) plant.sprite = State.Crop.StageSprite(State.GrownDays);
        }
    }
}
