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
        /// <summary>A relação com o herói subiu de nível nesta conversa.</summary>
        public event Action GotCloser;
        public DialogueData Dialogue => dialogue;

        void Awake() => prompt.enabled = false;

        public string HintFor(PlayerController player) => hint;

        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public int Day => box.Day;

        /// <summary>Falas avulsas, sem contar como conversa.</summary>
        public void Say(PlayerController player, string[] lines, Action onClosed)
        {
            IsOpen = true;
            player.Lock(Position);
            box.Show(dialogue, lines, player, Position, () =>
            {
                IsOpen = false;
                player.Unlock();
                onClosed?.Invoke();
            });
        }

        public void Interact(PlayerController player)
        {
            IsOpen = true;
            player.Lock(Position);
            bool isMeeting = false;
            isMeeting = box.Open(dialogue, player.Story.Has(dialogue.Id), player, Position, () =>
            {
                IsOpen = false;
                if (isMeeting) player.Story.Add(dialogue.Id);
                if (dialogue.IsPerson && player.Story.Has(dialogue.Id) && player.Relations.Talk(dialogue.Id, box.Day, dialogue.RelationLimit)) GotCloser?.Invoke();
                player.Unlock();
                Finished?.Invoke(player, isMeeting);
            });
        }
    }
}
