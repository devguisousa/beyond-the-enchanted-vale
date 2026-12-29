using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Escada entre dois andares do mesmo lugar.</summary>
    public sealed class InnerStairs : MonoBehaviour, IInteractable
    {
        [SerializeField] Transform destination;
        [SerializeField] Vector2 look = Vector2.up;
        [SerializeField] string hint = "Descer";
        [Tooltip("Sem esta marca, a escada está tapada.")]
        [SerializeField] string needs;
        [SerializeField] SpriteRenderer prompt;

        public Vector2 Position => transform.position;
        void Awake() => prompt.enabled = false;
        public string HintFor(PlayerController player) => string.IsNullOrEmpty(needs) || player.Story.Has(needs) ? hint : null;
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            player.Lock();
            SoundPlayer.Play(Sfx.StepStone);
            WorldAnchor.Fader.FadeThrough(() =>
            {
                player.Teleport(destination.position, look);
                return string.Empty;
            }, player.Unlock, quick: true);
        }
    }
}
