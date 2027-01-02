using EnchantedVale.Player;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Passagem entre duas áreas do mapa: basta o herói andar até ela.</summary>
    [RequireComponent(typeof(Collider2D))]
    public sealed class MapPassage : MonoBehaviour
    {
        [SerializeField] Transform destination;
        [Tooltip("Para onde o herói olha ao chegar.")]
        [SerializeField] Vector2 arrivalLook = Vector2.up;
        [SerializeField] ScreenFader fader;

        void OnTriggerEnter2D(Collider2D other) => TryPass(other);

        // quem entra com os controles travados, como ao abrir a mochila correndo, passa assim que se mexer;
        // só com a entrada, ele atravessaria a passagem sem trocar de mapa
        void OnTriggerStay2D(Collider2D other) => TryPass(other);

        void TryPass(Collider2D other)
        {
            if (!other.TryGetComponent(out PlayerController player) || !player.CanAct) return;
            player.Lock();
            fader.FadeThrough(() =>
            {
                player.Teleport(destination.position, arrivalLook);
                return string.Empty;
            }, player.Unlock, quick: true);
        }
    }
}
