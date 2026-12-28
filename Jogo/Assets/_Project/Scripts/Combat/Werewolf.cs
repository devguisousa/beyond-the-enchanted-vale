using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Caça à noite. Corre, ronda por um instante e salta com as garras, às vezes duas vezes. De perto, rasga com uma mão depois da outra; de longe, uiva: empurra quem ouve e atiça as outras criaturas.</summary>
    public sealed class Werewolf : Enemy
    {
        enum State { Prowl, Chase, Circle, Coil, Leap, Land, Raise, Slash, Inhale, Howl }

        const float CircleDistance = 2.8f, CoilSeconds = 0.38f, LeapSeconds = 0.26f, LandSeconds = 0.75f, LeapSpeed = 9.5f;
        const float RaiseSeconds = 0.36f, SlashSeconds = 0.72f, SlashSpeed = 4.6f, InhaleSeconds = 0.55f, HowlSeconds = 1f, CallRange = 9f;

        State state;
        float since, circleSeconds, side = 1f;
        int leaps, slashes;
        Vector2 aim;
        bool hit;

        float Elapsed => Now - since;
        protected override Reach SecondReach => new(0f, 3.4f, 4f);
        protected override Reach ThirdReach => new(2.4f, 7f, 12f);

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
                    if (Wants(Attack.Third))
                    {
                        Begin(Attack.Third);
                        Enter(State.Inhale);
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
                    if (Wants(Attack.Second))
                    {
                        Begin(Attack.Second);
                        Enter(State.Raise);
                        return;
                    }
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
                case State.Raise: // aviso: ergue uma das mãos
                    Stand();
                    Act(Motion.Warn2, Elapsed / RaiseSeconds);
                    aim = ToHero.normalized;
                    Face(aim.x);
                    if (Elapsed < RaiseSeconds) return;
                    slashes = 0;
                    Enter(State.Slash);
                    break;
                case State.Slash:
                    float swing = Elapsed / SlashSeconds;
                    Act(Motion.Strike2, swing);
                    // avança em dois trancos, um por garra; no meio, volta a mirar
                    if (swing > slashes * 0.5f && slashes < 2)
                    {
                        slashes++;
                        hit = false;
                        aim = ToHero.normalized;
                        Face(aim.x);
                        Cry();
                    }
                    Body.linearVelocity = swing % 0.5f < 0.24f ? aim * SlashSpeed : Vector2.zero;
                    if (!hit && swing % 0.5f < 0.24f && TryHitAt((Vector2)transform.position + aim * 0.6f, 1.05f, 0.65f)) hit = true;
                    if (state == State.Slash && swing >= 1f) Enter(State.Land);
                    break;
                case State.Inhale: // aviso: baixa a cabeça e puxa o ar
                    Stand();
                    Act(Motion.Warn3, Elapsed / InhaleSeconds);
                    if (Elapsed < InhaleSeconds) return;
                    Enter(State.Howl);
                    SoundPlayer.PlayAt(Sfx.WolfHowl, transform.position);
                    ScreamRing.Spread(this, effects, effects.howl, (Vector2)transform.position + Vector2.up * 0.4f, 0.35f, Aftermath.Shove);
                    foreach (var other in Alive) if (other != this && Vector2.Distance(other.transform.position, transform.position) < CallRange) other.Rouse();
                    break;
                case State.Howl:
                    Stand();
                    Loop(Motion.Strike3, 7f);
                    if (Elapsed > HowlSeconds) Enter(State.Chase);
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
