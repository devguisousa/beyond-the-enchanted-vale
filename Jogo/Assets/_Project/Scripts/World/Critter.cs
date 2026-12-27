using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Bicho pequeno que anda e cisca perto do seu lugar, e corre quando alguém chega perto.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class Critter : MonoBehaviour
    {
        [Tooltip("Parado, passo e ciscando. O desenho olha para a esquerda.")]
        [SerializeField] Sprite[] frames;
        [SerializeField] Transform player;
        [SerializeField] GameTime time;
        [SerializeField] float range = 1.4f;
        [SerializeField] float walkSpeed = 0.6f;
        [SerializeField] float runSpeed = 2.4f;
        [SerializeField] float fearDistance = 1f;

        SpriteRenderer image;
        Vector2 home, target;
        float until;
        bool walking, pecking;

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            home = target = transform.position;
            until = Time.time + Random.value * 2f;
        }

        void Update()
        {
            image.enabled = DayLighting.DarknessAt(time.Clock.Hour) < 0.45f; // ao anoitecer, vão dormir
            if (!image.enabled) return;

            Vector2 position = transform.position;
            Vector2 away = position - (Vector2)player.position;
            bool scared = away.sqrMagnitude < fearDistance * fearDistance;
            if (scared)
            {
                target = position + (away.sqrMagnitude > 0.001f ? away.normalized : Vector2.right);
                walking = true;
            }
            else if (walking ? (target - position).sqrMagnitude < 0.01f : Time.time > until) ChooseNext();

            if (walking)
            {
                float speed = scared ? runSpeed : walkSpeed;
                transform.position = Vector2.MoveTowards(position, target, speed * Time.deltaTime);
                image.flipX = target.x > position.x;
                image.sprite = frames[(int)(Time.time * speed * 8f) % 2];
            }
            else image.sprite = frames[pecking && Time.time % 0.7f < 0.4f ? 2 : 0];
        }

        void ChooseNext()
        {
            walking = !walking;
            if (walking) target = home + Random.insideUnitCircle * range;
            pecking = Random.value < 0.6f;
            until = Time.time + Random.Range(1f, 3.5f);
        }
    }
}
