using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Alguém parado na beira da tela, olhando. Some quando se chega perto, e nunca faz mais do que isso.
    /// Quem vê uma vez passa a olhar para as beiradas.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class Lurker : MonoBehaviour
    {
        const float Side = 8.4f, Notice = 5f, StaySeconds = 9f, FadeSeconds = 0.35f, ArriveSeconds = 2.5f, Opacity = 0.9f, BreathsPerSecond = 0.8f;

        [SerializeField] Sprite[] frames;
        [SerializeField] float shortWait = 70f, longWait = 170f;
        [Tooltip("De dia também: lugares em que a luz não chega.")]
        [SerializeField] bool anyHour;

        SpriteRenderer image;
        float next, since, alpha;
        bool leaving;

        public bool IsHere { get; private set; }

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            image.enabled = false;
        }

        void Start() => Wait();

        void Wait() => next = Time.time + Random.Range(shortWait, longWait);

        void Update()
        {
            if (!IsHere)
            {
                if (Time.time < next) return;
                bool dark = anyHour || DayLighting.DarknessAt(WorldAnchor.Time.Clock.Hour) > 0.6f;
                if (!dark || !WorldAnchor.Hero.CanAct || !WorldAnchor.Hero.Mind.AllowsLurker || !Appear()) next = Time.time + 5f;
                else WorldAnchor.Hero.Mind.Unsettle();
                return;
            }
            float toHero = WorldAnchor.Hero.transform.position.x - transform.position.x;
            image.flipX = toHero < 0f;
            image.sprite = frames[(int)(Time.time * BreathsPerSecond) % frames.Length];
            if (!leaving && (Time.time - since > StaySeconds || Vector2.Distance(WorldAnchor.Hero.transform.position, transform.position) < Notice))
            {
                leaving = true;
                SoundPlayer.PlayAt(Sfx.Whisper, transform.position, 0.7f);
            }
            alpha = Mathf.MoveTowards(alpha, leaving ? 0f : Opacity, Time.deltaTime / (leaving ? FadeSeconds : ArriveSeconds));
            image.color = new Color(1f, 1f, 1f, alpha);
            if (!leaving || alpha > 0f) return;
            IsHere = image.enabled = false;
            Wait();
        }

        /// <summary>Procura um lugar livre na beira da tela, de um lado ou do outro.</summary>
        public bool Appear()
        {
            Vector2 hero = WorldAnchor.Hero.transform.position;
            for (int i = 0; i < 12; i++)
            {
                var place = hero + new Vector2(Side * (Random.value < 0.5f ? -1f : 1f), Random.Range(-2.5f, 2.5f));
                bool taken = false;
                foreach (var thing in Physics2D.OverlapCircleAll(place, 0.6f)) taken |= !thing.isTrigger;
                if (taken) continue;
                transform.position = new Vector3(Mathf.Round(place.x * 32f) / 32f, Mathf.Round(place.y * 32f) / 32f);
                since = Time.time;
                alpha = 0f;
                leaving = false;
                IsHere = image.enabled = true;
                return true;
            }
            return false;
        }
    }
}
