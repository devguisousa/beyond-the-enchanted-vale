using System.Collections.Generic;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>O que uma criatura joga: gosma, esporo, pedra ou espinho. Voa reto, persegue ou cai em arco sobre um ponto marcado no chão.</summary>
    public sealed class EnemyShot : MonoBehaviour
    {
        public struct Throw
        {
            public EffectClip Clip, End;
            public Vector2 From;
            /// <summary>Altura de onde sai, em tiles acima do chão.</summary>
            public float Height;
            public float Seconds, Radius;
            /// <summary>Parte do dano da criatura.</summary>
            public float Share;
            public Aftermath After;
            public Sfx Sound;
            /// <summary>Quantos ângulos o clipe tem. Zero: animação igual para todo lado.</summary>
            public int Angles;
            /// <summary>Quanto vira por segundo atrás do herói, em graus.</summary>
            public float Homing;
            /// <summary>Treme a tela ao cair.</summary>
            public float Shake;
        }

        const float HeroHeight = 0.6f;

        static readonly List<Collider2D> walls = new();

        Enemy owner;
        EffectLibrary library;
        Throw shot;
        Effect body, mark;
        Vector2 ground, velocity, start, target;
        float clock, arc;
        bool lobbed;

        /// <summary>Em linha reta, ou fazendo curva atrás do herói.</summary>
        public static void Fly(Enemy owner, EffectLibrary library, Throw shot, Vector2 velocity)
        {
            var flying = Create(owner, library, shot);
            flying.velocity = velocity;
            flying.ShowBody();
        }

        /// <summary>Em arco: uma sombra no chão avisa onde vai cair.</summary>
        public static void Lob(Enemy owner, EffectLibrary library, Throw shot, Vector2 target, float arc)
        {
            var flying = Create(owner, library, shot);
            flying.lobbed = true;
            flying.target = target;
            flying.arc = arc;
            flying.mark = Effect.Play(library, library.targetMark, target, -30);
            flying.mark.Guide(0f);
            flying.ShowBody();
        }

        static EnemyShot Create(Enemy owner, EffectLibrary library, Throw shot)
        {
            var flying = new GameObject("Enemy Shot").AddComponent<EnemyShot>();
            flying.owner = owner;
            flying.library = library;
            flying.shot = shot;
            flying.ground = flying.start = shot.From;
            return flying;
        }

        void ShowBody()
        {
            int parts = Mathf.Max(1, shot.Angles);
            body = Effect.Play(library, shot.Clip, ground + Vector2.up * shot.Height, 21, part: shot.Angles == 0 ? 0 : Projectile.PartFor(velocity, shot.Angles), parts: parts, loop: true);
        }

        void Update()
        {
            // a região fechou, ou quem jogou não existe mais
            if (owner == null)
            {
                Destroy(gameObject);
                return;
            }
            if (owner.IsPaused) return;
            clock += Time.deltaTime;
            float progress = clock / shot.Seconds, height;
            if (lobbed)
            {
                ground = Vector2.Lerp(start, target, progress);
                height = Mathf.Lerp(shot.Height, 0f, progress) + arc * 4f * progress * (1f - progress);
                mark.Guide(progress);
            }
            else
            {
                if (shot.Homing > 0f) Steer();
                ground += velocity * Time.deltaTime;
                height = Mathf.Lerp(shot.Height, HeroHeight, progress * 2f);
            }
            body.transform.position = new Vector3(Mathf.Round(ground.x * 32f) / 32f, Mathf.Round((ground.y + height) * 32f) / 32f);
            if (lobbed ? progress >= 1f : owner.StrikeFrom(ground, shot.Radius, shot.Share, shot.After, velocity) || progress >= 1f || HitsWall()) End();
        }

        void Steer()
        {
            float turn = Vector2.SignedAngle(velocity, owner.HeroPlace - ground);
            velocity = Quaternion.Euler(0f, 0f, Mathf.Clamp(turn, -shot.Homing * Time.deltaTime, shot.Homing * Time.deltaTime)) * velocity;
        }

        bool HitsWall()
        {
            Physics2D.OverlapCircle(ground, 0.1f, ContactFilter2D.noFilter, walls);
            foreach (var wall in walls) if (!wall.isTrigger && wall.attachedRigidbody == null) return true;
            return false;
        }

        void End()
        {
            if (lobbed) owner.StrikeFrom(ground, shot.Radius, shot.Share, shot.After);
            // o que cai fica no chão, atrás de quem está de pé
            if (shot.End != null) Effect.Play(library, shot.End, lobbed ? ground : (Vector2)body.transform.position, lobbed ? -20 : 21);
            if (shot.Sound != Sfx.None) SoundPlayer.PlayAt(shot.Sound, ground);
            if (shot.Shake > 0f) CameraShake.Kick(shot.Shake);
            Destroy(gameObject);
        }

        void OnDestroy()
        {
            if (body != null) body.Stop();
            if (mark != null) mark.Stop();
        }
    }
}
