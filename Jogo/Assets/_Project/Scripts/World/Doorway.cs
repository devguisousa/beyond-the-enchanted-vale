using EnchantedVale.Dialogue;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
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
        [Header("Horário, opcional")]
        [SerializeField] GameTime time;
        [SerializeField] float opensAt;
        [SerializeField] float closesAt = 24f;
        [Tooltip("O que se lê quando está fechada.")]
        [SerializeField] DialogueTrigger closedText;

        bool IsOpen => time == null || (time.Clock.Hour >= opensAt && time.Clock.Hour < closesAt);

        public Vector2 Position => transform.position;

        void Awake() => prompt.enabled = false;

        public string HintFor(PlayerController player) => IsOpen ? hint : closedText.HintFor(player);
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (!IsOpen)
            {
                closedText.Interact(player);
                return;
            }
            player.Lock();
            SoundPlayer.Play(Sfx.Door);
            fader.FadeThrough(() =>
            {
                player.Teleport(destination.position, arrivalLook);
                return string.Empty;
            }, player.Unlock, quick: true);
        }
    }
}
