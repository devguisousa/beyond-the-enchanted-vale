using System.Collections;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Magia lançada em um ponto do chão, que acerta tudo em volta em momentos marcados.</summary>
    public sealed class AreaSpell : MonoBehaviour
    {
        const float PullSpeed = 3.4f;

        HeroCombat caster;
        EffectLibrary library;
        float radius, pullUntil;
        bool special;
        DamageKind kind;

        /// <param name="special">Não enche a barra de especial de novo.</param>
        /// <param name="pulls">Arrasta as criaturas para o centro até o primeiro golpe.</param>
        /// <param name="blows">Quando cada golpe acontece, em segundos, e o dano.</param>
        public static void Play(HeroCombat caster, EffectLibrary library, EffectClip clip, Vector2 point, float radius, DamageKind kind, bool pulls, bool special, params (float time, float damage)[] blows)
        {
            Effect.Play(library, clip, point, 19);
            var spell = new GameObject("Area Spell").AddComponent<AreaSpell>();
            spell.transform.position = point;
            spell.caster = caster;
            spell.library = library;
            spell.radius = radius;
            spell.kind = kind;
            spell.special = special;
            spell.pullUntil = pulls ? Time.time + blows[0].time : 0f;
            spell.StartCoroutine(spell.Run(blows));
        }

        IEnumerator Run((float time, float damage)[] blows)
        {
            float start = Time.time;
            foreach (var (time, damage) in blows)
            {
                while (Time.time - start < time) yield return null;
                // o eclipse traz a própria explosão
                if (pullUntil <= 0f) SoundPlayer.PlayAt(HeroMagic.ImpactSound(kind), transform.position);
                caster.HitAround(transform.position, radius, damage, kind, fills: !special);
                CameraShake.Kick(damage > 40f ? 7f : 3f);
                if (time == blows[0].time) GroundScar.Leave(library, kind, transform.position, radius);
            }
            Destroy(gameObject);
        }

        void Update()
        {
            if (Time.time > pullUntil) return;
            foreach (var enemy in Enemy.Alive)
            {
                Vector2 offset = transform.position - enemy.transform.position;
                if (offset.magnitude < radius * 1.4f && offset.magnitude > 0.3f) enemy.Pull(offset.normalized * PullSpeed);
            }
        }
    }
}
