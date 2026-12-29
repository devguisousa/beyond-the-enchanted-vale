using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Zeladora: a curandeira de pedra. Não quer ferir. Quando alcança o herói, ela o põe de volta na cama, na enfermaria.
    /// Na luz, dele ou de uma lâmpada acesa, para no meio do gesto.
    /// </summary>
    public sealed class Caretaker : Enemy
    {
        enum State { Still, Wake, Glide, Reach, Grab, Rest }

        const float WakeDistance = 4.2f, WakeSeconds = 1f, ReachDistance = 1.2f, ReachSeconds = 0.7f, GrabSeconds = 0.55f, TuckAfter = 0.3f, RestSeconds = 1.8f, HitRange = 0.95f, Gentle = 0.5f;

        [Tooltip("Ao lado da cama em que ela põe quem pega.")]
        [SerializeField] Transform bed;

        State state;
        float since;
        Vector2 aim;
        bool caught;

        float Elapsed => Now - since;
        public bool IsStill => state == State.Still;
        public bool IsLit => HeroLight.Reaches(transform.position) || CrystalLamp.Lights(transform.position);
        public override bool IsChasing => base.IsChasing && !IsStill;
        protected override bool FlinchesWhenHit => false;
        // só tem um gesto: segurar
        protected override Reach SecondReach => default;
        protected override Reach ThirdReach => default;
        protected override void OnRevived() => Enter(State.Still);
        protected override void OnInterrupted() => Enter(State.Rest);
        protected override void OnHurt()
        {
            if (state == State.Still) Enter(State.Wake);
        }

        void Enter(State next)
        {
            state = next;
            since = Now;
        }

        protected override void Think()
        {
            if (IsLit)
            {
                // o quadro fica o mesmo: ela volta a ser estátua, na pose em que estava
                Stand();
                since += Time.deltaTime;
                return;
            }
            switch (state)
            {
                case State.Still:
                    Stand();
                    Loop(Motion.Disguise, 0.5f);
                    if (Hunts && ToHero.magnitude < WakeDistance) Enter(State.Wake);
                    break;
                case State.Wake:
                    Stand();
                    Face(ToHero.x);
                    Act(Motion.Wake, Elapsed / WakeSeconds);
                    if (Elapsed > WakeSeconds) Enter(State.Glide);
                    break;
                case State.Glide:
                    if (!Hunts)
                    {
                        if (ToHome.magnitude < 0.3f) Enter(State.Still);
                        else Walk(ToHome, data.Speed);
                        return;
                    }
                    if (ToHero.magnitude < ReachDistance)
                    {
                        Threaten();
                        Enter(State.Reach);
                        return;
                    }
                    Walk(ToHero, data.Speed);
                    break;
                case State.Reach: // aviso: ergue os braços
                    Stand();
                    Act(Motion.Warn, Elapsed / ReachSeconds);
                    aim = ToHero.normalized;
                    Face(aim.x);
                    if (Elapsed < ReachSeconds) return;
                    Enter(State.Grab);
                    Cry();
                    caught = TryHitAt((Vector2)transform.position + aim * 0.6f, HitRange, Gentle) && Wounded;
                    break;
                case State.Grab:
                    Stand();
                    Act(Motion.Strike, Elapsed / GrabSeconds);
                    if (caught && Elapsed > TuckAfter) Tuck();
                    else if (Elapsed > GrabSeconds) Enter(State.Rest);
                    break;
                case State.Rest:
                    Stand();
                    Loop(Motion.Tired, 3f);
                    if (Elapsed > RestSeconds) Enter(State.Glide);
                    break;
            }
        }

        void Tuck()
        {
            caught = false;
            Enter(State.Rest);
            var hero = WorldAnchor.Hero;
            if (!hero.CanAct) return; // caiu, ou já está indo para outro lugar
            hero.Lock();
            SoundPlayer.Play(Sfx.Breath);
            WorldAnchor.Fader.FadeThrough(() =>
            {
                hero.Teleport(bed.position, Vector2.down);
                return "Alguém ajeita o lençol até o seu queixo.";
            }, hero.Unlock);
        }
    }
}
