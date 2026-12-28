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

    /// <summary>O que todo elemento tem, cada um com o próprio desenho. Os feitiços de cada arma ficam fora daqui.</summary>
    [Serializable]
    public sealed class MagicClips
    {
        public EffectClip trail, impact;
        [Tooltip("Juntando energia: os quadros seguem a carga, do vazio ao cheio, no chão e no cristal.")] public EffectClip gatherGround, gatherCrystal;
        [Tooltip("Carregado: repete até soltar.")] public EffectClip readyGround, readyCrystal;
        [Tooltip("O instante em que a carga fecha, no chão.")] public EffectClip readyBurst;
        public EffectClip hit;
        [Tooltip("Clarão na mão, no instante em que o feitiço sai.")] public EffectClip release;
    }

    /// <summary>As marcas que um tipo de dano deixa no chão.</summary>
    [Serializable]
    public sealed class ScarClips { public EffectClip large, small; }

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
        [Header("Cajado")]
        public EffectClip bolt;
        public EffectClip orb;
        public EffectClip runeCircle;
        public EffectClip eclipse;
        [Header("Grimório das brasas: o estilhaço e a ave têm oito ângulos")]
        public EffectClip splinter;
        public EffectClip bird;
        public EffectClip wallRise;
        public EffectClip wall;
        public EffectClip wallFade;
        public EffectClip meteor;
        public EffectClip giantMeteor;
        [Header("Grimório das marés: a lua tem oito ângulos")]
        public EffectClip moon;
        public EffectClip bubble;
        public EffectClip bubbleBurst;
        public EffectClip whirlRise;
        public EffectClip whirl;
        public EffectClip whirlFade;
        public EffectClip leviathan;
        [Header("Acertos")]
        public EffectClip hit;
        public EffectClip claw;
        public EffectClip tremor;
        [Header("Ataques das criaturas, de Arte/pixellab/ataques.py")]
        public EffectClip goo;
        public EffectClip gooSplash;
        public EffectClip spore;
        public EffectClip sporePop;
        public EffectClip sprout;
        public EffectClip root;
        public EffectClip hands;
        public EffectClip rock;
        public EffectClip rockBreak;
        [Tooltip("Dezesseis ângulos.")] public EffectClip thorn;
        public EffectClip howl;
        public EffectClip wail;
        [Tooltip("A sombra que avisa onde algo vai cair ou brotar.")] public EffectClip targetMark;
        [Header("Marcas no chão, na ordem de DamageKind")]
        public ScarClips[] scars;
        [Header("Avisos sobre a criatura, na ordem de DamageKind")]
        public Sprite[] weakMarks;
        public Sprite[] resistMarks;
        public Sprite criticalMark;
        [Tooltip("Números de 0 a 9, para o nível das criaturas.")] public Sprite[] digits;
        [Header("Evolução")]
        [Tooltip("Atrás e na frente do corpo, tocados juntos.")] public EffectClip levelUpBehind;
        public EffectClip levelUpFront;

        public Material material;

        public MagicClips MagicOf(DamageKind kind) => kind switch { DamageKind.Fire => ember, DamageKind.Water => tide, _ => arcane };
        public EffectClip HitOf(DamageKind kind) => kind == DamageKind.Physical ? hit : MagicOf(kind).hit;
    }
}
