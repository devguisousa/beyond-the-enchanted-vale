using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Repete uma sequência de desenhos: pás do moinho, água e fumaça.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class SpriteLoop : MonoBehaviour
    {
        [SerializeField] Sprite[] frames;
        [SerializeField] float framesPerSecond = 5f;

        SpriteRenderer image;
        float time;

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            time = Random.value * frames.Length; // chaminés vizinhas não soltam fumaça juntas
        }

        void Update()
        {
            time = (time + Time.deltaTime * framesPerSecond) % frames.Length;
            image.sprite = frames[(int)time];
        }
    }
}
