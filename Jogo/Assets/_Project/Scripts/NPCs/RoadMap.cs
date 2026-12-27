using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>Ruas do vilarejo na cena, compartilhadas por todos os moradores.</summary>
    public sealed class RoadMap : MonoBehaviour
    {
        [SerializeField] Vector2[] nodes;
        [Tooltip("Pares de pontos ligados.")]
        [SerializeField] Vector2Int[] links;

        RoadGraph graph;

        public RoadGraph Graph => graph ??= new RoadGraph(nodes, links);

        void OnDrawGizmosSelected()
        {
            Gizmos.color = Color.cyan;
            foreach (var link in links) Gizmos.DrawLine(nodes[link.x], nodes[link.y]);
        }
    }
}
