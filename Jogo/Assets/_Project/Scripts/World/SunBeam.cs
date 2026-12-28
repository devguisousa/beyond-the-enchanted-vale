using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Raio de sol entre as copas: aparece no começo da manhã e no fim da tarde, quando a luz entra de lado.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class SunBeam : MonoBehaviour
    {
        [SerializeField] GameTime time;
        [Tooltip("Quando está mais forte.")]
        [SerializeField] float hour = 8f;
        [SerializeField] float spread = 2.2f;

        SpriteRenderer image;
        float seed;

        void Awake()
        {
            if (time == null) time = WorldAnchor.Time;
            image = GetComponent<SpriteRenderer>();
            seed = transform.position.x;
        }

        public static float StrengthAt(float now, float peak, float spread) => Mathf.Clamp01(1f - Mathf.Abs(now - peak) / spread);

        void Update()
        {
            float strength = StrengthAt(time.Clock.Hour, hour, spread) * (0.82f + 0.18f * Mathf.Sin(Time.time * 0.5f + seed));
            image.enabled = strength > 0.02f;
            image.color = new Color(1f, 1f, 1f, strength);
        }
    }
}
