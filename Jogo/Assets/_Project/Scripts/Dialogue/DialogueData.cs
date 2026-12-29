using System;
using System.Collections.Generic;
using EnchantedVale.Relations;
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
        [Tooltip("O rosto pequeno, do caderno.")]
        [SerializeField] Sprite portrait;
        [Tooltip("O retrato grande, da caixa de conversa. Vazio: a caixa mostra só o nome.")]
        [SerializeField] Sprite largePortrait;
        [SerializeField] Color nameColor = new(0.86f, 0.78f, 0.62f);
        [SerializeField, TextArea] string[] firstMeeting;
        [SerializeField, TextArea] string[] nextMeetings;
        [Tooltip("Substituem as próximas conversas conforme a relação cresce.")]
        [SerializeField, TextArea] string[] friendLines = Array.Empty<string>();
        [SerializeField, TextArea] string[] closeLines = Array.Empty<string>();
        [SerializeField] bool isPerson;
        [SerializeField] RelationLevel startingRelation;
        [Tooltip("Até onde a relação pode ir neste ponto da história.")]
        [SerializeField] RelationLevel relationLimit = RelationLevel.Close;
        [Tooltip("Altura da voz. 1: o tom de base; crianças acima, homens mais velhos abaixo.")]
        [SerializeField] float voice = 1f;
        [SerializeField] TimedLines[] timed = Array.Empty<TimedLines>();

        public string Id => id;
        public string SpeakerName => speakerName;
        public Sprite Portrait => portrait;
        public Sprite LargePortrait => largePortrait;
        public Color NameColor => nameColor;
        public bool IsPerson => isPerson;
        public float Voice => voice;
        public RelationLevel StartingRelation => startingRelation;
        public RelationLevel RelationLimit => relationLimit;

        /// <param name="isMeeting">Falso quando a fala não conta como primeiro encontro.</param>
        public IReadOnlyList<string> LinesFor(bool alreadyMet, float hour, RelationLevel relation, out bool isMeeting)
        {
            isMeeting = true;
            foreach (var option in timed)
            {
                if (!option.Includes(hour) || !(alreadyMet || option.beforeMeeting)) continue;
                isMeeting = false;
                return option.lines;
            }
            if (!alreadyMet) return firstMeeting;
            if (relation == RelationLevel.Close && closeLines.Length > 0) return closeLines;
            if (relation >= RelationLevel.Friend && friendLines.Length > 0) return friendLines;
            return nextMeetings.Length > 0 ? nextMeetings : firstMeeting;
        }
    }
}
