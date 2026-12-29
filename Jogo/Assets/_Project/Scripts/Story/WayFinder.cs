using System;
using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>Acha um caminho curto, contornando móvel, parede e pedra. Serve para chegar ao lado de alguém e para ir a um ponto exato.</summary>
    public static class WayFinder
    {
        const float Cell = 0.5f, Nearest = 0.95f, Farthest = 1.45f;
        const int Reach = 20, Longest = 90, Patience = 9000;
        /// <summary>Folga em volta do corpo, um pouco menor que a do herói: quem é da cena passa onde ele passa.</summary>
        const float Body = 0.22f, Look = 0.2f, AtGoal = 0.36f;

        static readonly Vector2Int[] Steps = { new(1, 0), new(-1, 0), new(0, 1), new(0, -1), new(1, 1), new(1, -1), new(-1, 1), new(-1, -1) };

        /// <summary>Dá para pisar aqui? Gente não conta: ela abre espaço.</summary>
        public static bool IsFree(Vector2 point)
        {
            foreach (var c in Physics2D.OverlapCircleAll(point, Body))
                if (!c.isTrigger && c.GetComponentInParent<Characters.CharacterView>() == null) return false;
            return true;
        }

        static bool IsClear(Vector2 from, Vector2 to)
        {
            int steps = Mathf.CeilToInt(Vector2.Distance(from, to) / Look);
            for (int i = 1; i <= steps; i++) if (!IsFree(Vector2.Lerp(from, to, i / (float)steps))) return false;
            return true;
        }

        /// <summary>O caminho a pé até um ponto exato: reto quando dá, com uma volta quando há algo no meio. Sem passagem, reto mesmo: ninguém fica preso.</summary>
        public static List<Vector2> Route(Vector2 from, Vector2 to)
        {
            var straight = new List<Vector2> { to };
            if (IsClear(from, to)) return straight;
            int reach = Mathf.Min(Longest, Mathf.CeilToInt(Vector2.Distance(from, to) / Cell) + Reach);
            var way = Find(from, to, IsFree, reach, 0f, AtGoal);
            if (way.Count == 0) return straight;
            way.Add(to);
            // na grade ele andaria em escadinha: corta por onde a linha reta já está livre
            var smooth = new List<Vector2>();
            var here = from;
            for (int i = 0; i < way.Count;)
            {
                int far = i;
                for (int j = way.Count - 1; j > i; j--)
                {
                    if (!IsClear(here, way[j])) continue;
                    far = j;
                    break;
                }
                smooth.Add(here = way[far]);
                i = far + 1;
            }
            return smooth;
        }

        /// <summary>Os pontos a percorrer, ou nenhum se não houver passagem.</summary>
        /// <param name="reach">Até quantas casas de meio tile procurar em cada direção.</param>
        /// <param name="nearest">Para a no mínimo a esta distância do destino, e no máximo a farthest.</param>
        public static List<Vector2> Find(Vector2 from, Vector2 to, Predicate<Vector2> isFree, int reach = Reach, float nearest = Nearest, float farthest = Farthest)
        {
            int looked = 0;
            var before = new Dictionary<Vector2Int, Vector2Int> { [Vector2Int.zero] = Vector2Int.zero };
            var cost = new Dictionary<Vector2Int, float> { [Vector2Int.zero] = 0f };
            var free = new Dictionary<Vector2Int, bool> { [Vector2Int.zero] = true };
            var open = new List<Vector2Int> { Vector2Int.zero };
            bool Open(Vector2Int cell) => free.TryGetValue(cell, out bool known) ? known : free[cell] = isFree(from + (Vector2)cell * Cell);
            float Left(Vector2Int cell) => Vector2.Distance(from + (Vector2)cell * Cell, to);
            while (open.Count > 0 && looked++ < Patience)
            {
                int best = 0;
                for (int i = 1; i < open.Count; i++) if (cost[open[i]] + Left(open[i]) < cost[open[best]] + Left(open[best])) best = i;
                var here = open[best];
                open.RemoveAt(best);
                float left = Left(here);
                if (left >= nearest && left <= farthest) return Trace(before, here, from);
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
