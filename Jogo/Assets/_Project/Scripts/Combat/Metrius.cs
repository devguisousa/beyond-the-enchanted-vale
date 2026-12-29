using System.Collections;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Metrius, o escrivão. O que ele escreve acontece, e ele escreve antes. Três partes:
    /// o registro (golpe repetido "já consta" e não pega), o silêncio (o som some, e a tinta acha quem anda) e a página em branco
    /// (bater não adianta: ele apaga a lembrança entregue, linha por linha, e só os três sinos o param).
    /// </summary>
    public sealed class Metrius : Enemy
    {
        public const string Fight = "Metrius:luta", Beaten = "Metrius:vencido", Fell = "Metrius:tentativa";
        /// <summary>Quantas vezes o mesmo golpe vale, e quantos outros o liberam.</summary>
        public const int SameBlow = 3, Forget = 2;
        const float SecondFrom = 0.55f, ThirdFrom = 0.12f;
        const float HalfWarn = 1.7f, HereWarn = 1.15f, InkSeconds = 0.55f, BlotRadius = 1.45f, LineSeconds = 9f, PhraseSeconds = 2.4f;

        [Tooltip("O salão, em unidades do mundo.")]
        [SerializeField] Rect arena;
        [SerializeField] Transform desk;
        [SerializeField] Hush hush;
        [SerializeField] BossBell[] bells;
        [SerializeField] Collider2D door;
        [SerializeField] SpriteRenderer phrase, memory, flood, blot, chips;
        [SerializeField] Sprite[] phrases, memories, chipFrames;

        readonly Dictionary<string, int> record = new();
        readonly List<string> others = new();
        Hud hud;
        Coroutine act;
        float nextAct, phraseUntil;
        int turn, lines;
        bool started, fell;

        /// <summary>1 registro, 2 silêncio, 3 página em branco, 4 acabou.</summary>
        public int Phase { get; private set; } = 1;
        public int Rung => bells.Count(b => b.HasRung);
        public string LastPhrase { get; private set; } = string.Empty;
        public int LinesLeft => lines;

        protected override Reach SecondReach => default;
        protected override Reach ThirdReach => default;
        protected override bool FlinchesWhenHit => false;
        protected override bool ShowsPain => act == null;
        protected override float Floor => Phase == 1 ? SecondFrom : ThirdFrom;
        public override bool IsChasing => started && Phase < 4;

        protected override void Awake()
        {
            base.Awake();
            hud = FindFirstObjectByType<Hud>();
            phrase.enabled = memory.enabled = flood.enabled = blot.enabled = chips.enabled = false;
            door.enabled = false;
        }

        void OnDestroy() => Settle();

        /// <summary>Tudo o que ele mexeu fora dele volta ao lugar.</summary>
        void Settle()
        {
            if (hush != null) hush.Runs = false;
            if (hud != null) hud.StrikeOut(false);
            if (door != null) door.enabled = false;
        }

        void LateUpdate()
        {
            if (Phase < 4 && Target.Vitals.IsDown && !fell)
            {
                fell = true;
                hero.Story.Add(hero.Story.Has(Fell) ? Fell + "2" : Fell);
                Settle();
            }
            if (phrase.enabled && Time.time > phraseUntil) phrase.enabled = false;
        }

        // ---------------------------------------------------------------- escrever
        void Write(string name, float seconds = PhraseSeconds)
        {
            LastPhrase = name;
            phrase.sprite = phrases.First(p => p.texture.name == "luta_" + name);
            // sempre dentro da tela e do salão, um pouco acima do herói
            Vector2 place = HeroPlace + Vector2.up * 2.6f;
            place.x = Mathf.Clamp(place.x, arena.xMin + 4.5f, arena.xMax - 4.5f);
            place.y = Mathf.Clamp(place.y, arena.yMin + 1f, arena.yMax - 1.2f);
            phrase.transform.position = new Vector3(Mathf.Round(place.x * 32f) / 32f, Mathf.Round(place.y * 32f) / 32f);
            phrase.enabled = true;
            phraseUntil = Time.time + seconds;
        }

        // ---------------------------------------------------------------- apanhar
        protected override float Accepts(DamageKind kind)
        {
            if (!started || Phase > 2)
            {
                if (Phase == 3 && Time.time > phraseUntil) Write("nada", 1.6f);
                SoundPlayer.PlayAt(Sfx.Block, transform.position, 0.6f);
                return 0f;
            }
            record.TryGetValue(Blow, out int times);
            if (times >= SameBlow)
            {
                Write("consta", 1.1f);
                SoundPlayer.PlayAt(Sfx.Page, transform.position);
                return 0f;
            }
            record[Blow] = times + 1;
            // golpes diferentes empurram os antigos para fora da página
            others.Add(Blow);
            foreach (string known in record.Keys.ToArray())
                if (known != Blow && others.Count - 1 - others.LastIndexOf(known) >= Forget) record[known] = 0;
            return 1f;
        }

        protected override void OnHurt()
        {
            if (Phase == 1 && Share <= SecondFrom + 0.001f) Turn(2);
            else if (Phase == 2 && Share <= ThirdFrom + 0.001f) Turn(3);
        }

        void Turn(int next)
        {
            Phase = next;
            record.Clear();
            others.Clear();
            if (act != null) StopCoroutine(act);
            act = null;
            flood.enabled = blot.enabled = false;
            nextAct = Now + 2.6f;
            CameraShake.Kick(2f);
            if (next == 2)
            {
                Write("silencio");
                hush.Runs = true;
                hud.StrikeOut(true);
            }
            else StartCoroutine(Erase());
        }

        // ---------------------------------------------------------------- agir
        protected override void Think()
        {
            if (!started)
            {
                if (!arena.Contains(HeroPlace)) return;
                started = true;
                door.enabled = true;
                Write(hero.Story.Has(Fell + "2") ? "outra" : hero.Story.Has(Fell) ? "segunda" : "comeco");
                nextAct = Now + 2.8f;
            }
            if (Phase == 4)
            {
                Stand();
                Loop(Motion.Dazed, 3f);
                return;
            }
            if (act != null) return;
            if (Phase == 3)
            {
                Vector2 way = (Vector2)desk.position - (Vector2)transform.position;
                if (way.magnitude > 0.3f) Walk(way, data.Speed * 1.6f);
                else
                {
                    Stand();
                    Face(ToHero.x);
                    Loop(Motion.Idle, 5f);
                }
            }
            else if (ToHero.magnitude > 3.4f) Walk(ToHero, data.Speed);
            else if (ToHero.magnitude < 1.5f) Walk(-ToHero, data.Speed * 0.8f);
            else
            {
                Stand();
                Face(ToHero.x);
                Loop(Motion.Idle, 5f);
            }
            if (Now < nextAct) return;
            act = StartCoroutine(turn++ % 3 == 2 ? Half() : Here());
        }

        void Done(float rest)
        {
            act = null;
            nextAct = Now + rest * (Phase == 1 ? 1f : 0.8f);
        }

        /// <summary>Espera no tempo da luta: se o herói abre a mochila, a tinta também espera.</summary>
        IEnumerator Hold(float seconds, System.Action<float> step)
        {
            for (float t = 0f; t < seconds; t += IsPaused ? 0f : Time.deltaTime)
            {
                step?.Invoke(t / seconds);
                yield return null;
            }
        }

        /// <summary>"Vou riscar onde você está." E risca ali, mesmo que ele saia.</summary>
        IEnumerator Here()
        {
            Stand();
            Face(ToHero.x);
            Write("aqui", HereWarn + 0.4f);
            int times = Phase == 1 ? 1 : 2;
            for (int i = 0; i < times; i++)
            {
                Vector2 place = HeroPlace;
                blot.transform.position = place;
                blot.enabled = true;
                yield return Hold(i == 0 ? HereWarn : HereWarn * 0.75f, t =>
                {
                    Act(Motion.Warn, t);
                    blot.color = new Color(1f, 1f, 1f, 0.22f + 0.2f * t);
                });
                blot.color = Color.white;
                Cry();
                StrikeFrom(place, BlotRadius, 1f, Aftermath.None);
                yield return Hold(InkSeconds, t => { Act(Motion.Strike, t); blot.color = new Color(1f, 1f, 1f, 1f - t * t); });
                blot.enabled = false;
            }
            Done(1.5f);
        }

        /// <summary>Metade do salão some debaixo da tinta. A frase diz qual.</summary>
        IEnumerator Half()
        {
            Stand();
            // sempre o lado em que ele está: quem lê, sai a tempo
            Vector2 from = HeroPlace - arena.center;
            bool wide = turn % 2 == 0;
            string side = wide ? from.x < 0f ? "esquerda" : "direita" : from.y > 0f ? "cima" : "baixo";
            var half = side switch
            {
                "esquerda" => new Rect(arena.xMin, arena.yMin, arena.width / 2f, arena.height), "direita" => new Rect(arena.center.x, arena.yMin, arena.width / 2f, arena.height),
                "cima" => new Rect(arena.xMin, arena.center.y, arena.width, arena.height / 2f), _ => new Rect(arena.xMin, arena.yMin, arena.width, arena.height / 2f),
            };
            float near = wide ? Mathf.Abs(from.x) : Mathf.Abs(from.y);
            Write(side, HalfWarn + near * 0.2f);
            flood.transform.position = half.center;
            flood.size = half.size;
            flood.enabled = true;
            yield return Hold(HalfWarn + near * 0.2f, t =>
            {
                Act(Motion.Warn, t);
                flood.color = new Color(1f, 1f, 1f, 0.12f + 0.16f * t);
            });
            flood.color = new Color(1f, 1f, 1f, 0.94f);
            Cry();
            CameraShake.Kick(3f);
            if (half.Contains(HeroPlace)) StrikeFrom(HeroPlace, 1f, 1.4f, Aftermath.None, HeroPlace - (Vector2)transform.position);
            yield return Hold(InkSeconds, t => { Act(Motion.Strike, t); flood.color = new Color(1f, 1f, 1f, 0.94f * (1f - t * t)); });
            flood.enabled = false;
            Done(2f);
        }

        // ---------------------------------------------------------------- a página em branco
        /// <summary>A lembrança entregue aparece no chão, e ele a apaga de baixo para cima. Cada linha apagada dói. Acabou, ele a escreve de novo.</summary>
        IEnumerator Erase()
        {
            Write("apagar", 3.2f);
            string which = new[] { "sopa", "gancho" }.FirstOrDefault(m => hero.Story.Has("Escolha:lembranca=" + m)) ?? "hoje";
            var whole = memories.First(m => m.texture.name == "memoria_" + which);
            const int All = 4;
            memory.transform.position = new Vector3(arena.center.x, arena.center.y + 0.4f);
            foreach (var bell in bells) bell.Wake(Ring);
            while (Phase == 3)
            {
                for (lines = All; lines > 0 && Phase == 3; lines--)
                {
                    float cut = (All - lines) * 20f;
                    var piece = new Rect(0f, cut, whole.rect.width, whole.rect.height - cut);
                    memory.sprite = Sprite.Create(whole.texture, piece, new Vector2(0.5f, (whole.rect.height / 2f - cut) / piece.height), whole.pixelsPerUnit, 0, SpriteMeshType.FullRect);
                    memory.enabled = true;
                    memory.color = Color.white;
                    yield return Hold(LineSeconds, t => memory.color = new Color(1f, 1f, 1f, t > 0.75f && (int)(t * 40f) % 2 == 0 ? 0.55f : 1f));
                    if (Phase == 3) StrikeFrom(HeroPlace, 1f, 0.6f, Aftermath.None, Vector2.down);
                }
                memory.enabled = false;
                yield return Hold(1.5f, null);
            }
        }

        void Ring(BossBell bell)
        {
            StartCoroutine(Crack());
            CameraShake.Kick(4f);
            hush.Runs = Rung < bells.Length && Phase == 3 && hush.Runs;
            if (act != null) StopCoroutine(act);
            act = null;
            flood.enabled = blot.enabled = false;
            nextAct = Now + 3f;
            Write("sino", 1.8f);
            if (Rung == 1) hud.StrikeOut(false);
            if (Rung == 2) hush.Runs = false;
            if (Rung < bells.Length) return;
            Phase = 4;
            Settle();
            phrase.enabled = false;
            memory.enabled = false;
            StartCoroutine(End());
        }

        IEnumerator Crack()
        {
            chips.enabled = true;
            for (int i = 0; i < chipFrames.Length; i++)
            {
                chips.transform.position = transform.position + Vector3.up * 2.4f;
                chips.sprite = chipFrames[i];
                yield return new WaitForSeconds(0.08f);
            }
            chips.enabled = false;
        }

        IEnumerator End()
        {
            yield return new WaitForSeconds(1.6f);
            hero.Growth.Gain(hero.Growth.WorthOf(data.Experience, Level));
            hero.Story.Add(Beaten);
        }
    }
}
