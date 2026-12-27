using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Caça à noite. Corre, ronda por um instante e salta com as garras, às vezes duas vezes.</summary>
    public sealed class Werewolf : Enemy
    {
        enum State { Prowl, Chase, Circle, Coil, Leap, Land }

        const float CircleDistance = 2.8f, CoilSeconds = 0.38f, LeapSeconds = 0.26f, LandSeconds = 0.75f, LeapSpeed = 9.5f;

        State state;
        float since, circleSeconds, side = 1f;
        int leaps;
        Vector2 aim;
        bool hit;

        protected override int HurtFrame => 18;
        protected override int DeathStart => 19;
        protected override int DeathFrames => 5;
        float Elapsed => Time.time - since;

        protected override void OnRevived() => Enter(State.Prowl);
        protected override void OnInterrupted() => Enter(State.Land);
        protected override void OnHurt()
        {
            if (state == State.Prowl) Enter(State.Chase);
        }

        void Enter(State next)
        {
            state = next;
            since = Time.time;
        }

        protected override void Think()
        {
            float distance = ToHero.magnitude;
            bool hunting = distance < data.Sight && FromHome < data.Territory;
            switch (state)
            {
                case State.Prowl:
                    Vector2 back = Home - (Vector2)transform.position;
                    bool away = back.magnitude > 0.4f;
                    Body.linearVelocity = away ? back.normalized * (data.Speed * 0.4f) : Vector2.zero;
                    if (away) Face(back.x);
                    Show(away ? Run(8f) : (int)(Time.time * 6f) % 6);
                    if (!hunting) return;
                    Enter(State.Chase);
                    SoundPlayer.PlayAt(Sfx.WolfHowl, transform.position);
                    break;
                case State.Chase:
                    if (!hunting)
                    {
                        Enter(State.Prowl);
                        return;
                    }
                    Face(ToHero.x);
                    Show(Run(13f));
                    Body.linearVelocity = ToHero.normalized * data.Speed;
                    if (distance > CircleDistance) return;
                    side = Random.value < 0.5f ? -1f : 1f;
                    circleSeconds = Random.Range(0.35f, 1.1f);
                    leaps = Random.value < 0.4f ? 2 : 1;
                    Enter(State.Circle);
                    break;
                case State.Circle: // ronda de lado, sem dar as costas
                    Face(ToHero.x);
                    Show(Run(10f));
                    Vector2 around = Vector2.Perpendicular(ToHero.normalized) * side + ToHero.normalized * (distance - CircleDistance) * 0.6f;
                    Body.linearVelocity = around.normalized * (data.Speed * 0.6f);
                    if (Elapsed > circleSeconds) Enter(State.Coil);
                    break;
                case State.Coil: // aviso: recolhe a garra e abre a boca
                    Body.linearVelocity = Vector2.zero;
                    Show(Elapsed < CoilSeconds * 0.4f ? 12 : 13);
                    aim = ToHero.normalized;
                    Face(aim.x);
                    if (Elapsed < CoilSeconds) return;
                    hit = false;
                    Enter(State.Leap);
                    Cry();
                    Effect.Play(effects, effects.claw, (Vector2)transform.position + Vector2.up * 0.8f + aim * 1.2f, 20, aim.x < 0f);
                    break;
                case State.Leap:
                    Show(Elapsed < LeapSeconds * 0.5f ? 14 : 15);
                    Body.linearVelocity = aim * LeapSpeed;
                    if (!hit && TryHit(1.05f)) hit = true;
                    if (state != State.Leap || Elapsed < LeapSeconds) return;
                    Enter(--leaps > 0 ? State.Coil : State.Land);
                    break;
                case State.Land: // hora boa para atacar
                    Body.linearVelocity = Vector2.zero;
                    Show(IsStunned ? HurtFrame : 16 + Mathf.Min(1, (int)(Elapsed * 3f)));
                    if (Elapsed > LandSeconds) Enter(State.Chase);
                    break;
            }
        }

        static int Run(float fps) => 6 + (int)(Time.time * fps) % 6;
    }
}
