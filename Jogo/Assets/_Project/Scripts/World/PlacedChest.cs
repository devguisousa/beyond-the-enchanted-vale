using System.Linq;
using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Shop;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Um baú colocado pelo herói.</summary>
    public sealed class PlacedChest : MonoBehaviour, IInteractable
    {
        [SerializeField] SpriteRenderer prompt;

        public PlacedChests Owner { get; set; }
        public Inventory Items { get; } = new(HomeChest.Capacity);
        public bool IsEmpty => Enumerable.Range(0, Items.Capacity).All(i => Items[i].IsEmpty);
        public Vector2 Position => transform.position;

        void Awake() => prompt.enabled = false;
        public string HintFor(PlayerController player) => "Abrir baú";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            SoundPlayer.Play(Sfx.Chest);
            FindFirstObjectByType<StorageWindow>().Open(Items, player, () => Owner.PickUp(this));
        }
    }
}
