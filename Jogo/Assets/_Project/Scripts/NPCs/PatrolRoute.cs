using System;
using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    [Serializable]
    public struct PatrolStop
    {
        public Vector2 position;
        [Tooltip("Segundos parado ao chegar.")] public float wait;
    }

    /// <summary>Percorre pontos em ciclo, com pausas. Não sabe nada de cena nem de física.</summary>
    public sealed class PatrolRoute
    {
        const float ArriveDistance = 0.03f;

        readonly IReadOnlyList<PatrolStop> stops;
        readonly float speed;
        readonly Func<int, float> waitAt;
        int next;
        float waiting;
        int arrivedAt = -1;

        /// <param name="waitAt">Quanto parar em cada ponto. Sem isso, vale sempre o tempo escrito nele.</param>
        public PatrolRoute(IReadOnlyList<PatrolStop> stops, float speed, Func<int, float> waitAt = null)
        {
            this.stops = stops;
            this.speed = speed;
            this.waitAt = waitAt ?? (i => stops[i].wait);
        }

        /// <summary>Ponto em que está parado, ou -1 se está andando.</summary>
        public int WaitingAt => waiting > 0f ? arrivedAt : -1;

        public Vector2 NextVelocity(Vector2 position, float deltaTime)
        {
            if (stops.Count == 0) return Vector2.zero;
            if (waiting > 0f)
            {
                waiting -= deltaTime;
                return Vector2.zero;
            }

            var offset = stops[next].position - position;
            float distance = offset.magnitude;
            if (distance <= ArriveDistance)
            {
                waiting = waitAt(next);
                arrivedAt = next;
                next = (next + 1) % stops.Count;
                return Vector2.zero;
            }
            // no último passo, vai só até o ponto, sem passar dele
            // antes de uma pausa, desacelera em vez de travar
            float pace = stops[next].wait > 0f ? speed * Mathf.Clamp(distance / 0.25f, 0.35f, 1f) : speed;
            return offset / distance * Mathf.Min(pace, distance / deltaTime);
        }
    }
}
