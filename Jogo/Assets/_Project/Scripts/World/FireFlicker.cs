using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>Faz a luz do fogo tremer de leve.</summary>
    [RequireComponent(typeof(Light2D))]
    public sealed class FireFlicker : MonoBehaviour
    {
        [SerializeField] float amount = 0.12f;
        [SerializeField] float stepSeconds = 0.11f;

        Light2D fire;
        float baseIntensity, next;

        void Awake()
        {
            fire = GetComponent<Light2D>();
            baseIntensity = fire.intensity;
        }

        void Update()
        {
            if (Time.time < next) return;
            next = Time.time + stepSeconds;
            fire.intensity = baseIntensity * (1f + Random.Range(-amount, amount));
        }
    }
}
