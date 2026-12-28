using EnchantedVale.Settings;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// As sombras no chão seguem o sol: compridas para um lado de manhã, curtas ao meio-dia, compridas para o outro à tarde.
    /// À noite, ficam só como um apoio leve sob as coisas.
    /// </summary>
    public sealed class SunShadows : MonoBehaviour
    {
        const float Sunrise = 5.5f, Sunset = 19.5f, StepHours = 0.1f, NightAlpha = 0.45f;

        [SerializeField] GameTime time;
        [SerializeField] SpriteRenderer[] shadows;

        Vector3[] places;
        float[] widths;
        float shown = -99f;
        bool wasOn;

        void Awake()
        {
            if (time == null) time = WorldAnchor.Time;
            places = new Vector3[shadows.Length];
            widths = new float[shadows.Length];
            for (int i = 0; i < shadows.Length; i++)
            {
                places[i] = shadows[i].transform.localPosition;
                widths[i] = shadows[i].sprite.bounds.size.x;
            }
        }

        /// <summary>De -1, ao nascer, a 1, ao se pôr. Zero ao meio-dia e à noite.</summary>
        public static float SlantAt(float hour) => hour <= Sunrise || hour >= Sunset ? 0f : Mathf.InverseLerp(Sunrise, Sunset, hour) * 2f - 1f;

        /// <summary>Quanto a sombra pesa: some um pouco no escuro.</summary>
        public static float WeightAt(float hour) => Mathf.Lerp(1f, NightAlpha, Mathf.Clamp01(DayLighting.DarknessAt(hour) * 1.4f - 0.4f));

        void Update()
        {
            float hour = time.Clock.Hour;
            bool on = GameSettings.SunShadows;
            if (Mathf.Abs(hour - shown) < StepHours && on == wasOn) return;
            shown = hour;
            wasOn = on;
            float weight = WeightAt(hour);
            // perto da noite, volta ao meio aos poucos, em vez de pular
            float slant = on ? SlantAt(hour) * weight : 0f;
            for (int i = 0; i < shadows.Length; i++)
            {
                if (shadows[i] == null) continue;
                float stretch = 1f + 0.45f * Mathf.Abs(slant);
                // o lado encostado na coisa fica no lugar: só a ponta cresce
                float shift = slant * widths[i] * 0.24f;
                var t = shadows[i].transform;
                t.localScale = new Vector3(stretch, 1f, 1f);
                t.localPosition = places[i] + new Vector3(Mathf.Round(shift * 32f) / 32f, 0f);
                shadows[i].color = new Color(1f, 1f, 1f, on ? weight : 1f);
            }
        }
    }
}
