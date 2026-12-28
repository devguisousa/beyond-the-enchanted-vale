using System.Collections;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Bolha que prende uma criatura e, quando ela se solta ou apanha bastante, estoura em volta.</summary>
    public sealed class BubblePrison : MonoBehaviour
    {
        const float HoldSeconds = 2.2f, Height = 0.7f, BurstRadius = 1.6f;

        public static void Close(HeroCombat caster, EffectLibrary library, Enemy prey, float damage)
        {
            var prison = new GameObject("Bubble").AddComponent<BubblePrison>();
            prison.StartCoroutine(prison.Run(caster, library, prey, damage));
        }

        IEnumerator Run(HeroCombat caster, EffectLibrary library, Enemy prey, float damage)
        {
            float until = Time.time + prey.Hold(HoldSeconds);
            var bubble = Effect.Play(library, library.bubble, (Vector2)prey.transform.position + Vector2.up * Height, 21, loop: true);
            while (Time.time < until && prey.CanBeHit)
            {
                bubble.transform.position = prey.transform.position + Vector3.up * Height;
                yield return null;
            }
            Vector2 ground = prey.transform.position;
            bubble.Stop();
            Effect.Play(library, library.bubbleBurst, ground + Vector2.up * Height, 22);
            SoundPlayer.PlayAt(Sfx.ImpactWater, ground);
            CameraShake.Kick(4f);
            caster.HitAround(ground, BurstRadius, damage, DamageKind.Water);
            Destroy(gameObject);
        }
    }
}
