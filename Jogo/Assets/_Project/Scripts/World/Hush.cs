using EnchantedVale.Combat;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Lugar em que o som some e volta. Enquanto se ouve o passo, um anel claro aparece no chão a cada um. No silêncio, o anel não vem,
    /// a tinta fecha a beira da tela e corre atrás de quem anda. Quem para, não é achado.
    /// </summary>
    public sealed class Hush : MonoBehaviour
    {
        const float Grace = 0.25f, Behind = 3.2f, InkSpeed = 5.6f, Caught = 0.55f, StepSeconds = 0.3f, RingSeconds = 0.36f, Moving = 0.6f;

        [SerializeField] Rect zone;
        [SerializeField] Vector2 loudSeconds = new(3.2f, 4.6f);
        [SerializeField] float warnSeconds = 0.7f, quietSeconds = 2.6f, damage = 10f;
        [Tooltip("Para onde volta quem a tinta alcança. Vazio: só machuca.")]
        [SerializeField] Transform back;
        [SerializeField] SpriteRenderer edge, ink, ring;
        [SerializeField] Sprite[] inkFrames, ringFrames;
        [Tooltip("Começa ligado. O do salão só liga na luta.")]
        [SerializeField] bool runs = true;

        PlayerController hero;
        MusicDirector music;
        Vector2 last;
        float clock, loud, moved, step, ringStart = -9f;
        bool inside, isBusy;

        public bool IsSilent { get; private set; }
        public bool Runs { get => runs; set { runs = value; if (!value) Quit(); } }

        void Start()
        {
            hero = WorldAnchor.Hero;
            music = FindFirstObjectByType<MusicDirector>();
            edge.enabled = ink.enabled = ring.enabled = false;
            last = hero.transform.position;
        }

        void OnDisable() => Quit();

        void Quit()
        {
            if (IsSilent) SoundPlayer.Muted = false;
            IsSilent = inside = false;
            clock = 0f;
            if (edge != null) edge.enabled = ink.enabled = ring.enabled = false;
        }

        void Update()
        {
            Vector2 here = hero.transform.position;
            float speed = Time.deltaTime > 0f ? Vector2.Distance(here, last) / Time.deltaTime : 0f;
            Vector2 way = here - last;
            last = here;
            if (!runs || !zone.Contains(here))
            {
                if (inside) Quit();
                return;
            }
            if (!inside)
            {
                inside = true;
                clock = 0f;
                loud = Random.Range(loudSeconds.x, loudSeconds.y);
            }
            if (!hero.CanAct && !isBusy && hero.IsLocked) return; // conversa e pausa não contam
            clock += Time.deltaTime;
            bool walks = speed > Moving && speed < 30f;
            if (!IsSilent)
            {
                Rings(here, walks);
                Edge(Mathf.Clamp01((clock - loud + warnSeconds) / warnSeconds) * 0.45f);
                if (clock < loud) return;
                Set(true);
            }
            else
            {
                Edge(0.92f);
                Chase(here, walks, way);
                if (clock < quietSeconds) return;
                Set(false);
            }
        }

        void Set(bool silent)
        {
            IsSilent = SoundPlayer.Muted = silent;
            clock = moved = 0f;
            ring.enabled = ink.enabled = false;
            if (silent) music.Hush(quietSeconds);
            else loud = Random.Range(loudSeconds.x, loudSeconds.y);
        }

        void Edge(float strength)
        {
            var eye = Camera.main.transform.position;
            edge.enabled = strength > 0.01f;
            edge.transform.position = new Vector3(eye.x, eye.y, edge.transform.position.z);
            edge.color = new Color(1f, 1f, 1f, strength);
        }

        void Rings(Vector2 here, bool walks)
        {
            if (walks && (step += Time.deltaTime) > StepSeconds)
            {
                step = 0f;
                ringStart = Time.time;
                ring.transform.position = here;
            }
            float t = (Time.time - ringStart) / RingSeconds;
            ring.enabled = t < 1f;
            if (ring.enabled) ring.sprite = ringFrames[(int)(t * ringFrames.Length)];
        }

        void Chase(Vector2 here, bool walks, Vector2 way)
        {
            if (!walks) return;
            moved += Time.deltaTime;
            if (moved < Grace) return;
            if (!ink.enabled)
            {
                ink.enabled = true;
                ink.transform.position = here - way.normalized * Behind;
            }
            ink.sprite = inkFrames[(int)(Time.time * 9f) % inkFrames.Length];
            ink.transform.position = Vector2.MoveTowards(ink.transform.position, here, InkSpeed * Time.deltaTime);
            if (isBusy || Vector2.Distance(ink.transform.position, here) > Caught) return;
            ink.enabled = false;
            moved = -0.6f;
            if (back == null)
            {
                hero.GetComponent<HeroCombat>().TakeHit(damage, here - way, heavy: true);
                return;
            }
            isBusy = true;
            hero.Lock();
            WorldAnchor.Fader.FadeThrough(() =>
            {
                hero.Teleport(back.position, Vector2.up);
                last = hero.transform.position;
                return string.Empty;
            }, () =>
            {
                hero.Unlock();
                hero.GetComponent<HeroCombat>().TakeHit(damage, transform.position, heavy: false);
                isBusy = false;
                if (inside) Set(false);
            }, quick: true);
        }
    }
}
