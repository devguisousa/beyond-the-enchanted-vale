using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Um som que às vezes se ouve por perto. À noite, com mais frequência.</summary>
    public sealed class NearSound : MonoBehaviour
    {
        const float Radius = 7f, DayWait = 55f, NightWait = 24f;

        [SerializeField] Sfx sound;

        float next;

        void Start() => next = Time.time + Random.Range(1f, 6f);

        void Update()
        {
            if (Time.time < next || Vector2.Distance(WorldAnchor.Hero.transform.position, transform.position) > Radius) return;
            next = Time.time + Random.Range(0.7f, 1.4f) * Mathf.Lerp(DayWait, NightWait, DayLighting.DarknessAt(WorldAnchor.Time.Clock.Hour));
            SoundPlayer.PlayAt(sound, transform.position);
        }
    }
}
