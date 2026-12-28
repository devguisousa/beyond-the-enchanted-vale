using EnchantedVale.Player;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>Acende aos poucos quando o herói chega perto, e volta a dormir quando ele vai embora.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class NearGlow : MonoBehaviour
    {
        const float WakeSpeed = 1.8f, SleepSpeed = 0.5f;

        [Tooltip("Do apagado ao aceso.")]
        [SerializeField] Sprite[] frames;
        [SerializeField] Light2D glow;
        [Tooltip("Só aparece com a planta acesa.")]
        [SerializeField] SpriteRenderer sparks;
        [SerializeField] float near = 1.6f, far = 4f, asleep = 0.25f, strength = 1f;

        SpriteRenderer image;
        Transform hero;
        float seed;

        /// <summary>De 0, dormindo, a 1, acesa.</summary>
        public float Level { get; private set; }

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            seed = Random.value * 10f;
        }

        void Start() => hero = FindFirstObjectByType<PlayerController>().transform;

        void Update()
        {
            float wanted = Mathf.InverseLerp(far, near, Vector2.Distance(hero.position, transform.position));
            Level = Mathf.MoveTowards(Level, wanted, (wanted > Level ? WakeSpeed : SleepSpeed) * Time.deltaTime);
            float breath = 0.07f * Mathf.Sin(Time.time * 1.7f + seed);
            image.sprite = frames[Mathf.Clamp((int)((Level + breath) * frames.Length), 0, frames.Length - 1)];
            glow.intensity = strength * (Mathf.Lerp(asleep, 1f, Level) + breath);
            sparks.enabled = Level > 0.55f;
        }
    }
}
