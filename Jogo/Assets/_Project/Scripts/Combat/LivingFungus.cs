using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Finge ser um cogumelo até alguém chegar perto. Acordado, defende o canto dele com uma nuvem
    /// de esporos, com esporos que flutuam atrás de quem fugiu e, os mais velhos, com brotos que furam o chão em fila.
    /// Se o herói se afasta, volta a dormir.
    /// </summary>
    public sealed class LivingFungus : Enemy
    {
        enum State { Asleep, Waking, Walk, Swell, Burst, Tired, Tilt, Flick, Dig, Sprout }

        const float WakeDistance = 1.7f, SwellDistance = 1.35f, CloudRange = 1.75f;
        const float WakeSeconds = 0.6f, SwellSeconds = 0.75f, BurstSeconds = 0.5f, TiredSeconds = 1.5f, CloudFps = 9f;
        const float TiltSeconds = 0.55f, FlickSeconds = 0.4f, DigSeconds = 0.75f, SproutSeconds = 0.7f;
        const int Spores = 3, Sprouts = 4;

        [SerializeField] SpriteRenderer cloud;
        [SerializeField] Sprite[] cloudFrames;

        State state;
        float since, cloudStart = -1f;
        bool hit;

        public bool IsAsleep => state == State.Asleep;
        public override bool IsChasing => base.IsChasing && !IsAsleep;
        float Elapsed => Now - since;
        protected override Reach SecondReach => new(1.4f, 4.5f, 6f);
        protected override Reach ThirdReach => new(1.2f, 4f, 8f);
        protected override int ThirdFromLevel => 3;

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
                    if (!Hunts) return;
                    if (Wants(Attack.Third))
                    {
                        Begin(Attack.Third);
                        Enter(State.Dig);
                        return;
                    }
                    if (Wants(Attack.Second))
                    {
                        Begin(Attack.Second);
                        Enter(State.Tilt);
                        return;
                    }
                    if (distance >= SwellDistance) return;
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
                case State.Tilt: // aviso: joga o chapéu para trás
                    Stand();
                    Act(Motion.Warn2, Elapsed / TiltSeconds);
                    if (Elapsed < TiltSeconds) return;
                    Enter(State.Flick);
                    Cry();
                    for (int i = 0; i < Spores; i++)
                    {
                        Vector2 way = Quaternion.Euler(0f, 0f, (i - 1) * 48f + Random.Range(-8f, 8f)) * ToHero.normalized;
                        EnemyShot.Fly(this, effects, new EnemyShot.Throw { Clip = effects.spore, End = effects.sporePop, From = (Vector2)transform.position + way * 0.4f, Height = 1f, Seconds = 3.2f, Radius = 0.36f, Share = 0.4f, Homing = 75f }, way * Random.Range(1.6f, 2.1f));
                    }
                    break;
                case State.Flick:
                    Act(Motion.Strike2, Elapsed / FlickSeconds);
                    if (Elapsed >= FlickSeconds) Enter(State.Tired);
                    break;
                case State.Dig: // aviso: enterra o talo
                    Stand();
                    Act(Motion.Warn3, Elapsed / DigSeconds);
                    if (Elapsed < DigSeconds) return;
                    Enter(State.Sprout);
                    Vector2 line = ToHero.normalized;
                    for (int i = 0; i < Sprouts; i++)
                        GroundHazard.Rise(this, effects, effects.sprout, (Vector2)transform.position + line * (1f + i * 0.95f), 0.4f + i * 0.16f, 0.6f, 0.75f, Aftermath.None, Sfx.FungusBurst);
                    break;
                case State.Sprout:
                    Act(Motion.Strike3, Elapsed / SproutSeconds);
                    if (Elapsed >= SproutSeconds) Enter(State.Tired);
                    break;
                case State.Tired: // hora boa para atacar
                    Loop(Motion.Tired, 4f);
                    if (Elapsed >= TiredSeconds) Enter(State.Walk);
                    break;
            }
        }
    }
}
