using EnchantedVale.Combat;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Marca, letra ou porta que só a luz mostra. Pode guardar que já foi vista, e aí continua aparecendo de leve.</summary>
    public sealed class Revealed : MonoBehaviour
    {
        const float FadeSpeed = 1.8f, Memory = 0.45f;

        [SerializeField] SpriteRenderer image;
        [Tooltip("Opcional: guardada na história quando a luz mostra por inteiro.")]
        [SerializeField] string mark;

        float shown;

        public bool IsClear => shown > 0.9f;

        void Start() => Paint();

        void Update()
        {
            bool isLit = HeroLight.Reaches(transform.position);
            bool isKnown = !string.IsNullOrEmpty(mark) && WorldAnchor.Hero.Story.Has(mark);
            shown = Mathf.MoveTowards(shown, isLit ? 1f : isKnown ? Memory : 0f, FadeSpeed * Time.deltaTime);
            Paint();
            if (isLit && IsClear && !isKnown && !string.IsNullOrEmpty(mark)) WorldAnchor.Hero.Story.Add(mark);
        }

        void Paint() => image.color = new Color(1f, 1f, 1f, shown);
    }
}
