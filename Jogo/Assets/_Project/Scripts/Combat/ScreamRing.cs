using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Um grito que se abre em anel. Acerta uma vez, quando a borda passa pelo herói: a esquiva na hora certa o atravessa.</summary>
    public sealed class ScreamRing : MonoBehaviour
    {
        // o tamanho do último quadro, em tiles, e quanto o desenho é achatado
        const float FullRadius = 3.84f, Flat = 0.72f, Edge = 0.42f;

        Enemy owner;
        EffectClip clip;
        Effect ring;
        Aftermath after;
        float share;
        bool passed;

        public static void Spread(Enemy owner, EffectLibrary library, EffectClip clip, Vector2 center, float share, Aftermath after)
        {
            var scream = new GameObject("Scream Ring").AddComponent<ScreamRing>();
            scream.transform.position = center;
            scream.owner = owner;
            scream.clip = clip;
            scream.share = share;
            scream.after = after;
            scream.ring = Effect.Play(library, clip, center, -10); // rente ao chão, atrás de todos
        }

        void Update()
        {
            if (owner == null || ring == null)
            {
                Destroy(gameObject);
                return;
            }
            if (passed) return;
            float radius = (ring.Elapsed * clip.fps + 1f) / clip.frames.Length * FullRadius;
            Vector2 offset = owner.HeroPlace - (Vector2)transform.position;
            float distance = new Vector2(offset.x, offset.y / Flat).magnitude;
            if (radius < distance - Edge) return;
            passed = true;
            if (radius < distance + Edge * 2f) owner.StrikeFrom(owner.HeroPlace, 0.1f, share, after, offset);
        }
    }
}
