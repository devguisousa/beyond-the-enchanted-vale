using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.Dialogue
{
    /// <summary>Falas de um personagem. Quem já conversou com quem é estado de jogo e não fica aqui.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Dialogue")]
    public sealed class DialogueData : ScriptableObject
    {
        [Tooltip("Estável: é ele que vai para o salvamento.")]
        [SerializeField] string id;
        [SerializeField] string speakerName;
        [SerializeField] Sprite portrait;
        [SerializeField, TextArea] string[] firstMeeting;
        [SerializeField, TextArea] string[] nextMeetings;

        public string Id => id;
        public string SpeakerName => speakerName;
        public Sprite Portrait => portrait;
        public IReadOnlyList<string> LinesFor(bool alreadyMet) => alreadyMet && nextMeetings.Length > 0 ? nextMeetings : firstMeeting;
    }
}
