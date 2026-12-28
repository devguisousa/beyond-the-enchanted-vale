using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Criatura grande e lenta, de golpe forte com aviso longo: o troll e o enraizado.
    /// O enraizado também se disfarça: parado, é uma árvore seca. O troll arremessa pedras e varre tudo em volta;
    /// o enraizado faz raízes brotarem sob os pés do herói e atira espinhos da copa.
    /// </summary>
    public sealed class Brute : Enemy
    {
        enum State { Disguised, Waking, Idle, Walk, Windup, Strike, Tired, Second, SecondStrike, Third, ThirdStrike }

        const float WakeDistance = 2.3f, WakeSeconds = 0.7f, StrikeSeconds = 0.42f;
        const float ThrowWindup = 1f, RootWindup = 0.7f, SweepWindup = 0.7f, ThornWindup = 0.65f, SweepRadius = 2.5f, RootEvery = 0.45f;
        const int Roots = 3, Thorns = 5;

        [SerializeField] bool disguised;
        [Tooltip("A que distância começa o golpe.")]
        [SerializeField] float strikeDistance = 1.7f;
        [Tooltip("Onde o golpe cai, à frente do corpo, e o tamanho da área.")]
        [SerializeField] float strikeForward = 1.2f, strikeRadius = 1.3f;
        [SerializeField] float windupSeconds = 0.8f, tiredSeconds = 1.4f;
        [SerializeField] bool shakesGround;

        State state;
        float since;
        Vector2 aim;
        int sent;

        public bool IsDisguised => state == State.Disguised;
        public override bool IsChasing => base.IsChasing && !IsDisguised;
        // só um bom bloqueio interrompe quem é grande; pancada, não
        protected override bool FlinchesWhenHit => false;
        protected override bool ShowsPain => state is not (State.Windup or State.Strike or State.Second or State.SecondStrike or State.Third or State.ThirdStrike);
        float Elapsed => Now - since;
        // o enraizado é o único dos grandes que se disfarça
        bool IsRooted => disguised;
        protected override Reach SecondReach => IsRooted ? new(1.6f, 6f, 6.5f) : new(2.6f, 7.5f, 6f);
        protected override Reach ThirdReach => IsRooted ? new(2f, 5.5f, 8f) : new(0f, 2.4f, 7f);
        float SecondWindup => IsRooted ? RootWindup : ThrowWindup;
        float ThirdWindup => IsRooted ? ThornWindup : SweepWindup;

        protected override void OnRevived() => Enter(disguised ? State.Disguised : State.Idle);
        protected override void OnInterrupted() => Enter(State.Tired);

        protected override void OnHurt()
        {
            if (state == State.Disguised) Enter(State.Waking);
            else if (state == State.Idle) Enter(State.Walk);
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
                case State.Disguised:
                    Stand();
                    Loop(Motion.Disguise, 0.5f);
                    if (distance < WakeDistance) Enter(State.Waking);
                    break;
                case State.Waking:
                    Stand();
                    Act(Motion.Wake, Elapsed / WakeSeconds);
                    if (Elapsed > WakeSeconds) Enter(State.Idle);
                    break;
                case State.Idle:
                    Stand();
                    Loop(Motion.Idle, 7f);
                    if (Hunts && Elapsed > 0.4f) Enter(State.Walk);
                    break;
                case State.Walk:
                    if (!Hunts && ToHome.magnitude < 0.2f)
                    {
                        Enter(disguised ? State.Disguised : State.Idle);
                        return;
                    }
                    Walk(Hunts ? ToHero : ToHome, data.Speed);
                    if (!Hunts) return;
                    if (Wants(Attack.Third))
                    {
                        Begin(Attack.Third);
                        Enter(State.Third);
                        return;
                    }
                    if (Wants(Attack.Second))
                    {
                        Begin(Attack.Second);
                        Enter(State.Second);
                        return;
                    }
                    if (distance >= strikeDistance) return;
                    Enter(State.Windup);
                    Threaten();
                    break;
                case State.Windup:
                    Stand();
                    Act(Motion.Warn, Elapsed / windupSeconds);
                    // mira até quase o fim: esquivar cedo demais não adianta
                    if (Elapsed < windupSeconds * 0.75f)
                    {
                        aim = ToHero.normalized;
                        Face(aim.x);
                    }
                    if (Elapsed < windupSeconds) return;
                    Enter(State.Strike);
                    Slam();
                    Cry();
                    break;
                case State.Strike:
                    Act(Motion.Strike, Elapsed / StrikeSeconds);
                    if (Elapsed > StrikeSeconds) Enter(State.Tired);
                    break;
                case State.Second:
                    Stand();
                    Act(Motion.Warn2, Elapsed / SecondWindup);
                    Face(ToHero.x);
                    if (Elapsed < SecondWindup) return;
                    sent = 0;
                    Enter(State.SecondStrike);
                    Cry();
                    if (!IsRooted) ThrowRock();
                    break;
                case State.SecondStrike:
                    if (!IsRooted)
                    {
                        Act(Motion.Strike2, Elapsed / 0.5f);
                        if (Elapsed > 0.5f) Enter(State.Tired);
                        return;
                    }
                    Loop(Motion.Strike2, 5f);
                    // cada raiz procura onde o herói está naquele instante: parar é o erro
                    if (sent < Roots && Elapsed > sent * RootEvery)
                    {
                        sent++;
                        GroundHazard.Rise(this, effects, effects.root, HeroPlace, 0.6f, 0.75f, 0.7f, Aftermath.None, Sfx.RootStrike);
                    }
                    if (Elapsed > Roots * RootEvery + 0.3f) Enter(State.Tired);
                    break;
                case State.Third:
                    Stand();
                    Act(Motion.Warn3, Elapsed / ThirdWindup);
                    if (Elapsed < ThirdWindup) return;
                    Enter(State.ThirdStrike);
                    Cry();
                    if (IsRooted) ShootThorns();
                    else Sweep();
                    break;
                case State.ThirdStrike:
                    Act(Motion.Strike3, Elapsed / StrikeSeconds);
                    if (Elapsed > StrikeSeconds) Enter(State.Tired);
                    break;
                case State.Tired:
                    Stand();
                    Loop(Motion.Tired, 4f);
                    if (Elapsed > tiredSeconds) Enter(State.Walk);
                    break;
            }
        }

        void ThrowRock()
        {
            var rock = new EnemyShot.Throw { Clip = effects.rock, End = effects.rockBreak, From = (Vector2)transform.position + ToHero.normalized * 0.7f, Height = 2.6f, Seconds = 0.75f, Radius = 1.05f, Share = 0.85f, After = Aftermath.Shove, Sound = Sfx.RockBreak, Shake = 4f };
            EnemyShot.Lob(this, effects, rock, HeroPlace, 1.1f);
        }

        /// <summary>A clava dá a volta: ficar nas costas dele não salva.</summary>
        void Sweep()
        {
            CameraShake.Kick(3f);
            if (TryHitAt(transform.position, SweepRadius, 0.8f) && Wounded) Shove(ToHero);
        }

        void ShootThorns()
        {
            for (int i = 0; i < Thorns; i++)
            {
                Vector2 way = Quaternion.Euler(0f, 0f, (i - (Thorns - 1) / 2f) * 17f) * ToHero.normalized;
                EnemyShot.Fly(this, effects, new EnemyShot.Throw { Clip = effects.thorn, Angles = 16, From = (Vector2)transform.position + way * 0.8f, Height = 1.6f, Seconds = 0.95f, Radius = 0.32f, Share = 0.45f }, way * 6.5f);
            }
        }

        void Slam()
        {
            Vector2 point = (Vector2)transform.position + aim * strikeForward;
            if (shakesGround)
            {
                Effect.Play(effects, effects.tremor, point + Vector2.down * 0.1f + Vector2.up * 0.6f, -20);
                GroundScar.Leave(effects, DamageKind.Physical, point, 1.7f);
                CameraShake.Kick(5f);
            }
            else Effect.Play(effects, effects.claw, (Vector2)transform.position + Vector2.up * 1.1f, 20, aim.x < 0f);
            TryHitAt(point, strikeRadius);
        }
    }
}
