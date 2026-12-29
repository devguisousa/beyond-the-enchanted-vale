using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Fera de galhos. Deitada, é um monte de lenha. Raspa o chão e investe em linha reta: se errar e bater em alguma coisa, fica tonta.
    /// De longe, sacode o corpo e solta farpas. De perto, empina e faz raízes subirem.
    /// </summary>
    public sealed class BranchBeast : Enemy
    {
        enum State { Pile, Wake, Walk, Paw, Charge, Crash, Shake, Burst, Rear, Stomp, Rest }

        const float WakeDistance = 2.4f, WakeSeconds = 0.8f, PawSeconds = 0.75f, ChargeSeconds = 0.85f, ChargeSpeed = 8.6f, CrashSeconds = 2f, ShakeSeconds = 0.6f, BurstSeconds = 0.45f, RearSeconds = 0.65f, StompSeconds = 0.5f, RestSeconds = 0.9f;
        const float ChargeNear = 1.4f, ChargeFar = 6f, HitRange = 0.95f, CheckEvery = 0.12f, StuckShare = 0.3f;
        const int Splinters = 8, Roots = 3;

        State state;
        float since, nextCharge, nextCheck;
        Vector2 aim, lastPlace;
        bool hit;

        float Elapsed => Now - since;
        public bool IsPile => state == State.Pile;
        public bool IsDizzy => state == State.Crash;
        public override bool IsChasing => base.IsChasing && !IsPile;
        protected override bool FlinchesWhenHit => state is not (State.Paw or State.Charge or State.Rear);
        protected override Reach SecondReach => new(1.6f, 5.5f, 6f);
        protected override Reach ThirdReach => new(0f, 2.6f, 7f);
        protected override void OnRevived() => Enter(State.Pile);
        protected override void OnInterrupted() => Enter(State.Rest);
        protected override void OnHurt()
        {
            if (state == State.Pile) Enter(State.Wake);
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
                case State.Pile:
                    Stand();
                    Loop(Motion.Disguise, 0.7f);
                    if (distance < WakeDistance) Enter(State.Wake);
                    break;
                case State.Wake:
                    Stand();
                    Face(ToHero.x);
                    Act(Motion.Wake, Elapsed / WakeSeconds);
                    if (Elapsed > WakeSeconds) Enter(State.Walk);
                    break;
                case State.Walk:
                    if (!Hunts)
                    {
                        if (ToHome.magnitude < 0.3f) Enter(State.Pile);
                        else Walk(ToHome, data.Speed);
                        return;
                    }
                    if (Wants(Attack.Third)) { Begin(Attack.Third); Enter(State.Rear); return; }
                    if (Wants(Attack.Second)) { Begin(Attack.Second); Enter(State.Shake); return; }
                    if (Now > nextCharge && distance is > ChargeNear and < ChargeFar || distance < HitRange)
                    {
                        Threaten();
                        Enter(State.Paw);
                        return;
                    }
                    Walk(ToHero, data.Speed);
                    break;
                case State.Paw: // aviso: raspa o chão. Mira até quase o fim
                    Stand();
                    Act(Motion.Warn, Elapsed / PawSeconds);
                    if (Elapsed < PawSeconds * 0.75f)
                    {
                        aim = ToHero.normalized;
                        Face(aim.x);
                    }
                    if (Elapsed < PawSeconds) return;
                    hit = false;
                    lastPlace = transform.position;
                    nextCheck = Now + CheckEvery;
                    nextCharge = Now + Random.Range(3f, 4.5f);
                    Cry();
                    Enter(State.Charge);
                    break;
                case State.Charge:
                    Loop(Motion.Strike, 14f);
                    // quase não saiu do lugar: bateu em parede, pilha ou máquina. No herói não conta
                    bool stuck = false;
                    if (Now >= nextCheck)
                    {
                        stuck = !hit && Vector2.Dot((Vector2)transform.position - lastPlace, aim) < ChargeSpeed * CheckEvery * StuckShare;
                        lastPlace = transform.position;
                        nextCheck = Now + CheckEvery;
                    }
                    if (stuck)
                    {
                        SoundPlayer.PlayAt(Sfx.RockBreak, transform.position);
                        CameraShake.Kick(4f);
                        Enter(State.Crash);
                        return;
                    }
                    Body.linearVelocity = aim * ChargeSpeed;
                    if (!hit && TryHitAt((Vector2)transform.position + aim * 0.5f, HitRange))
                    {
                        hit = true;
                        if (state == State.Charge && Wounded) Shove(aim);
                    }
                    if (state == State.Charge && Elapsed > ChargeSeconds) Enter(State.Rest);
                    break;
                case State.Crash: // a melhor hora para atacar
                    Stand();
                    Loop(Motion.Dazed, 4f);
                    if (Elapsed > CrashSeconds) Enter(State.Walk);
                    break;
                case State.Shake: // aviso: encolhe e treme
                    Stand();
                    Act(Motion.Warn2, Elapsed / ShakeSeconds);
                    Face(ToHero.x);
                    if (Elapsed < ShakeSeconds) return;
                    Cry();
                    float turn = Random.value * 45f;
                    for (int i = 0; i < Splinters; i++)
                    {
                        Vector2 way = Quaternion.Euler(0f, 0f, turn + i * 360f / Splinters) * Vector2.right;
                        EnemyShot.Fly(this, effects, new EnemyShot.Throw { Clip = effects.thorn, Angles = 16, From = (Vector2)transform.position + way * 0.7f, Height = 0.7f, Seconds = 0.8f, Radius = 0.3f, Share = 0.4f }, way * 6f);
                    }
                    Enter(State.Burst);
                    break;
                case State.Burst:
                    Act(Motion.Strike2, Elapsed / BurstSeconds);
                    if (Elapsed > BurstSeconds) Enter(State.Rest);
                    break;
                case State.Rear: // aviso: empina
                    Stand();
                    Act(Motion.Warn3, Elapsed / RearSeconds);
                    aim = ToHero.normalized;
                    Face(aim.x);
                    if (Elapsed < RearSeconds) return;
                    SoundPlayer.PlayAt(Sfx.Slam, transform.position);
                    CameraShake.Kick(3f);
                    for (int i = 1; i <= Roots; i++) GroundHazard.Rise(this, effects, effects.root, (Vector2)transform.position + aim * (0.6f + i * 0.95f), 0.25f + i * 0.16f, 0.7f, 0.6f, Aftermath.None, Sfx.RootStrike);
                    Enter(State.Stomp);
                    break;
                case State.Stomp:
                    Stand();
                    Act(Motion.Strike3, Elapsed / StompSeconds);
                    if (Elapsed > StompSeconds) Enter(State.Rest);
                    break;
                case State.Rest:
                    Stand();
                    Loop(Motion.Tired, 5f);
                    if (Elapsed > RestSeconds) Enter(State.Walk);
                    break;
            }
        }
    }
}
