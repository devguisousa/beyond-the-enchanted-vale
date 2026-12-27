using System;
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

        public Vector2 Position => transform.position;
        public bool IsOpen { get; private set; }
        /// <summary>A conversa acabou. O segundo valor diz se ela contou como encontro.</summary>
        public event Action<PlayerController, bool> Finished;

        void Awake() => prompt.enabled = false;

        public string HintFor(PlayerController player) => hint;

        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            IsOpen = true;
            player.Lock(Position);
            bool isMeeting = false;
            isMeeting = box.Open(dialogue, player.Story.Has(dialogue.Id), player, Position, () =>
            {
                IsOpen = false;
                if (isMeeting) player.Story.Add(dialogue.Id);
                player.Unlock();
                Finished?.Invoke(player, isMeeting);
            });
        }
    }
}
