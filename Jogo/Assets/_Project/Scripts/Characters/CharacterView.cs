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

        public Gait Gait => cycle.Gait;
        public Facing Facing => facing;

        void Awake() => spriteRenderer = GetComponent<SpriteRenderer>();

        /// <param name="look">Direção do olhar; zero mantém a atual.</param>
        public void Tick(Vector2 velocity, Vector2 look, float deltaTime)
        {
            facing = Facing.FromVector(look, facing);
            cycle.Advance(velocity.magnitude, deltaTime, spriteSet);
            spriteRenderer.sprite = spriteSet.Get(cycle.Gait, facing.View, cycle.Frame);
            spriteRenderer.flipX = facing.Mirrored;
        }
    }
}
