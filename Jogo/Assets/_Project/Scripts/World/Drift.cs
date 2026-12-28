using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Névoa que desliza de lado, sem emenda: o desenho se repete na largura dele.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class Drift : MonoBehaviour
    {
        [SerializeField] float speed = 0.2f, span = 10f;

        Vector3 home;

        void Awake() => home = transform.position;

        void Update() => transform.position = home + Vector3.right * (Mathf.Round(Mathf.Repeat(Time.time * speed, span) * 32f) / 32f);
    }
}
