using System;
using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.Dialogue
{
    /// <summary>Falas que valem só em um horário, como depois que escurece.</summary>
    [Serializable]
    public struct TimedLines
    {
        public float fromHour, toHour;
        [Tooltip("Vale mesmo antes do primeiro encontro. Ele não conta como encontro.")]
        public bool beforeMeeting;
        [TextArea] public string[] lines;

        /// <summary>O horário pode passar da meia-noite.</summary>
        public readonly bool Includes(float hour) => fromHour <= toHour ? hour >= fromHour && hour < toHour : hour >= fromHour || hour < toHour;
    }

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
        [SerializeField] TimedLines[] timed = Array.Empty<TimedLines>();

        public string Id => id;
        public string SpeakerName => speakerName;
        public Sprite Portrait => portrait;

        /// <param name="isMeeting">Falso quando a fala não conta como primeiro encontro.</param>
        public IReadOnlyList<string> LinesFor(bool alreadyMet, float hour, out bool isMeeting)
        {
            isMeeting = true;
            foreach (var option in timed)
            {
                if (!option.Includes(hour) || !(alreadyMet || option.beforeMeeting)) continue;
                isMeeting = false;
                return option.lines;
            }
            return alreadyMet && nextMeetings.Length > 0 ? nextMeetings : firstMeeting;
        }
    }
}
