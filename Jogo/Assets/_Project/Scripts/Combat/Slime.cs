using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Anda aos pulos. Percebe o herói, chega perto, se encolhe e se joga.</summary>
    public sealed class Slime : Enemy
    {
        enum State { Rest, Hop, Coil, Leap, Settle }

        const float HopSeconds = 0.55f, CoilSeconds = 0.45f, LeapSeconds = 0.32f, SettleSeconds = 0.7f;
        const float LeapDistance = 1.7f, LeapSpeed = 5.6f;

        State state;
        float since, restSeconds;
        Vector2 direction;
        bool landed;

        protected override int HurtFrame => 12;
        protected override int DeathStart => 13;
        protected override int DeathFrames => 5;

        float Elapsed => Time.time - since;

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
            since = Time.time;
        }

        protected override void Think()
        {
            bool hunting = ToHero.magnitude < data.Sight && FromHome < data.Territory;
            switch (state)
            {
                case State.Rest:
                    Body.linearVelocity = Vector2.zero;
                    Show((int)(Time.time * 6f) % 6);
                    if (hunting) Face(ToHero.x);
                    if (Elapsed < restSeconds) return;
                    if (hunting && ToHero.magnitude < LeapDistance)
                    {
                        Enter(State.Coil);
                        return;
                    }
                    direction = hunting ? ToHero.normalized : FromHome > 1.5f ? (Home - (Vector2)transform.position).normalized : Random.insideUnitCircle.normalized;
                    Face(direction.x);
                    Enter(State.Hop);
                    break;
                case State.Hop:
                    float t = Elapsed / HopSeconds;
                    Show(6 + Mathf.Min(5, (int)(t * 6f)));
                    Body.linearVelocity = t is > 0.17f and < 0.7f ? direction * (data.Speed * (hunting ? 1.6f : 0.9f)) : Vector2.zero;
                    if (t >= 1f) Rest(hunting ? 0.12f : Random.Range(1f, 2.6f));
                    break;
                case State.Coil: // aviso: encolhe antes de pular
                    Body.linearVelocity = Vector2.zero;
                    Show(Elapsed < CoilSeconds * 0.4f ? 6 : 10);
                    direction = ToHero.normalized;
                    Face(direction.x);
                    if (Elapsed < CoilSeconds) return;
                    landed = false;
                    Enter(State.Leap);
                    Cry();
                    break;
                case State.Leap:
                    Show(Elapsed < LeapSeconds * 0.5f ? 8 : 9);
                    Body.linearVelocity = direction * LeapSpeed;
                    if (!landed && TryHit(0.75f)) landed = true;
                    if (state == State.Leap && Elapsed >= LeapSeconds) Enter(State.Settle);
                    break;
                case State.Settle: // hora boa para atacar
                    Body.linearVelocity = Vector2.zero;
                    Show(Elapsed < 0.15f ? 10 : 11);
                    if (Elapsed >= SettleSeconds) Rest(0.2f);
                    break;
            }
        }
    }
}
