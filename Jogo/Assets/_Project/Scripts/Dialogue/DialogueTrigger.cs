using System;
using System.Collections.Generic;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Relations;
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

        /// <summary>A história pode responder no lugar do texto de sempre. Verdadeiro quando ela assumiu.</summary>
        public static Func<DialogueTrigger, PlayerController, bool> Interceptor;
        /// <summary>A história espera por esta conversa agora? Quem interage dá preferência a ela.</summary>
        public static Func<DialogueTrigger, bool> Awaited { get; set; }
        /// <summary>O assunto do dia de alguém, pelo nome do arquivo de falas. Nulo: fala da vida, como sempre.</summary>
        public static Func<string, IReadOnlyList<string>> News { get; set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => (Interceptor, Awaited, News) = (null, null, null);

        const float PromptOverHero = 2.35f;

        Vector3 promptPlace;
        PlayerController viewer;

        void Awake()
        {
            if (box == null) box = FindFirstObjectByType<DialogueBox>();
            prompt.enabled = false;
            promptPlace = prompt.transform.localPosition;
        }

        public string HintFor(PlayerController player)
        {
            viewer = player;
            return hint;
        }

        /// <summary>Com o herói logo atrás, a tecla sobe para não cobrir o rosto dele.</summary>
        void LateUpdate()
        {
            if (!prompt.enabled) return;
            Vector2 offset = viewer.transform.position - transform.position;
            bool behind = Mathf.Abs(offset.x) < 0.8f && offset.y is > 0.1f and < 2.2f;
            prompt.transform.localPosition = behind ? new Vector3(promptPlace.x, Mathf.Round((offset.y + PromptOverHero) * 32f) / 32f) : promptPlace;
        }

        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public int Day => box.Day;

        /// <summary>Falas avulsas, sem contar como conversa.</summary>
        public void Say(PlayerController player, string[] lines, Action onClosed)
        {
            IsOpen = true;
            player.Lock(Position);
            box.Show(dialogue, lines, player, () =>
            {
                IsOpen = false;
                player.Unlock();
                onClosed?.Invoke();
            });
        }

        public void Interact(PlayerController player)
        {
            if (Interceptor != null && Interceptor(this, player)) return;
            IsOpen = true;
            player.Lock(Position);
            bool isMeeting = false;
            isMeeting = box.Open(dialogue, player.Story.Has(dialogue.Id), player, () =>
            {
                if (isMeeting) player.Story.Add(dialogue.Id);
                if (dialogue.IsPerson && player.Story.Has(dialogue.Id) && player.Relations.Talk(dialogue.Id, box.Day, dialogue.RelationLimit)) GotCloser?.Invoke();
                string thanks = TryGetComponent(out GiftReceiver gifts) ? gifts.Repay(player) : null;
                if (thanks == null) Close();
                else box.Show(dialogue, new[] { thanks }, player, Close);
            });

            void Close()
            {
                IsOpen = false;
                player.Unlock();
                Finished?.Invoke(player, isMeeting);
            }
        }
    }
}
