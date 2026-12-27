using System;
using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>O que um morador faz a partir de uma hora.</summary>
    [Serializable]
    public struct RoutineBlock
    {
        public float fromHour;
        [Tooltip("O primeiro ponto é o destino; os outros são o vaivém no lugar.")]
        public PatrolStop[] stops;
        [Tooltip("O destino é uma porta: ele entra e some até o próximo horário.")]
        public bool indoors;
        [Tooltip("Faz o seu gesto de trabalho enquanto espera no primeiro ponto.")]
        public bool works;
        [Tooltip("O lugar é dentro de uma construção: entra e sai por esta porta.")]
        public bool throughDoor;
        public Vector2 door;

        /// <summary>Onde o trajeto pelas ruas termina.</summary>
        public readonly Vector2 StreetEnd => throughDoor ? door : stops[0].position;
    }

    /// <summary>Diz qual parte do dia vale em cada hora. Os horários ficam em ordem crescente.</summary>
    public sealed class DailyRoutine
    {
        readonly IReadOnlyList<RoutineBlock> blocks;

        public DailyRoutine(IReadOnlyList<RoutineBlock> blocks) => this.blocks = blocks;

        /// <summary>Antes do primeiro horário, ainda vale o último do dia anterior.</summary>
        public int IndexAt(float hour)
        {
            for (int i = blocks.Count - 1; i >= 0; i--) if (hour >= blocks[i].fromHour) return i;
            return blocks.Count - 1;
        }
    }
}
