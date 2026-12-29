using EnchantedVale.Interaction;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Uma porta das casas de cura: do corredor para um quarto, ou de um quarto de volta.</summary>
    public sealed class CureDoor : MonoBehaviour, IInteractable
    {
        [SerializeField] CureRooms owner;
        [Tooltip("A porta no corredor, de 0 a 4. Negativo: é a saída de um quarto.")]
        [SerializeField] int door = -1;
        [SerializeField] string room;
        [SerializeField] SpriteRenderer prompt;

        public Vector2 Position => transform.position;
        public int Door => door;
        public string Room => room;
        void Awake() => prompt.enabled = false;
        public string HintFor(PlayerController player) => door < 0 ? "Sair" : "Abrir";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (door < 0) owner.Leave(room);
            else owner.Enter(door);
        }
    }
}
