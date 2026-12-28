using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Algo que fura o chão: raiz, broto ou mão. A sombra cresce primeiro, e quem sai dela a tempo não se machuca.</summary>
    public sealed class GroundHazard : MonoBehaviour
    {
        // no desenho, o chão racha por este tempo antes de a coisa aparecer
        const float CrackSeconds = 0.2f;

        Enemy owner;
        EffectLibrary library;
        EffectClip clip;
        Effect mark;
        Aftermath after;
        Sfx sound;
        Vector2 place;
        float clock, warn, radius, share;
        bool cracked;

        /// <param name="warn">Quanto tempo a sombra avisa antes do golpe.</param>
        /// <param name="share">Parte do dano da criatura.</param>
        public static void Rise(Enemy owner, EffectLibrary library, EffectClip clip, Vector2 place, float warn, float radius, float share, Aftermath after, Sfx sound)
        {
            var hazard = new GameObject("Ground Hazard").AddComponent<GroundHazard>();
            hazard.owner = owner;
            hazard.library = library;
            hazard.clip = clip;
            hazard.place = place;
            hazard.warn = warn;
            hazard.radius = radius;
            hazard.share = share;
            hazard.after = after;
            hazard.sound = sound;
            hazard.mark = Effect.Play(library, library.targetMark, place, -30);
            hazard.mark.Guide(0f);
        }

        void Update()
        {
            if (owner == null)
            {
                Destroy(gameObject);
                return;
            }
            if (owner.IsPaused) return;
            clock += Time.deltaTime;
            mark.Guide(clock / warn);
            if (!cracked && clock >= warn - CrackSeconds)
            {
                cracked = true;
                Effect.Play(library, clip, place, 0);
            }
            if (clock < warn) return;
            SoundPlayer.PlayAt(sound, place);
            owner.StrikeFrom(place, radius, share, after);
            Destroy(gameObject);
        }

        void OnDestroy()
        {
            if (mark != null) mark.Stop();
        }
    }
}
