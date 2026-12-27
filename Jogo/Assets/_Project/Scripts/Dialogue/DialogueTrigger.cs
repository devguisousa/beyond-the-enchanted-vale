using EnchantedVale.Interaction;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.Dialogue
{
    /// <summary>Abre um texto ao interagir: conversa com um NPC, placa ou objeto para examinar.</summary>
    public sealed class DialogueTrigger : MonoBehaviour, IInteractable
    {
        [SerializeField] DialogueData dialogue;
        [SerializeField] string hint = "Conversar";
        [SerializeField] SpriteRenderer prompt;
        [SerializeField] DialogueBox box;

        // provisório: passa para o salvamento quando ele existir
        bool alreadyMet;

        public Vector2 Position => transform.position;
        public bool IsOpen { get; private set; }

        void Awake() => prompt.enabled = false;

        public string HintFor(PlayerController player) => hint;

        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            IsOpen = true;
            player.Lock(Position);
            box.Open(dialogue, alreadyMet, Position, () =>
            {
                IsOpen = false;
                alreadyMet = true;
                player.Unlock();
            });
        }
    }
}
