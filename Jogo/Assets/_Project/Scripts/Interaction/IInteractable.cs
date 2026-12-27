using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.Interaction
{
    /// <summary>Algo com que o jogador pode interagir: pessoas, portas, placas, canteiros.</summary>
    public interface IInteractable
    {
        Vector2 Position { get; }
        /// <summary>O que o botão faz agora, para mostrar na tela. Nulo quando não há nada a fazer.</summary>
        string HintFor(PlayerController player);
        void SetHighlighted(bool highlighted);
        void Interact(PlayerController player);
    }
}
