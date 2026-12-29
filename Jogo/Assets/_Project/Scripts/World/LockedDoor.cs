using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Porta trancada: abre com a chave certa e continua aberta no jogo salvo.</summary>
    public sealed class LockedDoor : MonoBehaviour, IInteractable
    {
        [SerializeField] ItemData key;
        [SerializeField] string mark;
        [SerializeField, TextArea] string lockedText;
        [SerializeField] Collider2D solid;
        [SerializeField] SpriteRenderer closed, opened, prompt;

        bool isOpen;

        public Vector2 Position => transform.position;

        void Start()
        {
            prompt.enabled = false;
            SetOpen(WorldAnchor.Hero.Story.Has(mark));
        }

        public string HintFor(PlayerController player) => isOpen ? null : "Abrir";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (player.Inventory.Items.CountOf(key) == 0)
            {
                SoundPlayer.Play(Sfx.Block, 0.6f);
                player.Inventory.Warn(lockedText);
                return;
            }
            player.Inventory.Items.Remove(key, 1);
            player.Story.Add(mark);
            SoundPlayer.Play(Sfx.Door);
            SetOpen(true);
        }

        void SetOpen(bool open)
        {
            isOpen = open;
            solid.enabled = closed.enabled = !open;
            opened.enabled = open;
        }
    }
}
