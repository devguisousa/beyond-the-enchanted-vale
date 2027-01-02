using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Segue o alvo sem mostrar nada fora do mapa. O encaixe em pixels é da Pixel Perfect Camera.</summary>
    [RequireComponent(typeof(Camera))]
    public sealed class CameraFollow : MonoBehaviour
    {
        [SerializeField] Transform target;
        [Tooltip("Áreas separadas da cena, como o vale e o interior da casa. Vale a que contém o alvo.")]
        [SerializeField] Rect[] areas;
        [Tooltip("Mira no corpo, e não nos pés.")]
        [SerializeField] Vector2 offset = new(0f, 0.75f);
        [Tooltip("Metade da área visível, em unidades.")]
        [SerializeField] Vector2 halfView = new(10f, 5.625f);

        int current;

        void LateUpdate()
        {
            current = AreaIndex(areas, target.position, current);
            Vector2 center = CenterFor((Vector2)target.position + offset, areas[current], halfView);
            transform.position = new Vector3(center.x, center.y, transform.position.z);
        }

        /// <summary>Área que contém o ponto. Fora de todas, continua a atual: a câmera nunca troca de mapa por engano.</summary>
        public static int AreaIndex(Rect[] areas, Vector2 point, int current)
        {
            for (int i = 0; i < areas.Length; i++) if (areas[i].Contains(point)) return i;
            return current;
        }

        public static Vector2 CenterFor(Vector2 focus, Rect area, Vector2 halfView) => new(
            ClampAxis(focus.x, area.xMin + halfView.x, area.xMax - halfView.x),
            ClampAxis(focus.y, area.yMin + halfView.y, area.yMax - halfView.y));

        // em mapa menor que a tela, fica no meio
        static float ClampAxis(float value, float min, float max) => min > max ? (min + max) / 2f : Mathf.Clamp(value, min, max);
    }
}
