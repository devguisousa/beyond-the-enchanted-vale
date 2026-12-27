using System.Collections.Generic;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>O que sai voando: magia, flecha, virote ou faca.</summary>
    public struct Shot
    {
        public EffectClip Clip, Trail, Impact;
        /// <summary>Quantos ângulos o clipe tem. Zero: é uma animação, igual para todo lado.</summary>
        public int Angles;
        public float Speed, Damage, Radius, Seconds;
        /// <summary>Tamanho da explosão. Zero: acerta só quem tocou.</summary>
        public float Splash;
        /// <summary>Quantas criaturas atravessa antes de parar.</summary>
        public int Pierce;
        public DamageKind Kind;
    }

    /// <summary>Voa em linha reta até acertar uma criatura ou uma parede.</summary>
    public sealed class Projectile : MonoBehaviour
    {
        const float Height = 0.75f, TrailEvery = 0.035f;

        readonly List<Collider2D> walls = new();
        readonly List<Enemy> struck = new();
        EffectLibrary library;
        Effect body;
        HeroCombat caster;
        Shot shot;
        Vector2 ground, velocity;
        float end, nextTrail;

        public static void Launch(HeroCombat caster, EffectLibrary library, Shot shot, Vector2 from, Vector2 direction)
        {
            var flying = new GameObject("Projectile").AddComponent<Projectile>();
            flying.caster = caster;
            flying.library = library;
            flying.shot = shot;
            flying.ground = from;
            flying.velocity = direction.normalized * shot.Speed;
            flying.end = Time.time + shot.Seconds;
            int part = shot.Angles == 0 ? 0 : PartFor(direction, shot.Angles);
            flying.body = Effect.Play(library, shot.Clip, from + Vector2.up * Height, 21, part: part, parts: Mathf.Max(1, shot.Angles), loop: true);
            flying.body.transform.SetParent(flying.transform, true);
        }

        /// <summary>Os desenhos giram no sentido do relógio, a partir da direita.</summary>
        public static int PartFor(Vector2 direction, int angles)
        {
            float turn = -Mathf.Atan2(direction.y, direction.x) / (2f * Mathf.PI) * angles;
            return (Mathf.RoundToInt(turn) % angles + angles) % angles;
        }

        void Update()
        {
            ground += velocity * Time.deltaTime;
            body.transform.position = ground + Vector2.up * Height;
            if (shot.Trail != null && Time.time > nextTrail)
            {
                nextTrail = Time.time + TrailEvery;
                Effect.Play(library, shot.Trail, (Vector2)body.transform.position - velocity * 0.02f + Random.insideUnitCircle * (shot.Radius * 0.35f), 19);
            }
            var enemy = Touched();
            if (enemy != null && shot.Splash <= 0f)
            {
                struck.Add(enemy);
                caster.Hit(enemy, shot.Damage, velocity.normalized, shot.Kind);
                CameraShake.Kick(1.5f);
                if (struck.Count > shot.Pierce) Destroy(gameObject);
                return;
            }
            if (enemy != null || Time.time > end || HitsWall()) Burst();
        }

        bool HitsWall()
        {
            Physics2D.OverlapCircle(ground, 0.12f, ContactFilter2D.noFilter, walls);
            foreach (var wall in walls) if (!wall.isTrigger && wall.attachedRigidbody == null) return true;
            return false;
        }

        Enemy Touched()
        {
            foreach (var enemy in Enemy.Alive)
                if (enemy.CanBeHit && !struck.Contains(enemy) && Vector2.Distance(enemy.transform.position, ground) < shot.Radius + enemy.Radius) return enemy;
            return null;
        }

        void Burst()
        {
            if (shot.Impact != null) Effect.Play(library, shot.Impact, body.transform.position, 22);
            if (shot.Splash > 0f)
            {
                SoundPlayer.PlayAt(HeroMagic.ImpactSound(shot.Kind), ground);
                caster.HitAround(ground, shot.Splash, shot.Damage, shot.Kind);
                CameraShake.Kick(shot.Splash > 1.5f ? 4f : 2f);
            }
            Destroy(gameObject);
        }
    }
}
