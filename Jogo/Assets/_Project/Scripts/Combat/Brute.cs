using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Criatura grande e lenta, de golpe forte com aviso longo: o troll e o enraizado.
    /// O enraizado também se disfarça: parado, é uma árvore seca.
    /// </summary>
    public sealed class Brute : Enemy
    {
        enum State { Disguised, Idle, Walk, Windup, Strike, Tired }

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
        protected override int HurtFrame => 18;
        protected override int DeathStart => 19;
        protected override int DeathFrames => 5;
        // só um bom bloqueio interrompe quem é grande; pancada, não
        protected override bool FlinchesWhenHit => false;
        protected override bool ShowsPain => state is not (State.Windup or State.Strike);
        float Elapsed => Time.time - since;

        protected override void OnRevived() => Enter(disguised ? State.Disguised : State.Idle);
        protected override void OnInterrupted() => Enter(State.Tired);

        protected override void OnHurt()
        {
            if (state is State.Disguised or State.Idle) Enter(State.Walk);
        }

        void Enter(State next)
        {
            state = next;
            since = Time.time;
        }

        protected override void Think()
        {
            float distance = ToHero.magnitude;
            bool hunting = distance < data.Sight && FromHome < data.Territory;
            switch (state)
            {
                case State.Disguised:
                    Body.linearVelocity = Vector2.zero;
                    Show(0);
                    if (distance < 2.3f) Enter(State.Idle);
                    break;
                case State.Idle:
                    Body.linearVelocity = Vector2.zero;
                    Show((disguised ? 2 : 0) + (int)(Time.time * 5f) % (disguised ? 4 : 6));
                    if (hunting && Elapsed > 0.5f) Enter(State.Walk);
                    break;
                case State.Walk:
                    Vector2 goal = hunting ? ToHero : Home - (Vector2)transform.position;
                    if (!hunting && goal.magnitude < 0.2f)
                    {
                        Enter(disguised ? State.Disguised : State.Idle);
                        return;
                    }
                    Show(6 + (int)(Time.time * 7f) % 6);
                    Face(goal.x);
                    Body.linearVelocity = goal.normalized * data.Speed;
                    if (hunting && distance < strikeDistance) Enter(State.Windup);
                    break;
                case State.Windup:
                    Body.linearVelocity = Vector2.zero;
                    Show(Elapsed < windupSeconds * 0.35f ? 12 : 13);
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
                    Show(14 + Mathf.Min(2, (int)(Elapsed * 12f)));
                    if (Elapsed > 0.4f) Enter(State.Tired);
                    break;
                case State.Tired:
                    Body.linearVelocity = Vector2.zero;
                    Show(IsStunned ? HurtFrame : 17);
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
                CameraShake.Kick(5f);
            }
            else Effect.Play(effects, effects.claw, (Vector2)transform.position + Vector2.up * 1.1f, 20, aim.x < 0f);
            TryHitAt(point, strikeRadius);
        }
    }
}
