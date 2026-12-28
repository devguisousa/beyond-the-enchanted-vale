using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>Velas que se apagam quando alguém chega perto, e que estão acesas de novo depois que ele vai embora.</summary>
    [RequireComponent(typeof(SpriteRenderer), typeof(SpriteLoop))]
    public sealed class BlowsOut : MonoBehaviour
    {
        const float Near = 3f, Far = 12f;

        [SerializeField] Sprite dark;
        [SerializeField] Light2D flame;

        SpriteLoop loop;

        public bool IsOut { get; private set; }

        void Awake() => loop = GetComponent<SpriteLoop>();

        void Update()
        {
            float distance = Vector2.Distance(WorldAnchor.Hero.transform.position, transform.position);
            if (!IsOut && distance < Near) Set(true);
            else if (IsOut && distance > Far) Set(false);
        }

        void Set(bool isOut)
        {
            IsOut = isOut;
            loop.enabled = flame.enabled = !isOut;
            if (!isOut) return;
            GetComponent<SpriteRenderer>().sprite = dark;
            SoundPlayer.PlayAt(Sfx.Breath, transform.position);
        }
    }
}
