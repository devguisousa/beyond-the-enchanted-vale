using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Mulher fantasma. Atravessa paredes, some, reaparece nas costas do herói e o toca.
    /// O toque tira pouca vida, mas gela: por um tempo, ele anda devagar. Também solta um lamento que se abre em anel,
    /// e chama mãos que saem do chão.
    /// </summary>
    public sealed class Ghost : Enemy
    {
        enum State { Drift, Vanish, Gone, Appear, Reach, Fade, Gather, Wail, Bend, Call }

        const float VanishDistance = 4.5f, BehindDistance = 1.15f, ReachRange = 1.35f, ChillSeconds = 2.6f;
        const float VanishSeconds = 0.34f, GoneSeconds = 0.7f, AppearSeconds = 0.5f, ReachSeconds = 0.4f, FadeSeconds = 1.1f;
        const float GatherSeconds = 0.7f, WailSeconds = 0.9f, BendSeconds = 0.6f, HandsEvery = 0.4f;
        const int Hands = 3;

        State state;
        float since, patience;
        bool hit;
        int called;

        /// <summary>Enquanto some, nada a acerta.</summary>
        public override bool CanBeHit => base.CanBeHit && state is not (State.Vanish or State.Gone);
        protected override bool MakesNoise => CanBeHit;
        float Elapsed => Now - since;
        protected override Enemy.Reach SecondReach => new(0f, 3.6f, 6f);
        protected override Enemy.Reach ThirdReach => new(1.5f, 6.5f, 8f);

        protected override void OnRevived()
        {
            patience = Random.Range(1f, 2.2f);
            Enter(State.Drift);
        }

        protected override void OnInterrupted() => Enter(State.Fade);

        void Enter(State next)
        {
            state = next;
            since = Now;
            SetVisible(next != State.Gone);
        }

        protected override void Think()
        {
            float distance = ToHero.magnitude;
            switch (state)
            {
                case State.Drift:
                    if (!Hunts && ToHome.magnitude < 0.3f)
                    {
                        Stand();
                        Loop(Motion.Idle, 8f);
                    }
                    else
                    {
                        // flutua: o compasso do pano não depende da velocidade
                        Vector2 goal = Hunts ? ToHero : ToHome;
                        Body.linearVelocity = goal.normalized * data.Speed;
                        Face(goal.x);
                        Loop(Motion.Walk, 9f);
                    }
                    if (!Hunts) return;
                    if (Wants(Attack.Third))
                    {
                        Begin(Attack.Third);
                        Enter(State.Bend);
                        return;
                    }
                    if (Wants(Attack.Second))
                    {
                        Begin(Attack.Second);
                        Enter(State.Gather);
                        return;
                    }
                    if (distance >= VanishDistance || Elapsed <= patience) return;
                    Enter(State.Vanish);
                    Threaten();
                    break;
                case State.Vanish:
                    Stand();
                    Act(Motion.Vanish, Elapsed / VanishSeconds);
                    if (Elapsed > VanishSeconds) Enter(State.Gone);
                    break;
                case State.Gone:
                    if (Elapsed < GoneSeconds) return;
                    Vector2 behind = (Vector2)hero.transform.position - hero.LookDirection.normalized * BehindDistance;
                    transform.position = behind;
                    Body.position = behind;
                    Face(ToHero.x);
                    Enter(State.Appear);
                    Cry();
                    break;
                case State.Appear: // aviso: dá tempo de virar ou esquivar
                    Stand();
                    Act(Motion.Warn, Elapsed / AppearSeconds);
                    if (Elapsed < AppearSeconds) return;
                    hit = false;
                    Enter(State.Reach);
                    break;
                case State.Reach:
                    Face(ToHero.x);
                    Act(Motion.Strike, Elapsed / ReachSeconds);
                    Body.linearVelocity = ToHero.normalized * 2.4f;
                    if (!hit && TryHit(ReachRange))
                    {
                        hit = true;
                        // quem desviou ou defendeu direito não gela
                        if (state == State.Reach && Wounded) Target.Chill(ChillSeconds);
                    }
                    if (state == State.Reach && Elapsed > ReachSeconds) Enter(State.Fade);
                    break;
                case State.Gather: // aviso: o cabelo se ergue inteiro
                    Stand();
                    Act(Motion.Warn2, Elapsed / GatherSeconds);
                    if (Elapsed < GatherSeconds) return;
                    Enter(State.Wail);
                    Cry();
                    ScreamRing.Spread(this, effects, effects.wail, (Vector2)transform.position + Vector2.up * 0.5f, 0.9f, Aftermath.Chill);
                    break;
                case State.Wail:
                    Stand();
                    Loop(Motion.Strike2, 8f);
                    if (Elapsed > WailSeconds) Enter(State.Fade);
                    break;
                case State.Bend: // aviso: desce os braços até o chão
                    Stand();
                    Act(Motion.Warn3, Elapsed / BendSeconds);
                    if (Elapsed < BendSeconds) return;
                    called = 0;
                    Enter(State.Call);
                    break;
                case State.Call:
                    Stand();
                    Loop(Motion.Strike3, 4f);
                    if (called < Hands && Elapsed > called * HandsEvery)
                    {
                        called++;
                        GroundHazard.Rise(this, effects, effects.hands, HeroPlace, 0.65f, 0.75f, 0.7f, Aftermath.Chill, Sfx.GhostVoice);
                    }
                    if (Elapsed > Hands * HandsEvery + 0.3f) Enter(State.Fade);
                    break;
                case State.Fade: // hora boa para atacar
                    Stand();
                    Loop(Motion.Tired, 5f);
                    if (Elapsed < FadeSeconds) return;
                    patience = Random.Range(0.8f, 2f);
                    Enter(State.Drift);
                    break;
            }
        }
    }
}
