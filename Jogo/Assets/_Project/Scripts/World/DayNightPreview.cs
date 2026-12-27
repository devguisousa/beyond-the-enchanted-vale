using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>
    /// Provisório: a tecla N alterna dia e noite. O ciclo de tempo do jogo ainda não
    /// foi definido.
    /// </summary>
    public sealed class DayNightPreview : MonoBehaviour
    {
        [SerializeField] Light2D ambient;
        [SerializeField] Color day = Color.white;
        [SerializeField] Color dusk = new(0.91f, 0.63f, 0.54f);
        [SerializeField] Color night = new(0.19f, 0.25f, 0.45f);
        [SerializeField] float transitionSeconds = 2.5f;

        NightGlow[] glows;
        float darkness;
        float target;

        void Start()
        {
            glows = FindObjectsByType<NightGlow>(FindObjectsSortMode.None);
            Apply(darkness);
        }

        void Update()
        {
            if (Keyboard.current != null && Keyboard.current.nKey.wasPressedThisFrame) target = target > 0.5f ? 0f : 1f;
            if (!Mathf.Approximately(darkness, target))
                Apply(Mathf.MoveTowards(darkness, target, Time.deltaTime / transitionSeconds));
        }

        /// <summary>0 = dia, 0,5 = entardecer, 1 = noite.</summary>
        public void SetImmediate(float value)
        {
            target = value;
            Apply(value);
        }

        void Apply(float value)
        {
            darkness = value;
            var tint = value < 0.5f ? Color.Lerp(day, dusk, value * 2f) : Color.Lerp(dusk, night, value * 2f - 1f);
            // a luz é multiplicada em espaço linear; sem converter, a noite sai clara demais
            ambient.color = tint.linear;
            float glow = Mathf.Clamp01((value - 0.35f) / 0.65f);
            foreach (var g in glows) g.Apply(glow);
        }
    }
}
