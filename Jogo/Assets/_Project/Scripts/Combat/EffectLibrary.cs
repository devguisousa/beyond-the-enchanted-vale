using System;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Quadros de um efeito, com a luz que ele joga em volta.</summary>
    [Serializable]
    public sealed class EffectClip
    {
        public Sprite[] frames;
        public float fps = 20f;
        [Tooltip("Preto: sem luz.")] public Color light = Color.black;
        public float lightRadius = 3f;

        public float Seconds => frames.Length / fps;
    }

    /// <summary>Todos os efeitos de golpe e magia, feitos na oficina de efeitos do PixelLab.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Effect Library")]
    public sealed class EffectLibrary : ScriptableObject
    {
        [Header("Espada: uma parte igual para cada uma das cinco vistas")]
        public EffectClip slash;
        public EffectClip backSlash;
        public EffectClip finisher;
        public EffectClip swordSpecial;
        [Header("Magia")]
        public EffectClip bolt;
        public EffectClip orb;
        public EffectClip trail;
        public EffectClip impact;
        public EffectClip aura;
        public EffectClip runeCircle;
        public EffectClip eclipse;
        [Header("Acertos")]
        public EffectClip hit;
        public EffectClip claw;
        public EffectClip tremor;

        public Material material;
    }
}
