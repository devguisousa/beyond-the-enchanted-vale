using System.Collections;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Deixa o objeto transparente enquanto o herói está atrás dele. A área é um colisor de gatilho.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class FadeWhenCovering : MonoBehaviour
    {
        const float FadedAlpha = 0.42f;
        const float Seconds = 0.18f;

        SpriteRenderer spriteRenderer;
        Coroutine fade;

        void Awake() => spriteRenderer = GetComponent<SpriteRenderer>();

        void OnTriggerEnter2D(Collider2D other)
        {
            if (other.TryGetComponent<PlayerController>(out _)) FadeTo(FadedAlpha);
        }

        void OnTriggerExit2D(Collider2D other)
        {
            if (other.TryGetComponent<PlayerController>(out _)) FadeTo(1f);
        }

        void FadeTo(float alpha)
        {
            if (!isActiveAndEnabled) return;
            if (fade != null) StopCoroutine(fade);
            fade = StartCoroutine(Fade(alpha));
        }

        IEnumerator Fade(float target)
        {
            var color = spriteRenderer.color;
            while (!Mathf.Approximately(color.a, target))
            {
                color.a = Mathf.MoveTowards(color.a, target, Time.deltaTime * (1f - FadedAlpha) / Seconds);
                spriteRenderer.color = color;
                yield return null;
            }
            fade = null;
        }
    }
}
