using EnchantedVale.Characters;
using UnityEngine;

namespace EnchantedVale.Player
{
    /// <summary>Uma aparência do protagonista. Todas têm os mesmos quadros, na mesma ordem.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Hero Appearance")]
    public sealed class HeroAppearance : ScriptableObject
    {
        [Tooltip("Estável: é ele que vai para o salvamento.")]
        [SerializeField] string id;
        [SerializeField] string displayName;
        [Tooltip("Como os textos se referem ao protagonista.")]
        [SerializeField] bool feminine;
        [SerializeField] Sprite picture;
        [SerializeField] CharacterSpriteSet spriteSet;
        [SerializeField] Sprite[] actionFrames;

        public string Id => id;
        public string DisplayName => displayName;
        public bool Feminine => feminine;
        public Sprite Picture => picture;
        public CharacterSpriteSet SpriteSet => spriteSet;
        public Sprite[] ActionFrames => actionFrames;
    }
}
