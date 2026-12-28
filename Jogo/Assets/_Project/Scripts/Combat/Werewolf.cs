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

        float Elapsed => Now - since;

        protected override void OnRevived() => Enter(State.Prowl);
        protected override void OnInterrupted() => Enter(State.Land);
        protected override void OnHurt()
        {
            if (state == State.Prowl) Enter(State.Chase);
        }

        void Enter(State next)
        {
            state = next;
            since = Now;
        }

        protected override void Think()
        {
            float distance = ToHero.magnitude;
            switch (state)
            {
                case State.Prowl:
                    if (ToHome.magnitude > 0.4f) Walk(ToHome, data.Speed * 0.4f);
                    else
                    {
                        Stand();
                        Loop(Motion.Idle, 8f);
                    }
                    if (!Hunts) return;
                    Enter(State.Chase);
                    SoundPlayer.PlayAt(Sfx.WolfHowl, transform.position);
                    break;
                case State.Chase:
                    if (!Hunts)
                    {
                        Enter(State.Prowl);
                        return;
                    }
                    Walk(ToHero, data.Speed);
                    if (distance > CircleDistance) return;
                    side = Random.value < 0.5f ? -1f : 1f;
                    circleSeconds = Random.Range(0.35f, 1.1f);
                    leaps = Random.value < 0.4f ? 2 : 1;
                    Enter(State.Circle);
                    break;
                case State.Circle: // ronda de lado, sem dar as costas
                    Walk(Vector2.Perpendicular(ToHero.normalized) * side + ToHero.normalized * (distance - CircleDistance) * 0.6f, data.Speed * 0.6f);
                    Face(ToHero.x);
                    if (Elapsed <= circleSeconds) return;
                    Enter(State.Coil);
                    Threaten();
                    break;
                case State.Coil: // aviso: recolhe a garra e abre a boca
                    Stand();
                    Act(Motion.Warn, Elapsed / CoilSeconds);
                    aim = ToHero.normalized;
                    Face(aim.x);
                    if (Elapsed < CoilSeconds) return;
                    hit = false;
                    Enter(State.Leap);
                    Cry();
                    Effect.Play(effects, effects.claw, (Vector2)transform.position + Vector2.up * 0.8f + aim * 1.2f, 20, aim.x < 0f);
                    break;
                case State.Leap:
                    Act(Motion.Strike, Elapsed / LeapSeconds);
                    Body.linearVelocity = aim * LeapSpeed;
                    if (!hit && TryHit(1.05f)) hit = true;
                    if (state != State.Leap || Elapsed < LeapSeconds) return;
                    Enter(--leaps > 0 ? State.Coil : State.Land);
                    break;
                case State.Land: // hora boa para atacar
                    Stand();
                    Act(Motion.Tired, Elapsed / LandSeconds);
                    if (Elapsed > LandSeconds) Enter(State.Chase);
                    break;
            }
        }
    }
}
