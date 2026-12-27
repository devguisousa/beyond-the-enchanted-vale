using UnityEngine;

namespace EnchantedVale.Characters
{
    /// <summary>
    /// Escolhe o ritmo e o quadro. Andando, o quadro avança com a distância
    /// percorrida, para o pé não deslizar no chão.
    /// </summary>
    public sealed class GaitCycle
    {
        const float IdleSpeed = 0.28f;
        const float RunSpeed = 2.55f;

        float frame;

        public Gait Gait { get; private set; } = Gait.Idle;
        public int Frame => (int)frame;

        public void Advance(float speed, float deltaTime, CharacterSpriteSet set)
        {
            var next = speed < IdleSpeed ? Gait.Idle : speed < RunSpeed ? Gait.Walk : Gait.Run;
            if (next != Gait)
            {
                // entre andar e correr o passo continua; ao parar ou sair do lugar, recomeça
                if (next == Gait.Idle || Gait == Gait.Idle) frame = 0f;
                Gait = next;
            }

            float step = Gait == Gait.Idle
                ? deltaTime / set.IdleFrameSeconds
                : speed * deltaTime / set.CycleDistance(Gait) * CharacterSpriteSet.FramesPerCycle;
            frame = Mathf.Repeat(frame + step, CharacterSpriteSet.FramesPerCycle);
        }
    }
}
