using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Recorte em volta do herói, aberto enquanto algo grande está na frente dele.</summary>
    [RequireComponent(typeof(SpriteMask))]
    public sealed class HeroCutout : MonoBehaviour
    {
        const float StepSeconds = 0.04f;

        [Tooltip("Do menor ao maior.")]
        [SerializeField] Sprite[] sizes;

        SpriteMask mask;
        int covers, shown;
        float next;

        /// <summary>Ainda há recorte na tela.</summary>
        public bool IsVisible => shown > 0;

        void Awake()
        {
            mask = GetComponent<SpriteMask>();
            mask.enabled = false;
        }

        public void Cover() => covers++;
        public void Uncover() => covers--;

        void Update()
        {
            int wanted = covers > 0 ? sizes.Length : 0;
            if (shown == wanted || Time.time < next) return;
            next = Time.time + StepSeconds;
            shown += wanted > shown ? 1 : -1;
            mask.enabled = shown > 0;
            if (shown > 0) mask.sprite = sizes[shown - 1];
        }
    }
}
