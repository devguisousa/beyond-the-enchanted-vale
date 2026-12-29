using System.Collections;
using EnchantedVale.Combat;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>A comporta da cripta. Com a água alta, o fosso e o corredor ficam fechados. Com ela baixa, dá para andar por baixo.</summary>
    public sealed class WaterLevel : MonoBehaviour, IInteractable
    {
        const float DrainSeconds = 1.8f;

        static WaterLevel current;

        [Tooltip("Existe enquanto a água está baixa.")]
        [SerializeField] string mark;
        [SerializeField] SpriteRenderer[] high, low;
        [SerializeField] Collider2D[] barriers;
        [SerializeField] Rect pool;
        [SerializeField] SpriteRenderer wheel, prompt;
        [SerializeField] Sprite wheelHigh, wheelLow;

        bool isBusy;
        public static bool IsHigh => current != null && !current.isLow;
        bool isLow;

        /// <summary>Este ponto está debaixo d'água agora?</summary>
        public static bool Covers(Vector2 point) => IsHigh && current.pool.Contains(point);
        public Vector2 Position => transform.position;

        void Awake()
        {
            current = this;
            prompt.enabled = false;
        }

        void OnDestroy()
        {
            if (current == this) current = null;
        }

        void Start()
        {
            // a água só segura quem não é dela
            foreach (var drowned in FindObjectsByType<Drowned>(FindObjectsSortMode.None))
                foreach (var barrier in barriers) Physics2D.IgnoreCollision(drowned.GetComponent<Collider2D>(), barrier);
            Set(WorldAnchor.Hero.Story.Has(mark));
        }

        public string HintFor(PlayerController player) => isBusy ? null : "Girar a roda";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (isBusy) return;
            // ninguém fica preso no fundo quando ela sobe
            if (isLow) player.Story.Remove(mark);
            else player.Story.Add(mark);
            SoundPlayer.Play(Sfx.FarCreak);
            Noise.Make(transform.position, 9f);
            StartCoroutine(Change(!isLow));
        }

        IEnumerator Change(bool toLow)
        {
            isBusy = true;
            SoundPlayer.PlayAt(Sfx.Whirlpool, pool.center);
            wheel.sprite = toLow ? wheelLow : wheelHigh;
            if (!toLow) foreach (var barrier in barriers) barrier.enabled = true;
            for (float t = 0f; t < 1f; t += Time.deltaTime / DrainSeconds)
            {
                Fade(toLow ? 1f - t : t);
                yield return null;
            }
            Set(toLow);
            isBusy = false;
        }

        void Set(bool toLow)
        {
            isLow = toLow;
            wheel.sprite = toLow ? wheelLow : wheelHigh;
            Fade(toLow ? 0f : 1f);
            foreach (var barrier in barriers) barrier.enabled = !toLow;
        }

        // em degraus: água não some como fumaça
        void Fade(float amount)
        {
            float step = Mathf.Ceil(amount * 5f) / 5f;
            foreach (var image in high) image.color = new Color(1f, 1f, 1f, step);
            foreach (var image in low) image.color = new Color(1f, 1f, 1f, 1f - step);
        }
    }
}
