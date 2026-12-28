using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Criatura grande e lenta, de golpe forte com aviso longo: o troll e o enraizado.
    /// O enraizado também se disfarça: parado, é uma árvore seca.
    /// </summary>
    public sealed class Brute : Enemy
    {
        enum State { Disguised, Waking, Idle, Walk, Windup, Strike, Tired }

        const float WakeDistance = 2.3f, WakeSeconds = 0.7f, StrikeSeconds = 0.42f;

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

        public bool IsDisguised => state == State.Disguised;
        public override bool IsChasing => base.IsChasing && !IsDisguised;
        // só um bom bloqueio interrompe quem é grande; pancada, não
        protected override bool FlinchesWhenHit => false;
        protected override bool ShowsPain => state is not (State.Windup or State.Strike);
        float Elapsed => Now - since;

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
                    if (!Hunts || distance >= strikeDistance) return;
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
                case State.Tired:
                    Stand();
                    Loop(Motion.Tired, 4f);
                    if (Elapsed > tiredSeconds) Enter(State.Walk);
                    break;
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
