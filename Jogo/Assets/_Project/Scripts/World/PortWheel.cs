using EnchantedVale.Combat;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Uma das duas rodas do porto. Pode pedir a manivela, que fica do outro lado da jangada.</summary>
    public sealed class PortWheel : MonoBehaviour, IInteractable
    {
        [SerializeField] PortWater water;
        [SerializeField] bool first;
        [Tooltip("Sem esta marca, falta uma peça.")] [SerializeField] string needs;
        [SerializeField, TextArea] string missingText;
        [SerializeField] SpriteRenderer image, prompt;
        [SerializeField] Sprite bare, whole, turned;

        bool isTurned;
        public Vector2 Position => transform.position;

        void Start()
        {
            prompt.enabled = false;
            Show();
            WorldAnchor.Hero.Story.Changed += Show;
        }

        void OnDestroy()
        {
            if (WorldAnchor.Hero != null) WorldAnchor.Hero.Story.Changed -= Show;
        }

        bool IsWhole => string.IsNullOrEmpty(needs) || WorldAnchor.Hero.Story.Has(needs);
        void Show() => image.sprite = !IsWhole ? bare : isTurned ? turned : whole;

        public string HintFor(PlayerController player) => water.IsMoving ? null : "Girar a roda";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (water.IsMoving) return;
            if (!IsWhole)
            {
                SoundPlayer.Play(Sfx.Block, 0.6f);
                player.Inventory.Warn(missingText);
                return;
            }
            isTurned = !isTurned;
            Show();
            SoundPlayer.Play(Sfx.FarCreak);
            Noise.Make(transform.position, 9f);
            water.Turn(first);
        }
    }
}
