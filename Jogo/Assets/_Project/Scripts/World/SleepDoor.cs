using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Porta da casa. Por enquanto só serve para dormir; o interior vem depois.</summary>
    public sealed class SleepDoor : MonoBehaviour, IInteractable
    {
        [SerializeField] GameTime time;
        [SerializeField] ScreenFader fader;
        [SerializeField] SaveManager saves;
        [SerializeField] SpriteRenderer prompt;

        public Vector2 Position => transform.position;

        void Awake() => prompt.enabled = false;

        public string HintFor(PlayerController player) => "Dormir até amanhecer";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            player.Lock();
            fader.FadeThrough(() =>
            {
                time.SleepUntilMorning();
                bool saved = saves.Save();
                return $"Dia {time.Clock.Day}\n" + (saved ? "Jogo salvo" : "Não foi possível salvar");
            }, player.Unlock);
        }
    }
}
