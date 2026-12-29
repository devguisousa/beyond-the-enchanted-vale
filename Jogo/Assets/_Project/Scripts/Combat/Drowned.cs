using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Afogado. Espera debaixo d'água, só com os olhos de fora. Sobe quando alguém chega à beirada, agarra e puxa para dentro.
    /// Também cospe água de longe e bate no chão para chamar os outros. Fora d'água, é lento.
    /// </summary>
    public sealed class Drowned : Enemy
    {
        enum State { Lurk, Rise, Walk, Reach, Grab, Gulp, Spit, Lift, Slam, Rest }

        const float RiseSeconds = 0.75f, ReachSeconds = 0.55f, GrabSeconds = 0.5f, GulpSeconds = 0.6f, SpitSeconds = 0.5f, LiftSeconds = 0.65f, SlamSeconds = 0.6f, RestSeconds = 1f;
        const float GrabDistance = 1.35f, GrabRadius = 1f, PullSpeed = 6.5f, PullSeconds = 0.24f, Swimming = 2.1f, CallRange = 7f;

        State state;
        float since;
        Vector2 aim;
        bool hit;

        float Elapsed => Now - since;
        bool IsWet => WaterLevel.Covers(transform.position) || PortWater.Covers(transform.position);
        public bool IsLurking => state == State.Lurk;
        /// <summary>Debaixo d'água, nada o alcança.</summary>
        public override bool CanBeHit => base.CanBeHit && !(state == State.Lurk && IsWet);
        protected override bool MakesNoise => CanBeHit;
        protected override Reach SecondReach => new(2f, 5.5f, 5f);
        protected override Reach ThirdReach => new(0f, 3.2f, 9f);
        protected override void OnRevived() => Enter(State.Lurk);
        protected override void OnInterrupted() => Enter(State.Rest);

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
                case State.Lurk:
                    Stand();
                    if (IsWet) Loop(Motion.Disguise, 1.6f);
                    else Loop(Motion.Idle, 6f); // a água baixou, e ele ficou de pé no seco
                    if (!Hunts) return;
                    Face(ToHero.x);
                    Threaten();
                    Enter(IsWet ? State.Rise : State.Walk);
                    break;
                case State.Rise:
                    Stand();
                    Act(Motion.Wake, Elapsed / RiseSeconds);
                    if (Elapsed > RiseSeconds) Enter(State.Walk);
                    break;
                case State.Walk:
                    if (!Hunts)
                    {
                        if (ToHome.magnitude < 0.3f) Enter(State.Lurk);
                        else Walk(ToHome, data.Speed * (IsWet ? Swimming : 1f));
                        return;
                    }
                    if (Wants(Attack.Third))
                    {
                        Begin(Attack.Third);
                        Enter(State.Lift);
                        return;
                    }
                    if (Wants(Attack.Second))
                    {
                        Begin(Attack.Second);
                        Enter(State.Gulp);
                        return;
                    }
                    if (distance < GrabDistance)
                    {
                        Threaten();
                        Enter(State.Reach);
                        return;
                    }
                    Walk(ToHero, data.Speed * (IsWet ? Swimming : 1f));
                    break;
                case State.Reach: // aviso: recolhe os braços
                    Stand();
                    Act(Motion.Warn, Elapsed / ReachSeconds);
                    aim = ToHero.normalized;
                    Face(aim.x);
                    if (Elapsed < ReachSeconds) return;
                    hit = false;
                    Cry();
                    Enter(State.Grab);
                    break;
                case State.Grab:
                    Act(Motion.Strike, Elapsed / GrabSeconds);
                    Body.linearVelocity = Elapsed < 0.16f ? aim * 4.5f : Vector2.zero;
                    if (!hit && Elapsed < 0.3f && TryHitAt((Vector2)transform.position + aim * 0.8f, GrabRadius))
                    {
                        hit = true;
                        // quem foi pego é puxado para a água
                        if (state == State.Grab && Wounded) hero.Drive((Home - HeroPlace).normalized * PullSpeed, PullSeconds);
                    }
                    if (state == State.Grab && Elapsed > GrabSeconds) Enter(State.Rest);
                    break;
                case State.Gulp: // aviso: joga a cabeça para trás
                    Stand();
                    Act(Motion.Warn2, Elapsed / GulpSeconds);
                    Face(ToHero.x);
                    if (Elapsed < GulpSeconds) return;
                    Cry();
                    EnemyShot.Lob(this, effects, new EnemyShot.Throw { Clip = effects.goo, End = effects.gooSplash, From = transform.position, Height = 1.6f, Seconds = 0.7f, Radius = 0.8f, Share = 0.6f, After = Aftermath.Chill, Sound = Sfx.BubblePop }, HeroPlace, 1.6f);
                    Enter(State.Spit);
                    break;
                case State.Spit:
                    Stand();
                    Act(Motion.Strike2, Elapsed / SpitSeconds);
                    if (Elapsed > SpitSeconds) Enter(State.Rest);
                    break;
                case State.Lift: // aviso: ergue as duas mãos
                    Stand();
                    Act(Motion.Warn3, Elapsed / LiftSeconds);
                    if (Elapsed < LiftSeconds) return;
                    SoundPlayer.PlayAt(Sfx.Slam, transform.position);
                    CameraShake.Kick(3f);
                    ScreamRing.Spread(this, effects, effects.wail, (Vector2)transform.position + Vector2.up * 0.3f, 0.5f, Aftermath.Shove);
                    foreach (var other in Alive) if (other != this && other is Drowned && Vector2.Distance(other.transform.position, transform.position) < CallRange) other.Rouse();
                    Enter(State.Slam);
                    break;
                case State.Slam:
                    Stand();
                    Act(Motion.Strike3, Elapsed / SlamSeconds);
                    if (Elapsed > SlamSeconds) Enter(State.Rest);
                    break;
                case State.Rest: // hora boa para atacar
                    Stand();
                    Loop(Motion.Tired, 4f);
                    if (Elapsed > RestSeconds) Enter(State.Walk);
                    break;
            }
        }
    }
}
