using System;
using System.Collections.Generic;
using UnityEngine;
using Random = UnityEngine.Random;

namespace EnchantedVale.World
{
    /// <summary>
    /// Bicho pequeno que anda e cisca perto do seu lugar, e corre quando alguém chega perto.
    /// Não tem corpo físico: antes de cada trecho, confere se o caminho está livre.
    /// </summary>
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
        [Tooltip("O mais longe que vai do seu lugar, mesmo perseguido.")]
        [SerializeField] float leash = 3f;

        const float EscapeStep = 0.6f, BodyRadius = 0.12f;
        // foge para o lado oposto; se não der, vai abrindo para os lados
        static readonly float[] EscapeAngles = { 0f, 35f, -35f, 70f, -70f, 105f, -105f };

        readonly List<RaycastHit2D> hits = new();
        ContactFilter2D solids;
        SpriteRenderer image;
        Vector2 home, target;
        float until;
        bool walking, pecking;

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            home = target = transform.position;
            solids = ContactFilter2D.noFilter;
            solids.useTriggers = false;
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
                var escape = Escape(position, player.position, home, leash, p => IsClear(position, p));
                walking = escape.HasValue;
                target = escape ?? position;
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
            if (walking)
            {
                target = home + Random.insideUnitCircle * range;
                walking = IsClear(transform.position, target);
            }
            pecking = Random.value < 0.6f;
            until = Time.time + Random.Range(1f, 3.5f);
        }

        bool IsClear(Vector2 from, Vector2 to)
        {
            var path = to - from;
            return Physics2D.CircleCast(from, BodyRadius, path, solids, hits, path.magnitude) == 0;
        }

        /// <summary>Próximo ponto da fuga, dentro do quintal e por caminho livre. Nulo se está encurralado.</summary>
        public static Vector2? Escape(Vector2 position, Vector2 threat, Vector2 home, float leash, Func<Vector2, bool> isClear)
        {
            var away = position - threat;
            away = away.sqrMagnitude > 0.001f ? away.normalized : Vector2.right;
            foreach (float angle in EscapeAngles)
            {
                float radians = angle * Mathf.Deg2Rad, sin = Mathf.Sin(radians), cos = Mathf.Cos(radians);
                var step = position + new Vector2(away.x * cos - away.y * sin, away.x * sin + away.y * cos) * EscapeStep;
                if ((step - home).sqrMagnitude <= leash * leash && isClear(step)) return step;
            }
            return null;
        }
    }
}
