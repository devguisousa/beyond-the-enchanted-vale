using System;
using EnchantedVale.Items;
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

    /// <summary>As magias de um elemento: mesmo desenho, outras cores.</summary>
    [Serializable]
    public sealed class MagicClips
    {
        public EffectClip bolt, orb, trail, impact, circle;
        [Tooltip("Juntando energia: uma vez, no chão e no cristal.")] public EffectClip gatherGround, gatherCrystal;
        [Tooltip("Carregado: repete até soltar.")] public EffectClip readyGround, readyCrystal;
        public EffectClip hit;
    }

    /// <summary>Todos os efeitos de golpe e magia, feitos na oficina de efeitos do PixelLab.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Effect Library")]
    public sealed class EffectLibrary : ScriptableObject
    {
        [Header("Armas de mão: uma parte igual para cada uma das cinco vistas")]
        public EffectClip slash;
        public EffectClip backSlash;
        public EffectClip finisher;
        public EffectClip dagger;
        public EffectClip thrust;
        public EffectClip sweep;
        public EffectClip smash;
        public EffectClip shot;
        [Header("Especial da espada: preparo, giro e queda")]
        public EffectClip gather;
        public EffectClip swordSpecial;
        public EffectClip fall;
        [Header("Projéteis: um quadro para cada um dos dezesseis ângulos")]
        public EffectClip arrow;
        public EffectClip quarrel;
        public EffectClip knife;
        [Header("Magia")]
        public MagicClips arcane;
        public MagicClips ember;
        public MagicClips tide;
        public EffectClip eclipse;
        [Header("Acertos")]
        public EffectClip hit;
        public EffectClip claw;
        public EffectClip tremor;
        [Header("Avisos sobre a criatura, na ordem de DamageKind")]
        public Sprite[] weakMarks;
        public Sprite[] resistMarks;
        public Sprite criticalMark;
        [Tooltip("Números de 0 a 9, para o nível das criaturas.")] public Sprite[] digits;
        [Header("Evolução")]
        public EffectClip levelUp;

        public Material material;

        public MagicClips MagicOf(DamageKind kind) => kind switch { DamageKind.Fire => ember, DamageKind.Water => tide, _ => arcane };
        public EffectClip HitOf(DamageKind kind) => kind == DamageKind.Physical ? hit : MagicOf(kind).hit;
    }
}
