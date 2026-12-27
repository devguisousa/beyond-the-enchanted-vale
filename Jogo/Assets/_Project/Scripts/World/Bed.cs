using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Dormir leva à manhã seguinte e salva o jogo.</summary>
    public sealed class Bed : MonoBehaviour, IInteractable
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
