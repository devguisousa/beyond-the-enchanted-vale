using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Porta: leva o herói para outro ponto da cena, com um escurecimento curto.</summary>
    public sealed class Doorway : MonoBehaviour, IInteractable
    {
        [SerializeField] string hint = "Entrar";
        [SerializeField] Transform destination;
        [Tooltip("Para onde o herói olha ao chegar.")]
        [SerializeField] Vector2 arrivalLook = Vector2.up;
        [SerializeField] ScreenFader fader;
        [SerializeField] SpriteRenderer prompt;

        public Vector2 Position => transform.position;

        void Awake() => prompt.enabled = false;

        public string HintFor(PlayerController player) => hint;
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            player.Lock();
            fader.FadeThrough(() =>
            {
                player.Teleport(destination.position, arrivalLook);
                return string.Empty;
            }, player.Unlock, quick: true);
        }
    }
}
