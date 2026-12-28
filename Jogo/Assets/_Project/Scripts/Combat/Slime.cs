using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Anda aos pulos. De perto, se encolhe e se joga; de longe, cospe gosma que gruda nos pés. Os mais velhos incham e estouram em gotas.</summary>
    public sealed class Slime : Enemy
    {
        enum State { Rest, Hop, Coil, Leap, Settle, Rear, Spit, Swell, Pop }

        const float HopSeconds = 0.55f, CoilSeconds = 0.45f, LeapSeconds = 0.32f, SettleSeconds = 0.7f;
        const float LeapDistance = 1.7f, LeapSpeed = 5.6f, TakeOff = 0.17f, TouchDown = 0.7f;
        const float RearSeconds = 0.55f, SpitSeconds = 0.4f, SwellSeconds = 0.85f, PopSeconds = 0.5f;
        const int Drops = 7;

        State state;
        float since, restSeconds;
        Vector2 direction;
        bool landed;

        float Elapsed => Now - since;
        protected override Reach SecondReach => new(2f, 5.2f, 5f);
        protected override Reach ThirdReach => new(0f, 1.9f, 8f);
        protected override int ThirdFromLevel => 3;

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
                    if (Hunts && Wants(Attack.Third))
                    {
                        Begin(Attack.Third);
                        Enter(State.Swell);
                        return;
                    }
                    if (Hunts && Wants(Attack.Second))
                    {
                        Begin(Attack.Second);
                        Enter(State.Rear);
                        return;
                    }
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
                case State.Rear: // aviso: empina e enche a boca
                    Stand();
                    Act(Motion.Warn2, Elapsed / RearSeconds);
                    Face(ToHero.x);
                    if (Elapsed < RearSeconds) return;
                    Enter(State.Spit);
                    Cry();
                    EnemyShot.Lob(this, effects, new EnemyShot.Throw { Clip = effects.goo, End = effects.gooSplash, From = transform.position, Height = 0.7f, Seconds = 0.65f, Radius = 0.75f, Share = 0.7f, After = Aftermath.Chill, Sound = Sfx.BubblePop }, HeroPlace, 1.3f);
                    break;
                case State.Spit:
                    Act(Motion.Strike2, Elapsed / SpitSeconds);
                    if (Elapsed >= SpitSeconds) Enter(State.Settle);
                    break;
                case State.Swell: // aviso longo: incha até quase rasgar
                    Stand();
                    Act(Motion.Warn3, Elapsed / SwellSeconds);
                    if (Elapsed < SwellSeconds) return;
                    Enter(State.Pop);
                    Cry();
                    TryHit(1.05f);
                    float turn = Random.value * 360f;
                    for (int i = 0; i < Drops; i++)
                    {
                        Vector2 way = Quaternion.Euler(0f, 0f, turn + i * 360f / Drops) * Vector2.right;
                        EnemyShot.Fly(this, effects, new EnemyShot.Throw { Clip = effects.goo, End = effects.sporePop, From = (Vector2)transform.position + way * 0.4f, Height = 0.4f, Seconds = 0.5f, Radius = 0.32f, Share = 0.5f, After = Aftermath.Chill }, way * 5f);
                    }
                    break;
                case State.Pop:
                    Act(Motion.Strike3, Elapsed / PopSeconds);
                    if (Elapsed >= PopSeconds) Enter(State.Settle);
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
