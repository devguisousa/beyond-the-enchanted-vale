using EnchantedVale.Combat;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Segue o alvo sem mostrar nada fora do mapa. O encaixe em pixels é da Pixel Perfect Camera.
    /// Roda depois de todos: um quadro de atraso faz o herói pular um pixel para lá e para cá.
    /// </summary>
    [DefaultExecutionOrder(500)]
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

        /// <summary>Nas cenas, olha para este ponto em vez do herói.</summary>
        public Vector2? Focus { get; set; }

        const float SlideSpeed = 6f;
        float slide;

        void LateUpdate()
        {
            Vector2 subject = Focus ?? target.position;
            var area = AreaOf(subject);
            Vector2 center = CenterFor(subject + offset, area, halfView);
            // sala menor que a tela: em cena, ela desliza para a esquerda e tira de trás do retrato quem está do lado direito
            float spare = halfView.x - area.width / 2f;
            slide = spare <= 0f ? 0f : Mathf.MoveTowards(slide, Focus.HasValue ? Mathf.Clamp(subject.x - area.center.x, 0f, spare) : 0f, SlideSpeed * Time.deltaTime);
            center.x += slide;
            center += CameraShake.Offset();
            transform.position = new Vector3(center.x, center.y, transform.position.z);
        }

        Rect AreaOf(Vector2 point)
        {
            foreach (var area in areas) if (area.Contains(point)) return area;
            return areas[0];
        }

        public static Vector2 CenterFor(Vector2 focus, Rect area, Vector2 halfView) => new(
            ClampAxis(focus.x, area.xMin + halfView.x, area.xMax - halfView.x),
            ClampAxis(focus.y, area.yMin + halfView.y, area.yMax - halfView.y));

        // em mapa menor que a tela, fica no meio
        static float ClampAxis(float value, float min, float max) => min > max ? (min + max) / 2f : Mathf.Clamp(value, min, max);
    }
}
