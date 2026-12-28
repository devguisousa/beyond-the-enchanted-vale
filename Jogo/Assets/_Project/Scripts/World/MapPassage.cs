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

        PlayerController inside;

        void OnTriggerEnter2D(Collider2D other)
        {
            if (other.TryGetComponent(out PlayerController player)) inside = player;
        }

        void OnTriggerExit2D(Collider2D other)
        {
            if (inside != null && other.gameObject == inside.gameObject) inside = null;
        }

        /// <summary>Quem entrou no meio de um golpe atravessa assim que ele acaba.</summary>
        void Update()
        {
            if (inside == null || !inside.CanAct) return;
            var player = inside;
            inside = null;
            player.Lock();
            fader.FadeThrough(() =>
            {
                player.Teleport(destination.position, arrivalLook);
                return string.Empty;
            }, player.Unlock, quick: true);
        }
    }
}
