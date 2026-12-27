using EnchantedVale.Dialogue;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>Permite conversar com um NPC.</summary>
    public sealed class NpcTalker : MonoBehaviour, IInteractable
    {
        [SerializeField] DialogueData dialogue;
        [SerializeField] SpriteRenderer prompt;
        [SerializeField] DialogueBox box;

        // provisório: passa para o sistema de relacionamentos e salvamento quando existir
        bool alreadyMet;

        public Vector2 Position => transform.position;
        public bool IsTalking { get; private set; }

        void Awake() => prompt.enabled = false;

        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            IsTalking = true;
            player.Lock(Position);
            box.Open(dialogue, alreadyMet, Position, () =>
            {
                IsTalking = false;
                alreadyMet = true;
                player.Unlock();
            });
        }
    }
}
