using UnityEngine;

namespace EnchantedVale.Dialogue
{
    /// <summary>Movimento do retrato: troca suave de expressão e um balanço de um pixel enquanto fala. Sem interface nem cena.</summary>
    public sealed class PortraitMotion
    {
        const float FadeSeconds = 0.12f, BobSeconds = 0.13f;

        float talking;

        /// <summary>Quanto da expressão nova já aparece, de 0 a 1.</summary>
        public float Fade { get; private set; } = 1f;
        /// <summary>Quantos pixels o retrato sobe agora.</summary>
        public int Lift => (int)(talking / BobSeconds) % 2;

        public void ChangeFace() => Fade = 0f;

        /// <summary>Começa outra conversa: sem sobra da anterior.</summary>
        public void Reset()
        {
            Fade = 1f;
            talking = 0f;
        }

        public void Tick(float deltaTime, bool isTalking)
        {
            Fade = Mathf.Min(1f, Fade + deltaTime / FadeSeconds);
            talking = isTalking ? talking + deltaTime : 0f; // ao terminar a fala, volta ao lugar
        }
    }
}
