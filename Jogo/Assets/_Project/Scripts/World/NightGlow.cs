using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>Luz ou brilho que só aparece quando escurece: lampiões e janelas.</summary>
    public sealed class NightGlow : MonoBehaviour
    {
        [SerializeField] Light2D lamp;
        [SerializeField] SpriteRenderer sprite;

        float intensity;

        void Awake()
        {
            if (lamp != null) intensity = lamp.intensity;
            Apply(0f);
        }

        /// <param name="amount">0 = apagado, 1 = aceso.</param>
        public void Apply(float amount)
        {
            if (lamp != null)
            {
                lamp.intensity = intensity * amount;
                lamp.enabled = amount > 0f;
            }
            if (sprite != null) sprite.color = new Color(1f, 1f, 1f, amount);
        }
    }
}
