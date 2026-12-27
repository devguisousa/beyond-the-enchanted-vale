using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>Pontos e ligações por onde os moradores andam. Não sabe nada de cena nem de física.</summary>
    public sealed class RoadGraph
    {
        readonly IReadOnlyList<Vector2> nodes;
        readonly List<int>[] neighbors;

        public RoadGraph(IReadOnlyList<Vector2> nodes, IEnumerable<Vector2Int> links)
        {
            this.nodes = nodes;
            neighbors = new List<int>[nodes.Count];
            for (int i = 0; i < nodes.Count; i++) neighbors[i] = new List<int>();
            foreach (var link in links)
            {
                neighbors[link.x].Add(link.y);
                neighbors[link.y].Add(link.x);
            }
        }

        /// <summary>Caminho mais curto pelas ruas, terminando exatamente no destino.</summary>
        public List<Vector2> FindPath(Vector2 from, Vector2 to)
        {
            int start = Nearest(from), goal = Nearest(to);
            var distance = new float[nodes.Count];
            var previous = new int[nodes.Count];
            var open = new HashSet<int> { start };
            for (int i = 0; i < nodes.Count; i++)
            {
                distance[i] = i == start ? 0f : float.PositiveInfinity;
                previous[i] = -1;
            }
            // são poucas dezenas de pontos: procurar o mais próximo em cada passo é barato
            while (open.Count > 0)
            {
                int current = -1;
                foreach (int node in open) if (current < 0 || distance[node] < distance[current]) current = node;
                if (current == goal) break;
                open.Remove(current);
                foreach (int next in neighbors[current])
                {
                    float total = distance[current] + Vector2.Distance(nodes[current], nodes[next]);
                    if (total >= distance[next]) continue;
                    distance[next] = total;
                    previous[next] = current;
                    open.Add(next);
                }
            }

            var path = new List<Vector2> { to };
            if (start != goal && previous[goal] < 0) return path; // sem ligação: vai direto
            for (int node = goal; node >= 0; node = previous[node]) path.Insert(0, nodes[node]);
            // já está no meio do primeiro trecho: não volta para o começo dele
            if (path.Count > 2 && IsBetween(from, path[0], path[1])) path.RemoveAt(0);
            return path;
        }

        int Nearest(Vector2 point)
        {
            int best = 0;
            for (int i = 1; i < nodes.Count; i++)
                if ((nodes[i] - point).sqrMagnitude < (nodes[best] - point).sqrMagnitude) best = i;
            return best;
        }

        static bool IsBetween(Vector2 point, Vector2 a, Vector2 b) =>
            Vector2.Distance(a, point) + Vector2.Distance(point, b) - Vector2.Distance(a, b) < 0.1f;
    }
}
