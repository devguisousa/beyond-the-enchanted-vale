using System.Collections;
using System.Linq;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Árvore ou construção que esconde o herói quando ele passa atrás. Continua inteira, com
    /// um recorte só em volta dele. A área é um colisor de gatilho.
    /// </summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class OpenAroundHero : MonoBehaviour
    {
        SpriteRenderer[] images;
        Coroutine closing;

        public bool IsOpen { get; private set; }

        // sombras ficam no chão e não escondem ninguém
        void Awake() => images = GetComponentsInChildren<SpriteRenderer>().Where(r => r.sortingOrder >= 0).ToArray();

        void OnTriggerEnter2D(Collider2D other)
        {
            if (!other.TryGetComponent<PlayerController>(out _)) return;
            if (closing != null) StopCoroutine(closing);
            closing = null;
            if (IsOpen) return;
            other.GetComponentInChildren<HeroCutout>().Cover();
            SetOpen(true);
        }

        void OnTriggerExit2D(Collider2D other)
        {
            if (!IsOpen || !isActiveAndEnabled || !other.TryGetComponent<PlayerController>(out _)) return;
            var cutout = other.GetComponentInChildren<HeroCutout>();
            cutout.Uncover();
            IsOpen = false;
            closing = StartCoroutine(CloseAfter(cutout));
        }

        IEnumerator CloseAfter(HeroCutout cutout)
        {
            float limit = Time.time + 0.3f;
            while (cutout.IsVisible && Time.time < limit) yield return null;
            SetOpen(false);
            closing = null;
        }

        void SetOpen(bool open)
        {
            IsOpen = open;
            foreach (var image in images) image.maskInteraction = open ? SpriteMaskInteraction.VisibleOutsideMask : SpriteMaskInteraction.None;
        }
    }
}
