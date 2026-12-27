using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.Dialogue
{
    /// <summary>Uma conversa em andamento: qual fala, quantas letras já apareceram. Sem interface nem cena.</summary>
    public sealed class DialogueSession
    {
        readonly IReadOnlyList<string> lines;
        readonly float lettersPerSecond;
        float letters;

        public DialogueSession(IReadOnlyList<string> lines, float lettersPerSecond)
        {
            this.lines = lines;
            this.lettersPerSecond = lettersPerSecond;
        }

        public int LineIndex { get; private set; }
        public bool IsFinished => LineIndex >= lines.Count;
        public string Line => IsFinished ? string.Empty : lines[LineIndex];
        public int VisibleLetters => Mathf.Min((int)letters, Line.Length);
        public bool LineComplete => VisibleLetters >= Line.Length;

        public void Tick(float deltaTime)
        {
            if (!LineComplete) letters += deltaTime * lettersPerSecond;
        }

        /// <summary>Primeiro aperto completa a fala; o seguinte passa para a próxima.</summary>
        public void Next()
        {
            if (IsFinished) return;
            if (!LineComplete)
            {
                letters = Line.Length;
                return;
            }
            LineIndex++;
            letters = 0f;
        }
    }
}
