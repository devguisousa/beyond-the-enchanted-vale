using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>Luz ou brilho que só aparece quando escurece: lampiões e janelas.</summary>
    public sealed class NightGlow : MonoBehaviour
    {
        [SerializeField] Light2D lamp;
        [SerializeField] SpriteRenderer sprite;

        float intensity, amount;
        bool snuffed;

        public bool IsLit => amount > 0f && !snuffed;

        /// <summary>Alguém apagou esta luz. Ela volta sozinha na noite seguinte.</summary>
        public void Snuff(bool out_)
        {
            snuffed = out_;
            Apply(amount);
        }

        void Awake()
        {
            if (lamp != null) intensity = lamp.intensity;
            Apply(0f);
        }

        /// <param name="amount">0 = apagado, 1 = aceso.</param>
        public void Apply(float value)
        {
            amount = value;
            if (amount <= 0f) snuffed = false;
            if (snuffed) value = 0f;
            if (lamp != null)
            {
                lamp.intensity = intensity * value;
                lamp.enabled = value > 0f;
            }
            if (sprite != null) sprite.color = new Color(1f, 1f, 1f, value);
        }
    }
}
