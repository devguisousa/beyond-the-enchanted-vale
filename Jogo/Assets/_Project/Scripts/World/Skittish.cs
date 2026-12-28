using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Bicho que foge voando quando alguém chega perto e volta quando o lugar fica quieto:
    /// passarinhos no chão, de dia, e morcegos pendurados nas grutas.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class Skittish : MonoBehaviour
    {
        const float FlightSeconds = 2.4f, QuietDistance = 6f, Climb = 2.6f, FlapFps = 13f, PeckEvery = 0.9f;
        const int FlightOrder = 30;

        [Tooltip("Parado. O segundo é o de atenção, quando o herói já está por perto.")]
        [SerializeField] Sprite[] rest;
        [SerializeField] Sprite[] fly;
        [SerializeField] GameTime time;
        [SerializeField] SpriteRenderer shadow;
        [SerializeField] float fear = 2f, alert = 3.2f, speed = 5f, awaySeconds = 14f;
        [Tooltip("Some à noite.")]
        [SerializeField] bool onlyByDay;

        SpriteRenderer image;
        Transform hero;
        Vector3 home;
        Vector2 course;
        float left = -1f, offset;
        int order;
        bool returning;

        /// <summary>No ar ou longe do lugar.</summary>
        public bool IsAway => left >= 0f;

        void Awake()
        {
            if (time == null) time = WorldAnchor.Time;
            image = GetComponent<SpriteRenderer>();
            home = transform.position;
            order = image.sortingOrder;
            offset = Random.value * 10f;
        }

        void Start() => hero = FindFirstObjectByType<PlayerController>().transform;

        void Update()
        {
            float distance = Vector2.Distance(hero.position, home);
            if (!IsAway) Rest(distance);
            else if (returning) Return();
            else Leave(distance);
        }

        bool Sleeps => onlyByDay && DayLighting.DarknessAt(time.Clock.Hour) > 0.4f;

        void Rest(float distance)
        {
            Show(!Sleeps);
            if (Sleeps) return;
            if (distance < fear)
            {
                TakeOff();
                return;
            }
            bool uneasy = distance < alert;
            // bica o chão de vez em quando; com gente por perto, levanta a cabeça
            float beat = (Time.time + offset) % PeckEvery / PeckEvery;
            image.sprite = rest[uneasy ? 1 : rest.Length > 2 && (int)((Time.time + offset) / PeckEvery) % 3 == 0 && beat < 0.5f ? 2 : 0];
            if (uneasy) image.flipX = hero.position.x < home.x == !onlyByDay;
        }

        void TakeOff()
        {
            left = Time.time;
            Vector2 away = home - hero.position;
            course = new Vector2(Mathf.Sign(away.x == 0f ? 1f : away.x) * Random.Range(0.8f, 1.1f), Random.Range(0.35f, 0.7f)).normalized;
            image.flipX = course.x < 0f;
            image.sortingOrder = FlightOrder;
            SoundPlayer.PlayAt(Sfx.Flutter, home, 0.8f);
        }

        void Leave(float distance)
        {
            float t = Time.time - left;
            if (t < FlightSeconds)
            {
                float pace = Mathf.Lerp(0.5f, 1f, t * 2f) * speed;
                transform.position += (Vector3)(course * (pace * Time.deltaTime)) + Vector3.up * (Climb * Mathf.Sin(t * 2f) * 0.3f * Time.deltaTime);
                Flap();
                if (shadow != null) shadow.enabled = false;
                return;
            }
            Show(false);
            if (t > awaySeconds && distance > QuietDistance && !Sleeps)
            {
                returning = true;
                transform.position = home + new Vector3(-Mathf.Sign(course.x) * 5f, 4.5f);
                Show(true);
            }
        }

        void Return()
        {
            image.flipX = home.x < transform.position.x;
            transform.position = Vector3.MoveTowards(transform.position, home, speed * 0.7f * Time.deltaTime);
            Flap();
            if (shadow != null) shadow.enabled = false;
            if (transform.position != home) return;
            returning = false;
            left = -1f;
            image.sortingOrder = order;
        }

        void Flap() => image.sprite = fly[(int)((Time.time + offset) * FlapFps) % fly.Length];

        void Show(bool visible)
        {
            image.enabled = visible;
            if (shadow != null) shadow.enabled = visible;
        }
    }
}
