using System.Collections.Generic;
using EnchantedVale.Combat;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>Lâmpada élfica: acende quando a luz do herói chega nela, e não apaga mais. Em volta, as Zeladoras não se mexem.</summary>
    public sealed class CrystalLamp : MonoBehaviour
    {
        const float SafeRadius = 2.3f, Strength = 0.95f;

        static readonly List<CrystalLamp> all = new();

        [SerializeField] SpriteRenderer image;
        [SerializeField] Sprite lit;
        [SerializeField] Light2D glow;
        [SerializeField] string mark;

        public bool IsOn { get; private set; }

        public static bool Lights(Vector2 point) => all.Exists(l => l.IsOn && Vector2.Distance(l.transform.position, point) < SafeRadius);

        void OnEnable() => all.Add(this);
        void OnDisable() => all.Remove(this);

        void Start()
        {
            glow.intensity = 0f;
            if (WorldAnchor.Hero.Story.Has(mark)) Light();
        }

        void Update()
        {
            if (IsOn)
            {
                glow.intensity = Mathf.MoveTowards(glow.intensity, Strength, Time.deltaTime);
                return;
            }
            if (!HeroLight.Reaches(transform.position)) return;
            WorldAnchor.Hero.Story.Add(mark);
            SoundPlayer.PlayAt(Sfx.MusicBox, transform.position, 0.35f);
            Light();
        }

        void Light()
        {
            IsOn = true;
            image.sprite = lit;
        }
    }
}
