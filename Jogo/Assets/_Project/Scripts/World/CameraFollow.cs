using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Segue o alvo sem mostrar nada fora do mapa. O encaixe em pixels é da Pixel Perfect Camera.</summary>
    [RequireComponent(typeof(Camera))]
    public sealed class CameraFollow : MonoBehaviour
    {
        [SerializeField] Transform target;
        [SerializeField] Rect mapArea;
        [Tooltip("Mira no corpo, e não nos pés.")]
        [SerializeField] Vector2 offset = new(0f, 0.75f);
        [Tooltip("Metade da área visível, em unidades.")]
        [SerializeField] Vector2 halfView = new(10f, 5.625f);

        void LateUpdate()
        {
            Vector2 center = CenterFor((Vector2)target.position + offset, mapArea, halfView);
            transform.position = new Vector3(center.x, center.y, transform.position.z);
        }

        public static Vector2 CenterFor(Vector2 focus, Rect area, Vector2 halfView) => new(
            ClampAxis(focus.x, area.xMin + halfView.x, area.xMax - halfView.x),
            ClampAxis(focus.y, area.yMin + halfView.y, area.yMax - halfView.y));

        // em mapa menor que a tela, fica no meio
        static float ClampAxis(float value, float min, float max) => min > max ? (min + max) / 2f : Mathf.Clamp(value, min, max);
    }
}
