using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Sinal que sobe da criatura: fraqueza, resistência ou golpe em cheio.</summary>
    public sealed class AffinityMark : MonoBehaviour
    {
        const float Seconds = 0.8f, Rise = 0.5f;

        SpriteRenderer image;
        Vector3 from;
        float start;

        public static void Show(EffectLibrary library, DamageKind kind, bool weak, Vector3 position) =>
            Show(library, (weak ? library.weakMarks : library.resistMarks)[(int)kind], position);

        public static void Show(EffectLibrary library, Sprite sign, Vector3 position)
        {
            var mark = new GameObject("Affinity Mark").AddComponent<AffinityMark>();
            mark.image = mark.gameObject.AddComponent<SpriteRenderer>();
            mark.image.sprite = sign;
            mark.image.sharedMaterial = library.material;
            mark.image.sortingOrder = 30;
            mark.from = position;
            mark.start = Time.time;
            mark.Update();
        }

        void Update()
        {
            float t = (Time.time - start) / Seconds;
            if (t >= 1f)
            {
                Destroy(gameObject);
                return;
            }
            // sobe rápido e para; some nos últimos instantes
            Vector3 place = from + Vector3.up * (Rise * (1f - (1f - t) * (1f - t)));
            transform.position = new Vector3(Mathf.Round(place.x * 32f) / 32f, Mathf.Round(place.y * 32f) / 32f);
            image.color = new Color(1f, 1f, 1f, Mathf.Clamp01((1f - t) * 4f));
        }
    }
}
