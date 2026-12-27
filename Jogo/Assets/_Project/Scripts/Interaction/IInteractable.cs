using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.Interaction
{
    /// <summary>Algo com que o jogador pode interagir: pessoas, portas, placas.</summary>
    public interface IInteractable
    {
        Vector2 Position { get; }
        void SetHighlighted(bool highlighted);
        void Interact(PlayerController player);
    }
}
