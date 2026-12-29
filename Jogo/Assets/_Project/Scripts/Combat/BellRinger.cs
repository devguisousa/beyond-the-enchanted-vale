using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Sound;
using EnchantedVale.Story;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Sineiro. Tem um sino no lugar da cabeça e não enxerga: vai aonde ouve barulho. Correr, golpear e bater em coisas o chama;
    /// andar devagar quase não faz som. Quieto, ajoelha, e parece só um sino caído.
    /// </summary>
    public sealed class BellRinger : Enemy
    {
        enum State { Kneel, Wake, Seek, Search, Raise, Smash, Lift, Ring, Wind, Sweep, Rest }

        // até onde cada coisa se ouve, em tiles
        const float RunLoudness = 9f, WalkLoudness = 1.3f, SwingLoudness = 6f, RunSpeed = 3.4f, StepSpeed = 0.5f, TouchDistance = 0.75f;
        const float WakeSeconds = 1.1f, SearchSeconds = 4f, RaiseSeconds = 0.8f, SmashSeconds = 0.6f, LiftSeconds = 0.6f, RingSeconds = 0.9f, WindSeconds = 0.55f, SweepSeconds = 0.55f, RestSeconds = 1.3f;
        const float StrikeDistance = 2.1f, SmashForward = 1.7f, SmashRadius = 1.15f, SweepRadius = 2.3f, Fresh = 0.9f, CallRange = 12f;
        const float BodyRadius = 0.42f, ThinkAgain = 0.6f, Moved = 1.1f;
        const int PathReach = 46;

        State state;
        float since, heardAt = -99f;
        Vector2 heard, aim;
        bool hit;
        Rigidbody2D heroBody;
        readonly List<Vector2> path = new();
        Vector2 pathGoal;
        float nextPath;

        float Elapsed => Now - since;
        public bool IsAsleep => state == State.Kneel;
        /// <summary>Onde ele acha que você está.</summary>
        public Vector2 Heard => heard;
        protected override bool FlinchesWhenHit => false;
        protected override bool ShowsPain => state is State.Seek or State.Search or State.Rest;
        protected override Reach SecondReach => new(0f, 6f, 8f);
        protected override Reach ThirdReach => new(0f, 2.3f, 4f);

        protected override void Awake()
        {
            base.Awake();
            heroBody = hero.GetComponent<Rigidbody2D>();
            Noise.Made += Listen;
        }

        void OnDestroy() => Noise.Made -= Listen;

        protected override void OnRevived()
        {
            heardAt = -99f;
            Enter(State.Kneel);
        }

        protected override void OnInterrupted() => Enter(State.Rest);
        protected override void OnHurt()
        {
            Hear(HeroPlace);
            if (state == State.Kneel) Enter(State.Wake);
        }

        void Enter(State next)
        {
            state = next;
            since = Now;
        }

        void Listen(Vector2 place, float reach)
        {
            if (this != null && !IsDead && Vector2.Distance(place, transform.position) < reach) Hear(place);
        }

        void Hear(Vector2 place)
        {
            heard = place;
            heardAt = Now;
        }

        static bool IsWall(Collider2D thing) => !thing.isTrigger && thing.attachedRigidbody == null;

        /// <summary>Para onde andar agora: direto, se nada estiver no meio, ou contornando paredes e passando pelas portas.</summary>
        Vector2 Toward(Vector2 goal)
        {
            Vector2 here = transform.position, straight = goal - here;
            if (!Physics2D.CircleCastAll(here, BodyRadius, straight.normalized, straight.magnitude).Any(h => IsWall(h.collider)))
            {
                path.Clear();
                return straight;
            }
            if (Now > nextPath && (path.Count == 0 || Vector2.Distance(goal, pathGoal) > Moved))
            {
                nextPath = Now + ThinkAgain;
                pathGoal = goal;
                path.Clear();
                path.AddRange(WayFinder.Find(here, goal, p => !Physics2D.OverlapCircleAll(p, BodyRadius).Any(IsWall), PathReach));
            }
            while (path.Count > 0 && Vector2.Distance(path[0], here) < 0.25f) path.RemoveAt(0);
            return path.Count > 0 ? path[0] - here : straight;
        }

        /// <summary>Quanto barulho o herói faz agora.</summary>
        float Loudness()
        {
            float speed = heroBody.linearVelocity.magnitude;
            float steps = speed > RunSpeed ? RunLoudness : speed > StepSpeed ? WalkLoudness : 0f;
            return Mathf.Max(steps, Target.IsSwinging ? SwingLoudness : 0f, TouchDistance);
        }

        protected override void Think()
        {
            if (ToHero.magnitude < Loudness()) Hear(HeroPlace);
            bool isFresh = Now - heardAt < Fresh;
            float distance = ToHero.magnitude;
            switch (state)
            {
                case State.Kneel:
                    Stand();
                    Loop(Motion.Disguise, 1f);
                    if (!isFresh) return;
                    SoundPlayer.PlayAt(Sfx.FarBell, transform.position);
                    Enter(State.Wake);
                    break;
                case State.Wake: // aviso longo: dá tempo de sair andando
                    Stand();
                    Act(Motion.Wake, Elapsed / WakeSeconds);
                    if (Elapsed > WakeSeconds) Enter(State.Seek);
                    break;
                case State.Seek:
                    if (isFresh && distance < StrikeDistance)
                    {
                        Face(ToHero.x);
                        if (Wants(Attack.Third)) { Begin(Attack.Third); Enter(State.Wind); }
                        else if (Wants(Attack.Second)) { Begin(Attack.Second); Enter(State.Lift); }
                        else { Threaten(); Enter(State.Raise); }
                        return;
                    }
                    Vector2 way = heard - (Vector2)transform.position;
                    if (way.magnitude < 0.5f || Elapsed > 9f) Enter(State.Search);
                    else Walk(Toward(heard), data.Speed);
                    break;
                case State.Search: // para e escuta, virando de um lado para o outro
                    Stand();
                    Loop(Motion.Idle, 7f);
                    if (isFresh) Enter(State.Seek);
                    else if (Elapsed > SearchSeconds)
                    {
                        if (ToHome.magnitude < 0.5f) Enter(State.Kneel);
                        else
                        {
                            heard = Home;
                            Enter(State.Seek);
                        }
                    }
                    break;
                case State.Raise: // aviso: gira o badalo por cima
                    Stand();
                    Act(Motion.Warn, Elapsed / RaiseSeconds);
                    aim = (heard - (Vector2)transform.position).normalized;
                    Face(aim.x);
                    if (Elapsed < RaiseSeconds) return;
                    hit = false;
                    Cry();
                    CameraShake.Kick(4f);
                    Effect.Play(effects, effects.tremor, (Vector2)transform.position + aim * SmashForward, 1);
                    Enter(State.Smash);
                    break;
                case State.Smash:
                    Stand();
                    Act(Motion.Strike, Elapsed / SmashSeconds);
                    if (!hit && Elapsed < 0.2f) hit = TryHitAt((Vector2)transform.position + aim * SmashForward, SmashRadius);
                    if (state == State.Smash && Elapsed > SmashSeconds) Enter(State.Rest);
                    break;
                case State.Lift: // aviso: ergue o badalo na altura da cabeça
                    Stand();
                    Act(Motion.Warn2, Elapsed / LiftSeconds);
                    if (Elapsed < LiftSeconds) return;
                    SoundPlayer.PlayAt(Sfx.FarBell, transform.position);
                    CameraShake.Kick(3f);
                    ScreamRing.Spread(this, effects, effects.howl, (Vector2)transform.position + Vector2.up * 0.4f, 0.45f, Aftermath.Shove);
                    foreach (var other in Alive) if (other != this && Vector2.Distance(other.transform.position, transform.position) < CallRange) other.Rouse();
                    Enter(State.Ring);
                    break;
                case State.Ring:
                    Stand();
                    Loop(Motion.Strike2, 9f);
                    if (Elapsed > RingSeconds) Enter(State.Rest);
                    break;
                case State.Wind: // aviso: leva a corda para trás
                    Stand();
                    Act(Motion.Warn3, Elapsed / WindSeconds);
                    if (Elapsed < WindSeconds) return;
                    hit = false;
                    Cry();
                    Enter(State.Sweep);
                    break;
                case State.Sweep:
                    Stand();
                    Act(Motion.Strike3, Elapsed / SweepSeconds);
                    if (!hit && Elapsed is > 0.08f and < 0.4f && TryHitAt(transform.position, SweepRadius, 0.7f)) hit = true;
                    if (state == State.Sweep && Elapsed > SweepSeconds) Enter(State.Rest);
                    break;
                case State.Rest: // hora boa para atacar, ou para sair devagar
                    Stand();
                    Loop(Motion.Tired, 4f);
                    if (Elapsed > RestSeconds) Enter(isFresh ? State.Seek : State.Search);
                    break;
            }
        }
    }
}
