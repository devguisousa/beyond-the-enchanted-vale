using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Baú que se abre uma vez só. O que já foi aberto fica no jogo salvo.</summary>
    public sealed class TreasureChest : MonoBehaviour, IInteractable
    {
        [Tooltip("Estável: vai para o jogo salvo.")]
        [SerializeField] string id;
        [SerializeField] int coins;
        [SerializeField] ItemData item;
        [SerializeField] int count;
        [SerializeField] string hint = "Abrir";
        [SerializeField] SpriteRenderer image;
        [SerializeField] Sprite opened;
        [SerializeField] SpriteRenderer prompt;

        public Vector2 Position => transform.position;

        void Awake() => prompt.enabled = false;

        /// <summary>Depois de carregar: o que já foi aberto aparece aberto.</summary>
        void Start()
        {
            var player = FindFirstObjectByType<PlayerController>();
            if (player.Story.Has(id)) image.sprite = opened;
        }

        public string HintFor(PlayerController player)
        {
            return player.Story.Has(id) ? null : hint;
        }

        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (!player.Inventory.Items.CanAdd(item, count))
            {
                player.Inventory.Warn("Mochila cheia.");
                return;
            }
            player.Story.Add(id);
            image.sprite = opened;
            SoundPlayer.Play(coins > 0 ? Sfx.Chest : Sfx.Pick);
            if (coins > 0) SoundPlayer.Play(Sfx.Coins);
            player.Inventory.Wallet.Add(coins);
            player.Inventory.Items.Add(item, count);
            player.Inventory.Announce(item, count, coins);
        }
    }
}
