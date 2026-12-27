using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Mulher fantasma. Atravessa paredes, some, reaparece nas costas do herói e o toca.
    /// O toque tira pouca vida, mas gela: por um tempo, ele anda devagar.
    /// </summary>
    public sealed class Ghost : Enemy
    {
        enum State { Drift, Vanish, Gone, Appear, Reach, Fade }

        const float VanishDistance = 4.5f, BehindDistance = 1.15f, ReachRange = 1.35f, ChillSeconds = 2.6f;

        State state;
        float since, patience;
        bool hit;

        protected override int HurtFrame => 18;
        protected override int DeathStart => 19;
        protected override int DeathFrames => 5;
        /// <summary>Enquanto some, nada a acerta.</summary>
        public override bool CanBeHit => base.CanBeHit && state is not (State.Vanish or State.Gone);
        float Elapsed => Time.time - since;

        protected override void OnRevived()
        {
            patience = Random.Range(1f, 2.2f);
            Enter(State.Drift);
        }

        protected override void OnInterrupted() => Enter(State.Fade);

        void Enter(State next)
        {
            state = next;
            since = Time.time;
            SetVisible(next != State.Gone);
        }

        protected override void Think()
        {
            float distance = ToHero.magnitude;
            bool hunting = distance < data.Sight && FromHome < data.Territory;
            switch (state)
            {
                case State.Drift:
                    Vector2 goal = hunting ? ToHero : Home - (Vector2)transform.position;
                    bool still = !hunting && goal.magnitude < 0.3f;
                    Body.linearVelocity = still ? Vector2.zero : goal.normalized * data.Speed;
                    if (!still) Face(goal.x);
                    Show((hunting ? 6 : 0) + (int)(Time.time * 7f) % 6);
                    if (hunting && distance < VanishDistance && Elapsed > patience) Enter(State.Vanish);
                    break;
                case State.Vanish:
                    Body.linearVelocity = Vector2.zero;
                    Show(Elapsed < 0.16f ? 12 : 13);
                    if (Elapsed > 0.32f) Enter(State.Gone);
                    break;
                case State.Gone:
                    if (Elapsed < 0.7f) return;
                    Vector2 behind = (Vector2)hero.transform.position - hero.LookDirection.normalized * BehindDistance;
                    transform.position = behind;
                    Body.position = behind;
                    Face(ToHero.x);
                    Enter(State.Appear);
                    Cry();
                    break;
                case State.Appear: // aviso: dá tempo de virar ou esquivar
                    Show(Elapsed < 0.15f ? 13 : 14);
                    if (Elapsed < 0.5f) return;
                    hit = false;
                    Enter(State.Reach);
                    break;
                case State.Reach:
                    Face(ToHero.x);
                    Show(Elapsed < 0.12f ? 15 : 16);
                    Body.linearVelocity = ToHero.normalized * 2.4f;
                    if (!hit && TryHit(ReachRange))
                    {
                        hit = true;
                        if (state == State.Reach) Target.Chill(ChillSeconds);
                    }
                    if (state == State.Reach && Elapsed > 0.4f) Enter(State.Fade);
                    break;
                case State.Fade: // hora boa para atacar
                    Body.linearVelocity = Vector2.zero;
                    Show(IsStunned ? HurtFrame : 17);
                    if (Elapsed < 1.1f) return;
                    patience = Random.Range(0.8f, 2f);
                    Enter(State.Drift);
                    break;
            }
        }
    }
}
