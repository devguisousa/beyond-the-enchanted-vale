using System;
using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>Acha um caminho curto até o lado de alguém, contornando o que estiver no meio. Para distâncias de uma tela.</summary>
    public static class WayFinder
    {
        const float Cell = 0.5f, Nearest = 0.95f, Farthest = 1.45f;
        const int Reach = 20;

        static readonly Vector2Int[] Steps = { new(1, 0), new(-1, 0), new(0, 1), new(0, -1), new(1, 1), new(1, -1), new(-1, 1), new(-1, -1) };

        /// <summary>Os pontos a percorrer, ou nenhum se não houver passagem.</summary>
        /// <param name="reach">Até quantas casas de meio tile procurar em cada direção.</param>
        public static List<Vector2> Find(Vector2 from, Vector2 to, Predicate<Vector2> isFree, int reach = Reach)
        {
            var before = new Dictionary<Vector2Int, Vector2Int> { [Vector2Int.zero] = Vector2Int.zero };
            var cost = new Dictionary<Vector2Int, float> { [Vector2Int.zero] = 0f };
            var free = new Dictionary<Vector2Int, bool> { [Vector2Int.zero] = true };
            var open = new List<Vector2Int> { Vector2Int.zero };
            bool Open(Vector2Int cell) => free.TryGetValue(cell, out bool known) ? known : free[cell] = isFree(from + (Vector2)cell * Cell);
            float Left(Vector2Int cell) => Vector2.Distance(from + (Vector2)cell * Cell, to);
            while (open.Count > 0)
            {
                int best = 0;
                for (int i = 1; i < open.Count; i++) if (cost[open[i]] + Left(open[i]) < cost[open[best]] + Left(open[best])) best = i;
                var here = open[best];
                open.RemoveAt(best);
                float left = Left(here);
                if (left >= Nearest && left <= Farthest) return Trace(before, here, from);
                foreach (var step in Steps)
                {
                    var next = here + step;
                    if (Mathf.Abs(next.x) > reach || Mathf.Abs(next.y) > reach || !Open(next)) continue;
                    // na diagonal, sem raspar na quina
                    if (step.x != 0 && step.y != 0 && !(Open(here + new Vector2Int(step.x, 0)) && Open(here + new Vector2Int(0, step.y)))) continue;
                    float total = cost[here] + ((Vector2)step).magnitude * Cell;
                    if (cost.TryGetValue(next, out float known) && known <= total) continue;
                    cost[next] = total;
                    before[next] = here;
                    if (!open.Contains(next)) open.Add(next);
                }
            }
            return new List<Vector2>();
        }

        static List<Vector2> Trace(Dictionary<Vector2Int, Vector2Int> before, Vector2Int cell, Vector2 from)
        {
            var way = new List<Vector2>();
            var direction = Vector2Int.zero;
            for (; cell != Vector2Int.zero; cell = before[cell])
            {
                // só as curvas interessam
                var step = cell - before[cell];
                if (step != direction) way.Insert(0, from + (Vector2)cell * Cell);
                direction = step;
            }
            return way;
        }
    }
}
