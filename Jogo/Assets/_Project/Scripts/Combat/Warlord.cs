using System;
using System.Collections;
using System.Linq;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Os chefes dos capítulos 8 a 10. Cada um tem uma regra, e fora dela o golpe quase não pega. Dhormyn: ele investe em linha reta, e
    /// só se machuca quando acerta uma pedra. Fyxes: abre a guarda quando a sequência dela não acerta ninguém. Aluzius: fora da
    /// lanterna acesa o herói perde vida, e ele só apanha dentro da luz. Borius usa as três, uma por vez, e no fim só cede quando o
    /// herói alcança as vozes de quem ficou do lado dele.
    /// </summary>
    public sealed class Warlord : Enemy
    {
        public enum Rule { Terrain, Duel, Lantern, All }

        const float Guarded = 0.12f, LightRadius = 3.3f, LightLasts = 9f, DarkEvery = 1.4f, Leash = 15f, VoiceReach = 1.2f;
        static readonly float[] Floors = { 0.75f, 0.5f, 0.25f, 0.03f };

        [SerializeField] Rule rule;
        [Tooltip("As pedras do Dhormyn, as lanternas do Aluzius ou, com Borius, as duas coisas. O primeiro filho de cada uma é a luz.")]
        [SerializeField] SpriteRenderer[] pieces;
        [Tooltip("A marca guardada quando a luta acaba.")]
        [SerializeField] string beaten;

        Coroutine act;
        float openUntil, nextDark, lightUntil, restUntil;
        int phase, lit;
        bool[] heard;

        public bool IsOver { get; private set; }
        public int Phase => phase;
        public Rule Current => rule != Rule.All ? rule : phase switch { 0 => Rule.Duel, 1 => Rule.Terrain, 2 => Rule.Lantern, _ => Rule.All };
        public Vector2 LitPlace => pieces[lit].transform.position;
        public SpriteRenderer[] Pieces => pieces;
        /// <summary>Dá para machucar agora?</summary>
        public bool IsOpen => !IsOver && (Now < openUntil || Current == Rule.Lantern && Vector2.Distance(transform.position, LitPlace) < LightRadius);

        protected override Reach SecondReach => default;
        protected override Reach ThirdReach => default;
        protected override bool FlinchesWhenHit => false;
        protected override bool ShowsPain => act == null;
        protected override float Floor => rule == Rule.All ? Floors[Mathf.Min(phase, 3)] : 0.03f;
        public override bool CanBeHit => base.CanBeHit && !IsOver;
        public override bool IsChasing => !IsOver;
        protected override float Accepts(DamageKind kind) => IsOver ? 0f : IsOpen ? 1f : Guarded;

        protected override void Awake()
        {
            base.Awake();
            Raise();
        }

        void Raise()
        {
            heard = new bool[pieces.Length];
            foreach (var piece in pieces) piece.enabled = true;
            Shine();
        }

        /// <summary>Que luzes ficam acesas: uma só na regra da lanterna, e na última parte as vozes que faltam alcançar.</summary>
        void Shine()
        {
            for (int i = 0; i < pieces.Length; i++)
                if (pieces[i].transform.childCount > 0)
                    pieces[i].transform.GetChild(0).gameObject.SetActive(!IsOver && (Current == Rule.Lantern && i == lit || Current == Rule.All && !heard[i]));
        }

        protected override void OnHurt()
        {
            if (IsOver || Share > Floor + 0.001f) return;
            if (act != null) StopCoroutine(act);
            openUntil = 0f;
            if (rule == Rule.All && phase < 3)
            {
                phase++;
                Raise();
                act = StartCoroutine(Shift());
                return;
            }
            IsOver = true;
            Shine();
            act = StartCoroutine(End());
        }

        IEnumerator Shift()
        {
            Stand();
            Cry();
            CameraShake.Kick(4f);
            yield return Wait(1.6f, t => Act(Motion.Warn, t));
            act = null;
        }

        IEnumerator End()
        {
            Stand();
            CameraShake.Kick(4f);
            yield return Wait(1.6f, t => Act(Motion.Dazed, t));
            hero.Growth.Gain(hero.Growth.WorthOf(data.Experience, Level));
            hero.Story.Add(beaten);
            act = null;
        }

        IEnumerator Wait(float seconds, Action<float> step)
        {
            for (float t = 0f; t < seconds; t += IsPaused ? 0f : Time.deltaTime)
            {
                step?.Invoke(t / seconds);
                yield return null;
            }
        }

        protected override void Think()
        {
            if (act != null) return;
            if (IsOver)
            {
                Stand();
                Loop(Motion.Tired, 7f);
                return;
            }
            if (Now < openUntil)
            {
                Stand();
                Loop(Motion.Dazed, 7f);
                return;
            }
            if (Vector2.Distance(HeroPlace, Home) > Leash)
            {
                if (ToHome.magnitude > 0.5f) Walk(ToHome, data.Speed);
                else { Stand(); Loop(Motion.Idle, 9f); }
                return;
            }
            if (Current == Rule.Lantern) Darken();
            if (Current == Rule.All && Listen()) return;
            if (Now < restUntil)
            {
                Stand();
                Face(ToHero.x);
                Loop(Motion.Idle, 9f);
                return;
            }
            switch (Current)
            {
                case Rule.Terrain:
                    act = StartCoroutine(Charge());
                    break;
                case Rule.Lantern when ToHero.magnitude is > 2.2f and < 7f:
                    act = StartCoroutine(Hook());
                    break;
                default:
                    if (ToHero.magnitude > 2.4f) Walk(ToHero, data.Speed);
                    else act = StartCoroutine(Cuts());
                    break;
            }
        }

        /// <summary>A arma dispara, e o quadro do impacto fica parado mais que os outros: é ele que dá o peso.</summary>
        static float Swing(float t) => t < 0.2f ? t / 0.2f * 0.29f : t < 0.55f ? 0.3f : 0.3f + (t - 0.55f) / 0.45f * 0.7f;

        // ---------------------------------------------------------------- Dhormyn
        IEnumerator Charge()
        {
            Stand();
            Face(ToHero.x);
            Threaten();
            yield return Wait(0.95f, t => Act(Motion.Warn, t));
            Vector2 way = ToHero.normalized;
            Cry();
            bool hit = false, crashed = false;
            for (float t = 0f; t < 1.15f && !crashed; t += IsPaused ? 0f : Time.deltaTime)
            {
                Act(Motion.Strike, t / 1.15f);
                Body.linearVelocity = IsPaused ? Vector2.zero : way * 9.5f;
                if (!hit) hit = TryHitAt((Vector2)transform.position + way * 0.8f, 1.35f);
                foreach (var piece in pieces.Where(p => p.enabled && Vector2.Distance(p.transform.position, transform.position) < 1.7f))
                {
                    piece.enabled = false;
                    crashed = true;
                }
                yield return null;
            }
            Stand();
            if (crashed)
            {
                SoundPlayer.PlayAt(Sfx.RockBreak, transform.position);
                CameraShake.Kick(5f);
                openUntil = Now + 5f;
                if (!pieces.Any(p => p.enabled)) foreach (var piece in pieces) piece.enabled = true; // a serra tem pedra de sobra
            }
            else yield return Wait(0.8f, t => Act(Motion.Tired, t));
            act = null;
        }

        // ---------------------------------------------------------------- Fyxes
        IEnumerator Cuts()
        {
            bool landed = false;
            foreach (float warn in new[] { 0.7f, 0.38f, 0.95f })
            {
                Stand();
                Face(ToHero.x);
                Threaten();
                yield return Wait(warn, t => Act(Motion.Warn, t));
                Vector2 way = ToHero.normalized;
                Cry();
                float before = Target.Vitals.Health;
                StrikeFrom((Vector2)transform.position + way * 1.3f, 1.5f, 0.8f, Aftermath.None, way);
                landed |= Target.Vitals.Health < before;
                yield return Wait(0.4f, t =>
                {
                    Act(Motion.Strike, Swing(t));
                    Body.linearVelocity = t < 0.35f ? way * 6f : Vector2.zero;
                });
            }
            Stand();
            if (!landed && Current == Rule.Duel) openUntil = Now + 3f;
            else restUntil = Now + 1.1f;
            act = null;
        }

        // ---------------------------------------------------------------- Aluzius
        void Darken()
        {
            if (Now > lightUntil)
            {
                lit = (lit + 1) % pieces.Length;
                lightUntil = Now + LightLasts;
                nextDark = Now + 3f; // tempo de chegar à outra
                Shine();
                SoundPlayer.PlayAt(Sfx.CastFire, LitPlace);
            }
            if (Now < nextDark || Vector2.Distance(HeroPlace, LitPlace) < LightRadius) return;
            nextDark = Now + DarkEvery;
            StrikeFrom(HeroPlace, 0.5f, 0.3f, Aftermath.None);
        }

        IEnumerator Hook()
        {
            Stand();
            Face(ToHero.x);
            Threaten();
            yield return Wait(0.85f, t => Act(Motion.Warn, t));
            Vector2 way = ToHero.normalized;
            Cry();
            if (ToHero.magnitude < 6f) Shove(-way);
            yield return Wait(0.45f, t => Act(Motion.Strike, Swing(t)));
            TryHitAt((Vector2)transform.position + way * 0.9f, 1.5f);
            for (float t = 0f; t < 1.4f; t += IsPaused ? 0f : Time.deltaTime)
            {
                if (ToHero.magnitude > 1.8f) Walk(ToHero, data.Speed);
                else { Stand(); Loop(Motion.Tired, 8f); }
                yield return null;
            }
            restUntil = Now + 0.8f;
            act = null;
        }

        // ---------------------------------------------------------------- Borius
        /// <summary>Na última parte, cada luz é a voz de alguém. Com todas, ele não consegue mais se fechar.</summary>
        bool Listen()
        {
            for (int i = 0; i < pieces.Length; i++)
            {
                if (heard[i] || Vector2.Distance(pieces[i].transform.position, HeroPlace) > VoiceReach) continue;
                heard[i] = true;
                SoundPlayer.PlayAt(Sfx.MusicBox, HeroPlace);
                Shine();
            }
            if (!heard.All(h => h)) return false;
            openUntil = Now + 9999f;
            return true;
        }
    }
}
