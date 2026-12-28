using EnchantedVale.Settings;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Sombras de nuvem que atravessam o vale de dia, devagar, por cima de tudo.</summary>
    public sealed class CloudShadows : MonoBehaviour
    {
        const float SpanX = 34f, SpanY = 22f;

        [SerializeField] GameTime time;
        [SerializeField] SpriteRenderer[] clouds;
        [SerializeField] Vector2 wind = new(0.55f, -0.12f);
        [SerializeField] Rect[] outdoors;

        Vector2[] places;
        Transform view;

        void Start()
        {
            view = Camera.main.transform;
            places = new Vector2[clouds.Length];
            for (int i = 0; i < places.Length; i++) places[i] = new Vector2(i * SpanX / places.Length + i * 3.7f, i * 7.3f % SpanY);
        }

        void LateUpdate()
        {
            Vector2 center = view.position;
            bool open = GameSettings.SunShadows && System.Array.Exists(outdoors, o => o.Contains(center));
            float light = open ? 1f - Mathf.Clamp01(DayLighting.DarknessAt(time.Clock.Hour) * 2f) : 0f;
            for (int i = 0; i < clouds.Length; i++)
            {
                clouds[i].enabled = light > 0.02f;
                if (!clouds[i].enabled) continue;
                places[i] += wind * ((0.8f + i * 0.13f) * Time.deltaTime);
                // presas ao mundo, mas só existem em volta da câmera
                Vector2 offset = places[i] - center;
                offset.x = Mathf.Repeat(offset.x + SpanX / 2f, SpanX) - SpanX / 2f;
                offset.y = Mathf.Repeat(offset.y + SpanY / 2f, SpanY) - SpanY / 2f;
                Vector2 at = center + offset;
                clouds[i].transform.position = new Vector3(Mathf.Round(at.x * 32f) / 32f, Mathf.Round(at.y * 32f) / 32f);
                clouds[i].color = new Color(1f, 1f, 1f, light);
            }
        }
    }
}
