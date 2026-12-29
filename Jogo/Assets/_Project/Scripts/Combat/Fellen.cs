using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;
using Random = UnityEngine.Random;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Fellen, a que pega o rosto de quem faz falta. Em cada rodada ela se esconde entre pessoas queridas, e só uma delas diz algo que
    /// o jogador viveu de verdade, conforme as escolhas dele. Bater não adianta: é ficar do lado de quem não mente. Aí os outros viram
    /// água, e ela aparece. Na última rodada, um dos rostos repete o que o jogador contou a ela no porto.
    /// </summary>
    public sealed class Fellen : Enemy
    {
        public const string Beaten = "Fellen:vencida", Fell = "Fellen:tentativa", Told = "Escolha:falta=";
        const float Exposed = 15f, SpearWarn = 1.05f, SpearRadius = 1.25f, SpearEvery = 4.2f, FirstRead = 6f;
        // onde ela para em cada rodada, e quantos rostos aparecem
        static readonly float[] Floors = { 0.66f, 0.33f, 0.06f };
        static readonly int[] Faces = { 3, 4, 5 };
        static readonly Vector2[] Ring = { new(-5.8f, 1.3f), new(0f, 1.8f), new(5.8f, 1.3f), new(-5.4f, -2.9f), new(5.4f, -2.9f) };

        [Serializable] sealed class Line
        {
            public string who, group;
            [Tooltip("A marca que torna a fala verdadeira. Vazia: sempre é. \"!\": nunca é.")] public string mark;
            public Sprite words;
        }

        [SerializeField] Rect arena;
        [SerializeField] BorrowedFace[] faces;
        [SerializeField] Line[] lines;
        [SerializeField] Sprite[] looks, notices, lures, spearFrames;
        [SerializeField] SpriteRenderer notice, spear;
        [Tooltip("Enquanto os rostos falam: ela, enorme, atrás dos espelhos, e o reflexo na água, que não mente.")]
        [SerializeField] SpriteRenderer looming, reflection;

        Coroutine act;
        float noticeUntil, exposedUntil, nextSpear, presence;
        bool started, fell, hidden = true;

        /// <summary>1 a 3, e 4 quando acabou.</summary>
        public int Round { get; private set; } = 1;
        public bool IsHidden => hidden;
        public IEnumerable<BorrowedFace> Standing => faces.Where(f => f.IsUp);
        public string LastNotice { get; private set; } = string.Empty;

        protected override Reach SecondReach => default;
        protected override Reach ThirdReach => default;
        protected override bool FlinchesWhenHit => false;
        protected override bool ShowsPain => act == null;
        protected override float Floor => Floors[Mathf.Min(Round, 3) - 1];
        public override bool CanBeHit => base.CanBeHit && !hidden;
        public override bool IsChasing => started && Round < 4;

        bool IsTrue(Line line) => line.mark.Length == 0 || line.mark != "!" && hero.Story.Has(line.mark);

        protected override void Awake()
        {
            base.Awake();
            notice.enabled = spear.enabled = false;
            Haunt(0f);
        }

        void LateUpdate()
        {
            SetVisible(!hidden);
            presence = Mathf.MoveTowards(presence, started && hidden && Round < 4 ? 1f : 0f, Time.deltaTime * 0.7f);
            Haunt(presence);
            if (Round < 4 && Target.Vitals.IsDown && !fell)
            {
                fell = true;
                hero.Story.Add(Fell);
            }
            if (notice.enabled && Time.time > noticeUntil) notice.enabled = false;
        }

        /// <summary>A sombra respira devagar. O reflexo treme com a água, sempre embaixo do herói.</summary>
        void Haunt(float amount)
        {
            looming.enabled = reflection.enabled = amount > 0.01f;
            if (amount <= 0.01f) return;
            float breath = Mathf.Sin(Time.time * 0.9f);
            looming.color = new Color(1f, 1f, 1f, amount * (0.86f + 0.14f * breath));
            looming.transform.position = Snapped(arena.center + new Vector2(0f, 3.8f + 0.12f * breath));
            reflection.color = new Color(1f, 1f, 1f, amount * (0.66f + 0.10f * Mathf.Sin(Time.time * 2.3f)));
            reflection.transform.position = Snapped(HeroPlace + new Vector2(0.07f * Mathf.Sin(Time.time * 1.7f), -0.35f));
        }

        void Say(string name, float seconds)
        {
            LastNotice = name;
            notice.sprite = notices.First(n => n.texture.name == "luta_" + name);
            notice.transform.position = (Vector3)Snapped(arena.center + Vector2.down * 1.1f);
            notice.enabled = true;
            noticeUntil = Time.time + seconds;
        }

        static Vector2 Snapped(Vector2 place) => new(Mathf.Round(place.x * 32f) / 32f, Mathf.Round(place.y * 32f) / 32f);

        // ---------------------------------------------------------------- os rostos
        void Gather()
        {
            hidden = true;
            Stand();
            var story = hero.Story;
            // só entra quem tem ao menos uma verdade com este jogador
            var groups = lines.GroupBy(l => l.group).Where(g => g.Any(IsTrue)).ToList();
            var people = groups.Select(g => g.First().who).Distinct().OrderBy(_ => Random.value).Take(Faces[Round - 1]).ToList();
            string honest = people[Random.Range(0, people.Count)];
            string told = story.Has(Told + "verdade") ? "verdade" : story.Has(Told + "mentira") ? "mentira" : null;
            // o que ela ouviu no porto volta na última rodada, na boca de quem mente
            string parrot = Round == 3 && told != null ? people.First(p => p != honest) : null;
            // quem perguntou o nome dela deixou uma dúvida: um rosto a menos
            if (Round == 3 && told == null) people.Remove(people.First(p => p != honest));
            var places = Ring.Take(people.Count).OrderBy(_ => Random.value).ToArray();
            for (int i = 0; i < people.Count; i++)
            {
                string who = people[i];
                bool tells = who == honest;
                var choices = groups.Where(g => g.First().who == who).SelectMany(g => g).Where(l => IsTrue(l) == tells).ToArray();
                var words = who == parrot ? lures.First(s => s.texture.name == "isca_" + told) : choices[Random.Range(0, choices.Length)].words;
                faces[i].Rise(Snapped(arena.center + places[i]), looks.First(s => s.texture.name == "copia_" + who), words, tells, Choose);
            }
            nextSpear = Now + FirstRead + people.Count;
            SoundPlayer.Play(Sfx.Whisper);
        }

        void Choose(BorrowedFace face)
        {
            if (act != null) StopCoroutine(act);
            act = null;
            spear.enabled = false;
            foreach (var other in faces.Where(f => f != face)) other.Burst();
            if (face.IsTrue)
            {
                Say("certo", 1.6f);
                SoundPlayer.Play(Sfx.MusicBox);
                act = StartCoroutine(Uncover(face));
                return;
            }
            face.Burst();
            Say("errou", 1.8f);
            Cry();
            CameraShake.Kick(3f);
            StrikeFrom(HeroPlace, 1f, 1.1f, Aftermath.Chill, HeroPlace - face.Position);
            act = StartCoroutine(Again(2.2f));
        }

        IEnumerator Again(float wait)
        {
            yield return Hold(wait, null);
            Gather();
            act = null;
        }

        IEnumerator Uncover(BorrowedFace face)
        {
            yield return Hold(1.1f, null);
            face.Burst();
            // ela estava no rosto mais longe
            Vector2 place = faces.Where(f => f != face).Select(f => f.Position).OrderByDescending(p => Vector2.Distance(p, HeroPlace)).First();
            // inteira na tela: ela é alta, e lá em cima só se veria a barra do cabelo
            place.x = Mathf.Clamp(place.x, HeroPlace.x - 5.5f, HeroPlace.x + 5.5f);
            place.y = Mathf.Clamp(place.y, HeroPlace.y - 2.5f, HeroPlace.y + 0.4f);
            transform.position = Snapped(place);
            hidden = false;
            Cry();
            CameraShake.Kick(2f);
            yield return Hold(1.4f, t => Act(Motion.Dazed, t));
            exposedUntil = Now + Exposed;
            act = null;
        }

        // ---------------------------------------------------------------- apanhar
        protected override float Accepts(DamageKind kind) => hidden || Round > 3 ? 0f : 1f;

        protected override void OnHurt()
        {
            if (hidden || Round > 3 || Share > Floor + 0.001f) return;
            Round++;
            if (act != null) StopCoroutine(act);
            spear.enabled = false;
            if (Round > 3)
            {
                act = StartCoroutine(End());
                return;
            }
            act = StartCoroutine(Dive());
        }

        IEnumerator Dive()
        {
            Stand();
            Cry();
            yield return Hold(1.2f, t => Act(Motion.Dazed, t));
            hidden = true;
            SoundPlayer.PlayAt(Sfx.Whirlpool, transform.position);
            yield return Hold(1f, null);
            if (Round == 3 && hero.Story.Has(Told + "nome")) Say("nome", 2.4f);
            Gather();
            act = null;
        }

        IEnumerator End()
        {
            foreach (var face in faces) face.Burst();
            Stand();
            CameraShake.Kick(3f);
            yield return Hold(1.2f, t => Act(Motion.Dazed, t));
            // sem rosto nenhum para pegar, ela fica no meio, perto do degrau
            hidden = true;
            SoundPlayer.PlayAt(Sfx.Water, transform.position);
            yield return Hold(0.6f, null);
            transform.position = Snapped(arena.center + Vector2.up * 1.5f);
            hidden = false;
            yield return Hold(1f, t => Act(Motion.Tired, t));
            hero.Growth.Gain(hero.Growth.WorthOf(data.Experience, Level));
            hero.Story.Add(Beaten);
        }

        // ---------------------------------------------------------------- agir
        protected override void Think()
        {
            if (!started)
            {
                started = true;
                Say(hero.Story.Has(Fell) ? "volta" : "comeco", 3.2f);
                act = StartCoroutine(Again(hero.Story.Has(Fell) ? 2.2f : 3.4f));
                return;
            }
            if (Round > 3)
            {
                Stand();
                if (act == null) Loop(Motion.Tired, 3f);
                return;
            }
            if (act != null) return;
            if (hidden)
            {
                Stand();
                if (Now < nextSpear) return;
                if (Round == 1 && LastNotice != "escuta") Say("escuta", 2.6f);
                act = StartCoroutine(Spear(Round));
                return;
            }
            if (Now > exposedUntil)
            {
                act = StartCoroutine(Dive());
                return;
            }
            if (ToHero.magnitude > 1.7f)
            {
                Walk(ToHero, data.Speed * (1f + 0.15f * Round));
                return;
            }
            act = StartCoroutine(Claw());
        }

        /// <summary>Espera no tempo da luta: se o herói abre a mochila, ela também espera.</summary>
        IEnumerator Hold(float seconds, Action<float> step)
        {
            for (float t = 0f; t < seconds; t += IsPaused ? 0f : Time.deltaTime)
            {
                step?.Invoke(t / seconds);
                yield return null;
            }
        }

        /// <summary>Quem demora a escutar apanha da água: um círculo avisa, e a ponta sobe ali.</summary>
        IEnumerator Spear(int times)
        {
            for (int i = 0; i < times; i++)
            {
                Vector2 place = HeroPlace;
                spear.transform.position = place;
                spear.enabled = true;
                yield return Hold(SpearWarn, t => spear.sprite = spearFrames[t < 0.5f ? 0 : 1]);
                SoundPlayer.PlayAt(Sfx.CastWater, place);
                StrikeFrom(place, SpearRadius, 0.8f, Aftermath.None);
                yield return Hold(0.36f, t => spear.sprite = spearFrames[2 + Mathf.Min(2, (int)(t * 3f))]);
                spear.enabled = false;
            }
            nextSpear = Now + SpearEvery;
            act = null;
        }

        IEnumerator Claw()
        {
            Stand();
            Face(ToHero.x);
            Threaten();
            yield return Hold(0.62f, t => Act(Motion.Warn, t));
            Vector2 way = ToHero.normalized;
            Cry();
            bool hit = false;
            yield return Hold(0.34f, t =>
            {
                Act(Motion.Strike, t);
                Body.linearVelocity = t < 0.5f ? way * 7f : Vector2.zero;
                if (!hit && t < 0.7f) hit = TryHitAt((Vector2)transform.position + way * 0.7f, 1.15f);
            });
            Stand();
            yield return Hold(0.95f, t => Act(Motion.Tired, t));
            act = null;
        }
    }
}
