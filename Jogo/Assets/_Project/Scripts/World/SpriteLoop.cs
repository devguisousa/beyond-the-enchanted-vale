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

        // empurrada por quem passa: por um instante, balança mais depressa e se inclina um pixel
        const float StirSeconds = 0.55f, StirSpeed = 3.5f;
        float stirredAt = -9f, hurry, push;
        Vector3 home;
        bool leaning;

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            // soma inteira de ciclos, para o resto da divisão nunca ser negativo
            offset = wave < 0f ? Random.value * frames.Length : frames.Length * 100 - transform.position.x * wave;
        }

        public void Stir(float direction)
        {
            if (Time.time - stirredAt > StirSeconds)
            {
                stirredAt = Time.time;
                if (!leaning) home = transform.localPosition;
                leaning = true;
            }
            push = direction < 0f ? -1f : 1f;
        }

        void Lean()
        {
            float t = (Time.time - stirredAt) / StirSeconds;
            hurry += Time.deltaTime * StirSpeed;
            leaning = t < 1f;
            float sway = leaning ? Mathf.Round(Mathf.Cos(t * 9f) * (1f - t) * 2f * push) / 32f : 0f;
            transform.localPosition = home + Vector3.right * sway;
        }

        void Update()
        {
            if (leaning) Lean();
            int frame = (int)(((Time.time + hurry) * framesPerSecond + offset) % frames.Length);
            if (frame == shown) return;
            shown = frame;
            image.sprite = frames[frame];
        }
    }
}
