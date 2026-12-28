using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Anda aos pulos. Percebe o herói, chega perto, se encolhe e se joga.</summary>
    public sealed class Slime : Enemy
    {
        enum State { Rest, Hop, Coil, Leap, Settle }

        const float HopSeconds = 0.55f, CoilSeconds = 0.45f, LeapSeconds = 0.32f, SettleSeconds = 0.7f;
        const float LeapDistance = 1.7f, LeapSpeed = 5.6f, TakeOff = 0.17f, TouchDown = 0.7f;

        State state;
        float since, restSeconds;
        Vector2 direction;
        bool landed;

        float Elapsed => Now - since;

        protected override void OnRevived() => Rest(Random.Range(0.4f, 1.6f));
        protected override void OnInterrupted() => Rest(0.25f);

        void Rest(float seconds)
        {
            Enter(State.Rest);
            restSeconds = seconds;
        }

        void Enter(State next)
        {
            state = next;
            since = Now;
        }

        protected override void Think()
        {
            switch (state)
            {
                case State.Rest:
                    Stand();
                    Loop(Motion.Idle, 8f);
                    if (Hunts) Face(ToHero.x);
                    if (Elapsed < restSeconds) return;
                    if (Hunts && ToHero.magnitude < LeapDistance)
                    {
                        Enter(State.Coil);
                        Threaten();
                        return;
                    }
                    direction = Hunts ? ToHero.normalized : ToHome.magnitude > 1.5f ? ToHome.normalized : Random.insideUnitCircle.normalized;
                    Face(direction.x);
                    Enter(State.Hop);
                    break;
                case State.Hop:
                    float t = Elapsed / HopSeconds;
                    if (t < TakeOff) Act(Motion.Warn, t / TakeOff);
                    else if (t < TouchDown) Act(Motion.Strike, (t - TakeOff) / (TouchDown - TakeOff));
                    else Act(Motion.Tired, (t - TouchDown) / (1f - TouchDown));
                    Body.linearVelocity = t is > TakeOff and < TouchDown ? direction * (data.Speed * (Hunts ? 1.6f : 0.9f)) : Vector2.zero;
                    if (t >= 1f) Rest(Hunts ? 0.12f : Random.Range(1f, 2.6f));
                    break;
                case State.Coil: // aviso: encolhe antes de pular
                    Stand();
                    Act(Motion.Warn, Elapsed / CoilSeconds);
                    direction = ToHero.normalized;
                    Face(direction.x);
                    if (Elapsed < CoilSeconds) return;
                    landed = false;
                    Enter(State.Leap);
                    Cry();
                    break;
                case State.Leap:
                    Act(Motion.Strike, Elapsed / LeapSeconds);
                    Body.linearVelocity = direction * LeapSpeed;
                    if (!landed && TryHit(0.75f)) landed = true;
                    if (state == State.Leap && Elapsed >= LeapSeconds) Enter(State.Settle);
                    break;
                case State.Settle: // hora boa para atacar
                    Stand();
                    Act(Motion.Tired, Elapsed / 0.4f);
                    if (Elapsed >= SettleSeconds) Rest(0.2f);
                    break;
            }
        }
    }
}
