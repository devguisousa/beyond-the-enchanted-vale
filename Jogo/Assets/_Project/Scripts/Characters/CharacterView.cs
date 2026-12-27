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
        float nextBlink;

        public Gait Gait => cycle.Gait;
        /// <summary>Qual pé está no chão: muda a cada passo.</summary>
        public int Foot => cycle.Frame / (CharacterSpriteSet.FramesPerCycle / 2);
        public Facing Facing => facing;

        void Awake()
        {
            spriteRenderer = GetComponent<SpriteRenderer>();
            nextBlink = Time.time + Random.Range(1f, 5f);
        }

        /// <summary>Parado, pisca de vez em quando.</summary>
        bool IsBlinking()
        {
            const float closed = 0.13f;
            if (Time.time < nextBlink || !spriteSet.CanBlink) return false;
            if (Time.time > nextBlink + closed) nextBlink = Time.time + Random.Range(2.2f, 5.5f);
            return cycle.Gait == Gait.Idle;
        }

        /// <summary>Mostra um quadro de ação por cima da animação normal, até ClearOverride.</summary>
        public void Override(Sprite sprite) => Override(sprite, facing.Mirrored);

        public void Override(Sprite sprite, bool mirrored)
        {
            overridden = true;
            spriteRenderer.sprite = sprite;
            spriteRenderer.flipX = mirrored;
        }

        public void ClearOverride() => overridden = false;
        public void SetSpriteSet(CharacterSpriteSet set) => spriteSet = set;

        /// <param name="look">Direção do olhar; zero mantém a atual.</param>
        public void Tick(Vector2 velocity, Vector2 look, float deltaTime)
        {
            facing = Facing.FromVector(look, facing);
            cycle.Advance(velocity.magnitude, deltaTime, spriteSet);
            if (overridden) return;
            spriteRenderer.sprite = IsBlinking() ? spriteSet.Blink(facing.View) : spriteSet.Get(cycle.Gait, facing.View, cycle.Frame);
            spriteRenderer.flipX = facing.Mirrored;
        }
    }
}
