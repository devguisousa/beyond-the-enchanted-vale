using System;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Player
{
    /// <summary>Uma aparência do protagonista. Todas têm os mesmos quadros, na mesma ordem.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Hero Appearance")]
    public sealed class HeroAppearance : ScriptableObject
    {
        [Serializable] struct WeaponSheet { public WeaponStyle style; public Sprite[] frames; }

        [Tooltip("Estável: é ele que vai para o salvamento.")]
        [SerializeField] string id;
        [SerializeField] string displayName;
        [Tooltip("Como os textos se referem ao protagonista.")]
        [SerializeField] bool feminine;
        [SerializeField] Sprite picture;
        [SerializeField] CharacterSpriteSet spriteSet;
        [SerializeField] Sprite[] actionFrames;
        [Tooltip("Golpes de cada arma: oito quadros por vista, cinco vistas por movimento.")]
        [SerializeField] WeaponSheet[] weapons;
        [Tooltip("Especial da espada: dois movimentos seguidos.")]
        [SerializeField] Sprite[] specialFrames;
        [Tooltip("Doze espaços para comer e doze para a derrota.")]
        [SerializeField] Sprite[] lifeFrames;

        public string Id => id;
        public string DisplayName => displayName;
        public bool Feminine => feminine;
        public Sprite Picture => picture;
        public CharacterSpriteSet SpriteSet => spriteSet;
        public Sprite[] ActionFrames => actionFrames;
        public Sprite[] SpecialFrames => specialFrames;
        public Sprite[] LifeFrames => lifeFrames;

        public Sprite[] WeaponFrames(WeaponStyle style)
        {
            foreach (var sheet in weapons) if (sheet.style == style) return sheet.frames;
            throw new ArgumentOutOfRangeException(nameof(style), style, "Arma sem folha de golpes.");
        }
    }
}
