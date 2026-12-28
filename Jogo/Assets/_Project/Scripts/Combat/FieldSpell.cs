using System.Collections.Generic;
using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Magia que fica no chão por um tempo: nasce, permanece ferindo quem está dentro, e se apaga.</summary>
    public sealed class FieldSpell : MonoBehaviour
    {
        public struct Field
        {
            public EffectClip Rise, Stay, Fade;
            public float Seconds, Radius, Damage, TickSeconds;
            /// <summary>Velocidade com que arrasta para o centro. Zero: não arrasta.</summary>
            public float Pull;
            public DamageKind Kind;
        }

        readonly Dictionary<Enemy, float> nextHurt = new();
        HeroCombat caster;
        EffectLibrary library;
        Field field;
        Effect body;
        float start;
        bool stays;

        public static FieldSpell Play(HeroCombat caster, EffectLibrary library, Field field, Vector2 point)
        {
            var spell = new GameObject("Field Spell").AddComponent<FieldSpell>();
            spell.transform.position = point;
            spell.caster = caster;
            spell.library = library;
            spell.field = field;
            spell.start = Time.time;
            // o que puxa fica rente ao chão; a chama sobe na altura das criaturas
            spell.body = Effect.Play(library, field.Rise, point, spell.Order);
            return spell;
        }

        int Order => field.Pull > 0f ? -5 : 1;

        void Update()
        {
            float age = Time.time - start;
            if (!stays && age >= field.Rise.Seconds)
            {
                stays = true;
                body = Effect.Play(library, field.Stay, transform.position, Order, loop: true);
            }
            if (age >= field.Seconds)
            {
                if (body != null) body.Stop();
                Effect.Play(library, field.Fade, transform.position, Order);
                GroundScar.Leave(library, field.Kind, transform.position, field.Radius);
                Destroy(gameObject);
                return;
            }
            for (int i = Enemy.Alive.Count - 1; i >= 0; i--) Touch(Enemy.Alive[i]);
        }

        void Touch(Enemy enemy)
        {
            Vector2 offset = transform.position - enemy.transform.position;
            if (!enemy.CanBeHit || offset.magnitude > field.Radius + enemy.Radius) return;
            if (field.Pull > 0f && offset.magnitude > 0.35f)
            {
                // gira enquanto puxa, como água indo pelo ralo
                Vector2 around = Vector2.Perpendicular(offset.normalized) * 0.7f;
                enemy.Pull((offset.normalized + around) * field.Pull);
            }
            if (nextHurt.TryGetValue(enemy, out float ready) && Time.time < ready) return;
            nextHurt[enemy] = Time.time + field.TickSeconds;
            caster.Hit(enemy, field.Damage, field.Pull > 0f ? Vector2.zero : -offset.normalized, field.Kind);
        }
    }
}
