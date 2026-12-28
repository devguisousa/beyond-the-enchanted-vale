using EnchantedVale.Core;
using UnityEngine;

namespace EnchantedVale.Characters
{
    public enum Gait { Idle, Walk, Run }

    /// <summary>
    /// Quadros de um personagem, na ordem da folha: parado, andar e, se houver, correr,
    /// cada um com 5 vistas de 8 quadros. Só dados: nenhum estado de jogo fica aqui.
    /// </summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Character Sprite Set")]
    public sealed class CharacterSpriteSet : ScriptableObject
    {
        public const int FramesPerCycle = 8;
        public const int ViewCount = 5;

        [SerializeField] Sprite[] frames;
        [Tooltip("Olhos fechados, um por vista. Opcional.")]
        [SerializeField] Sprite[] blink = System.Array.Empty<Sprite>();
        [Tooltip("Segundos de cada quadro parado.")]
        [SerializeField] float idleFrameSeconds = 0.27f;
        [Tooltip("Unidades percorridas em um ciclo de caminhada (2 passos).")]
        [SerializeField] float walkCycleDistance = 1.25f;
        [Tooltip("Unidades percorridas em um ciclo de corrida (2 passos).")]
        [SerializeField] float runCycleDistance = 2.05f;

        public bool CanBlink => blink.Length == ViewCount;
        public Sprite Blink(FacingView view) => blink[(int)view];
        public float IdleFrameSeconds => idleFrameSeconds;
        public float CycleDistance(Gait gait) => gait == Gait.Run ? runCycleDistance : walkCycleDistance;

        /// <summary>Se o personagem não tem o ritmo pedido, usa o mais rápido que existe.</summary>
        public Sprite Get(Gait gait, FacingView view, int frame)
        {
            int available = frames.Length / (ViewCount * FramesPerCycle);
            int row = Mathf.Min((int)gait, available - 1) * ViewCount + (int)view;
            return frames[row * FramesPerCycle + frame % FramesPerCycle];
        }

        /// <summary>Uma cópia com outras imagens, no mesmo ritmo.</summary>
        public CharacterSpriteSet Dressed(System.Func<Sprite[], Sprite[]> dress)
        {
            var copy = Instantiate(this);
            copy.frames = dress(frames);
            if (blink.Length > 0) copy.blink = dress(blink);
            return copy;
        }

#if UNITY_EDITOR
        public void SetFrames(Sprite[] value) => frames = value;
        public void SetBlink(Sprite[] value) => blink = value;
#endif
    }
}
