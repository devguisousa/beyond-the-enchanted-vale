using EnchantedVale.Core;
using UnityEngine;

namespace EnchantedVale.Characters
{
    /// <summary>Mostra o personagem. Não decide movimento: só recebe velocidade e direção.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class CharacterView : MonoBehaviour
    {
        [SerializeField] CharacterSpriteSet spriteSet;

        readonly GaitCycle cycle = new();
        SpriteRenderer spriteRenderer;
        Facing facing = new(FacingView.South, false);
        bool overridden;

        public Gait Gait => cycle.Gait;
        public Facing Facing => facing;

        void Awake() => spriteRenderer = GetComponent<SpriteRenderer>();

        /// <summary>Mostra um quadro de ação por cima da animação normal, até ClearOverride.</summary>
        public void Override(Sprite sprite)
        {
            overridden = true;
            spriteRenderer.sprite = sprite;
            spriteRenderer.flipX = facing.Mirrored;
        }

        public void ClearOverride() => overridden = false;
        public void SetSpriteSet(CharacterSpriteSet set) => spriteSet = set;

        /// <param name="look">Direção do olhar; zero mantém a atual.</param>
        public void Tick(Vector2 velocity, Vector2 look, float deltaTime)
        {
            facing = Facing.FromVector(look, facing);
            cycle.Advance(velocity.magnitude, deltaTime, spriteSet);
            if (overridden) return;
            spriteRenderer.sprite = spriteSet.Get(cycle.Gait, facing.View, cycle.Frame);
            spriteRenderer.flipX = facing.Mirrored;
        }
    }
}
