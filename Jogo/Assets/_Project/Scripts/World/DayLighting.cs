using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>Luz do céu conforme a hora, e lampiões e janelas acesos quando escurece.</summary>
    public sealed class DayLighting : MonoBehaviour
    {
        [SerializeField] GameTime time;
        [SerializeField] Light2D ambient;
        [SerializeField] Color day = Color.white;
        [SerializeField] Color dusk = new(0.91f, 0.63f, 0.54f);
        [SerializeField] Color night = new(0.19f, 0.25f, 0.45f);

        [Header("Gruta")]
        [SerializeField] Transform viewer;
        [SerializeField] Rect[] caves;
        [SerializeField] Color caveTint = new(0.27f, 0.28f, 0.43f);
        [Tooltip("Luz fraca que acompanha o herói debaixo da terra.")]
        [SerializeField] Light2D lamp;

        // hora e escuridão: 0 = dia, 0,5 = amanhecer ou entardecer, 1 = noite
        static readonly (float hour, float darkness)[] Keys =
        {
            (0f, 1f), (4.5f, 1f), (5.75f, 0.5f), (7.25f, 0f), (17f, 0f), (18.75f, 0.5f), (20.25f, 1f), (24f, 1f)
        };

        NightGlow[] glows;
        float applied = -1f;
        bool underground;

        void Start()
        {
            FindGlows();
            lamp.enabled = false;
        }

        /// <summary>Uma região entrou ou saiu: os lampiões dela precisam saber que horas são.</summary>
        public void FindGlows()
        {
            glows = FindObjectsByType<NightGlow>(FindObjectsSortMode.None);
            applied = -1f;
        }

        void Update()
        {
            bool inside = System.Array.Exists(caves, c => c.Contains(viewer.position));
            if (inside != underground)
            {
                underground = inside;
                lamp.enabled = inside;
                applied = -1f;
            }
            if (inside)
            {
                lamp.shadowsEnabled = Settings.GameSettings.SunShadows;
                ambient.color = caveTint.linear;
                return;
            }
            float darkness = DarknessAt(time.Clock.Hour);
            // a mudança é lenta: só mexe nas luzes quando dá para notar
            if (Mathf.Abs(darkness - applied) > 0.004f || (darkness is 0f or 1f && darkness != applied)) Apply(darkness);
        }

        public static float DarknessAt(float hour)
        {
            for (int i = 1; i < Keys.Length; i++)
            {
                if (hour > Keys[i].hour) continue;
                var (a, b) = (Keys[i - 1], Keys[i]);
                return Mathf.Lerp(a.darkness, b.darkness, Mathf.InverseLerp(a.hour, b.hour, hour));
            }
            return 1f;
        }

        void Apply(float value)
        {
            applied = value;
            var tint = value < 0.5f ? Color.Lerp(day, dusk, value * 2f) : Color.Lerp(dusk, night, value * 2f - 1f);
            // a luz é multiplicada em espaço linear; sem converter, a noite sai clara demais
            ambient.color = tint.linear;
            float glow = Mathf.Clamp01((value - 0.35f) / 0.65f);
            foreach (var g in glows) g.Apply(glow);
        }
    }
}
