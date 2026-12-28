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
        float goal = 1f;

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
            goal = alpha;
            enabled = true;
        }

        // desligado, não gasta nada: há milhares de árvores. O gatilho continua avisando
        void Update()
        {
            var color = spriteRenderer.color;
            color.a = Mathf.MoveTowards(color.a, goal, Time.deltaTime * (1f - FadedAlpha) / Seconds);
            spriteRenderer.color = color;
            if (Mathf.Approximately(color.a, goal)) enabled = false;
        }
    }
}
