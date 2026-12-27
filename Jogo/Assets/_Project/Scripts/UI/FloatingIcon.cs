using System.Collections;
using UnityEngine;

namespace EnchantedVale.UI
{
    /// <summary>Ícone que aparece, se move um pouco e some: confirma regar e colher.</summary>
    public sealed class FloatingIcon : MonoBehaviour
    {
        const float Seconds = 0.7f;

        public static void Show(Sprite icon, Vector2 position, bool falls = false)
        {
            var go = new GameObject("Floating Icon");
            go.transform.position = position + Vector2.up * (falls ? 1f : 0.4f);
            var renderer = go.AddComponent<SpriteRenderer>();
            renderer.sprite = icon;
            renderer.sortingOrder = 20;
            go.AddComponent<FloatingIcon>().StartCoroutine(Animate(renderer, falls ? -0.75f : 0.9f));
        }

        static IEnumerator Animate(SpriteRenderer renderer, float distance)
        {
            Vector3 start = renderer.transform.position;
            for (float t = 0f; t < 1f; t += Time.deltaTime / Seconds)
            {
                float eased = 1f - (1f - t) * (1f - t);
                renderer.transform.position = start + Vector3.up * (distance * (distance < 0f ? t * t : eased));
                renderer.color = new Color(1f, 1f, 1f, Mathf.Clamp01((1f - t) * 2.5f));
                yield return null;
            }
            Destroy(renderer.gameObject);
        }
    }
}
