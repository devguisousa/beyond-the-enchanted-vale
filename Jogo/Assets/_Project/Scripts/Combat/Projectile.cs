using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Magia que voa em linha reta e estoura ao acertar uma criatura ou uma parede.</summary>
    public sealed class Projectile : MonoBehaviour
    {
        const float Height = 0.75f, TrailEvery = 0.035f;

        readonly List<Collider2D> walls = new();
        EffectLibrary library;
        Effect body;
        HeroCombat caster;
        Vector2 ground, velocity;
        float damage, radius, splash, end, nextTrail;

        public static void Launch(HeroCombat caster, EffectLibrary library, EffectClip clip, Vector2 from, Vector2 direction, float speed, float damage, float radius, float splash)
        {
            var shot = new GameObject("Magic Projectile").AddComponent<Projectile>();
            shot.caster = caster;
            shot.library = library;
            shot.ground = from;
            shot.velocity = direction.normalized * speed;
            shot.damage = damage;
            shot.radius = radius;
            shot.splash = splash;
            shot.end = Time.time + 1.6f;
            shot.body = Effect.Play(library, clip, from + Vector2.up * Height, 21, loop: true);
            shot.body.transform.SetParent(shot.transform, true);
        }

        void Update()
        {
            ground += velocity * Time.deltaTime;
            body.transform.position = ground + Vector2.up * Height;
            if (Time.time > nextTrail)
            {
                nextTrail = Time.time + TrailEvery;
                Effect.Play(library, library.trail, (Vector2)body.transform.position - velocity * 0.02f + Random.insideUnitCircle * (radius * 0.35f), 19);
            }
            if (Time.time > end || HitsWall() || HitsEnemy()) Burst();
        }

        bool HitsWall()
        {
            Physics2D.OverlapCircle(ground, 0.12f, ContactFilter2D.noFilter, walls);
            foreach (var wall in walls) if (!wall.isTrigger && wall.attachedRigidbody == null) return true;
            return false;
        }

        bool HitsEnemy()
        {
            foreach (var enemy in Enemy.Alive)
                if (enemy.CanBeHit && Vector2.Distance(enemy.transform.position, ground) < radius + enemy.Radius) return true;
            return false;
        }

        void Burst()
        {
            Effect.Play(library, library.impact, body.transform.position, 22);
            caster.HitAround(ground, splash, damage);
            CameraShake.Kick(splash > 1.5f ? 4f : 2f);
            Destroy(gameObject);
        }
    }
}
