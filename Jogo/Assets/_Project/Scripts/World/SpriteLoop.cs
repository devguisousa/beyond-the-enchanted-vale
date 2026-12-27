using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Repete uma sequência de desenhos: água, plantas ao vento, pás do moinho e fumaça.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class SpriteLoop : MonoBehaviour
    {
        [SerializeField] Sprite[] frames;
        [SerializeField] float framesPerSecond = 5f;
        [Tooltip("Atraso por unidade na horizontal, como vento passando. Zero: todos juntos. Negativo: cada um no seu tempo.")]
        [SerializeField] float wave = -1f;

        SpriteRenderer image;
        float offset;
        int shown = -1;

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            // soma inteira de ciclos, para o resto da divisão nunca ser negativo
            offset = wave < 0f ? Random.value * frames.Length : frames.Length * 100 - transform.position.x * wave;
        }

        void Update()
        {
            int frame = (int)((Time.time * framesPerSecond + offset) % frames.Length);
            if (frame == shown) return;
            shown = frame;
            image.sprite = frames[frame];
        }
    }
}
