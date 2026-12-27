using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Finge ser um cogumelo até alguém chegar perto. Acordado, defende o canto dele com uma nuvem
    /// de esporos e, se o herói se afasta, volta a dormir. Não persegue.
    /// </summary>
    public sealed class LivingFungus : Enemy
    {
        enum State { Asleep, Waking, Walk, Swell, Burst, Tired }

        const float WakeDistance = 1.7f, SwellDistance = 1.35f, CloudRange = 1.75f;
        const float WakeSeconds = 0.6f, SwellSeconds = 0.75f, BurstSeconds = 0.5f, TiredSeconds = 1.5f;

        [SerializeField] SpriteRenderer cloud;
        [SerializeField] Sprite[] cloudFrames;

        State state;
        float since, cloudStart = -1f;
        bool hit;

        public bool IsAsleep => state == State.Asleep;
        protected override int HurtFrame => 18;
        protected override int DeathStart => 19;
        protected override int DeathFrames => 5;

        float Elapsed => Time.time - since;

        protected override void Awake()
        {
            cloud.enabled = false;
            base.Awake();
        }

        protected override void OnRevived() => Enter(State.Asleep);
        protected override void OnInterrupted() => Enter(State.Walk);

        void Enter(State next)
        {
            state = next;
            since = Time.time;
        }

        void LateUpdate()
        {
            int frame = cloudStart < 0f ? cloudFrames.Length : (int)((Time.time - cloudStart) * 9f);
            cloud.enabled = frame < cloudFrames.Length;
            if (cloud.enabled) cloud.sprite = cloudFrames[frame];
        }

        protected override void Think()
        {
            float distance = ToHero.magnitude;
            switch (state)
            {
                case State.Asleep:
                    Body.linearVelocity = Vector2.zero;
                    Show(0);
                    if (distance < WakeDistance) Enter(State.Waking);
                    break;
                case State.Waking:
                    Show(1 + Mathf.Min(4, (int)(Elapsed / WakeSeconds * 5f)));
                    if (Elapsed >= WakeSeconds) Enter(State.Walk);
                    break;
                case State.Walk:
                    bool chasing = distance < data.Sight && FromHome < data.Territory;
                    Vector2 goal = chasing ? ToHero : Home - (Vector2)transform.position;
                    if (!chasing && goal.magnitude < 0.15f)
                    {
                        Enter(State.Asleep);
                        return;
                    }
                    Show(6 + (int)(Time.time * 9f) % 6);
                    Face(goal.x);
                    Body.linearVelocity = goal.normalized * data.Speed;
                    if (chasing && distance < SwellDistance) Enter(State.Swell);
                    break;
                case State.Swell: // aviso: incha antes de soltar os esporos
                    Body.linearVelocity = Vector2.zero;
                    Show(12 + Mathf.Min(2, (int)(Elapsed / SwellSeconds * 3f)));
                    if (Elapsed < SwellSeconds) return;
                    hit = false;
                    cloudStart = Time.time;
                    Enter(State.Burst);
                    Cry();
                    break;
                case State.Burst:
                    Show(15);
                    if (!hit && Elapsed < 0.3f && TryHit(CloudRange)) hit = true;
                    if (state == State.Burst && Elapsed >= BurstSeconds) Enter(State.Tired);
                    break;
                case State.Tired: // hora boa para atacar
                    Show(16 + (int)(Time.time * 3f) % 2);
                    if (Elapsed >= TiredSeconds) Enter(State.Walk);
                    break;
            }
        }
    }
}
