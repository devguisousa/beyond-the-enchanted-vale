using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Finge ser um cogumelo até alguém chegar perto. Acordado, defende o canto dele com uma nuvem
    /// de esporos e, se o herói se afasta, volta a dormir.
    /// </summary>
    public sealed class LivingFungus : Enemy
    {
        enum State { Asleep, Waking, Walk, Swell, Burst, Tired }

        const float WakeDistance = 1.7f, SwellDistance = 1.35f, CloudRange = 1.75f;
        const float WakeSeconds = 0.6f, SwellSeconds = 0.75f, BurstSeconds = 0.5f, TiredSeconds = 1.5f, CloudFps = 9f;

        [SerializeField] SpriteRenderer cloud;
        [SerializeField] Sprite[] cloudFrames;

        State state;
        float since, cloudStart = -1f;
        bool hit;

        public bool IsAsleep => state == State.Asleep;
        public override bool IsChasing => base.IsChasing && !IsAsleep;
        float Elapsed => Now - since;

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
            since = Now;
        }

        void LateUpdate()
        {
            int frame = cloudStart < 0f ? cloudFrames.Length : (int)((Time.time - cloudStart) * CloudFps);
            cloud.enabled = frame < cloudFrames.Length;
            if (cloud.enabled) cloud.sprite = cloudFrames[frame];
        }

        protected override void Think()
        {
            float distance = ToHero.magnitude;
            switch (state)
            {
                case State.Asleep:
                    Stand();
                    // um respiro raro denuncia quem presta atenção
                    Loop(Motion.Disguise, 0.6f);
                    if (distance < WakeDistance) Enter(State.Waking);
                    break;
                case State.Waking:
                    Stand();
                    Act(Motion.Wake, Elapsed / WakeSeconds);
                    if (Elapsed >= WakeSeconds) Enter(State.Walk);
                    break;
                case State.Walk:
                    if (!Hunts && ToHome.magnitude < 0.15f)
                    {
                        Enter(State.Asleep);
                        return;
                    }
                    Walk(Hunts ? ToHero : ToHome, data.Speed);
                    if (!Hunts || distance >= SwellDistance) return;
                    Enter(State.Swell);
                    Threaten();
                    break;
                case State.Swell: // aviso: incha antes de soltar os esporos
                    Stand();
                    Act(Motion.Warn, Elapsed / SwellSeconds);
                    if (Elapsed < SwellSeconds) return;
                    hit = false;
                    cloudStart = Time.time;
                    Enter(State.Burst);
                    Cry();
                    break;
                case State.Burst:
                    Act(Motion.Strike, Elapsed / BurstSeconds);
                    if (!hit && Elapsed < 0.3f && TryHit(CloudRange)) hit = true;
                    if (state == State.Burst && Elapsed >= BurstSeconds) Enter(State.Tired);
                    break;
                case State.Tired: // hora boa para atacar
                    Loop(Motion.Tired, 4f);
                    if (Elapsed >= TiredSeconds) Enter(State.Walk);
                    break;
            }
        }
    }
}
