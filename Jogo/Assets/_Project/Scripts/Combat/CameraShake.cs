using EnchantedVale.Settings;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Tremor da câmera, em pixels inteiros. Some sozinho em uma fração de segundo.</summary>
    public static class CameraShake
    {
        const float Decay = 14f;

        static float strength, last;

        /// <param name="pixels">Força do tremor. Vale o mais forte, sem somar.</param>
        public static void Kick(float pixels)
        {
            if (!GameSettings.CameraShake) return;
            strength = Mathf.Max(Current(), pixels);
            last = Time.time;
        }

        public static Vector2 Offset()
        {
            float now = Current();
            if (now < 0.5f) return Vector2.zero;
            return new Vector2(Mathf.Round(Random.Range(-now, now)), Mathf.Round(Random.Range(-now, now))) / 32f;
        }

        static float Current() => Time.time < last ? 0f : Mathf.Max(0f, strength - (Time.time - last) * Decay);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => strength = last = 0f;
    }
}
