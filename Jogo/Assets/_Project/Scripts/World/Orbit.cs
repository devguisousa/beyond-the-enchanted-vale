using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Mariposa que dá voltas tortas em torno de uma luz.</summary>
    public sealed class Orbit : MonoBehaviour
    {
        [SerializeField] float radius = 0.45f, speed = 2.6f;

        Vector3 center;
        float seed;

        void Awake()
        {
            center = transform.localPosition;
            seed = Random.value * 20f;
        }

        void Update()
        {
            float t = Time.time * speed + seed, wide = radius * (0.7f + 0.5f * Mathf.PerlinNoise(t * 0.4f, seed));
            transform.localPosition = center + new Vector3(Mathf.Round(Mathf.Cos(t) * wide * 32f) / 32f, Mathf.Round(Mathf.Sin(t * 1.3f) * wide * 0.6f * 32f) / 32f);
        }
    }
}
