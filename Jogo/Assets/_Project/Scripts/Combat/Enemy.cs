using System.Collections.Generic;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    public enum Presence { Always, Day, Night }

    /// <summary>Cada criatura tem três ataques. O primeiro é o de sempre; os outros têm distância e descanso próprios.</summary>
    public enum Attack { First, Second, Third }

    /// <summary>O que fica em quem foi ferido: nada, passos lentos ou um empurrão.</summary>
    public enum Aftermath { None, Chill, Shove }

    /// <summary>
    /// O que toda criatura tem: vida, dano, recuo, tontura, morte, itens, fraquezas e retorno.
    /// Morta, volta depois de algumas horas do jogo (Comeback), sempre fora da vista do herói. Viva, se refaz quando ele sai.
    /// O jeito de cada uma fica nas classes que herdam daqui.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(SpriteRenderer))]
    public abstract class Enemy : MonoBehaviour
    {
        const float DeathSeconds = 0.9f, BarSeconds = 3f, WakeUpDistance = 16f;
        const float PainSeconds = 0.26f, PushSeconds = 0.14f, MarkEvery = 0.6f;
        // metade da tela, em tiles, com folga para o maior corpo
        const float HalfViewWidth = 10f, HalfViewHeight = 5.7f, ViewMargin = 3f;
        // apanhar de longe: por um tempo ela persegue mesmo sem ver, e vai mais longe do que iria
        const float AngrySeconds = 6f, AngryTerritory = 1.7f, HomeDistance = 1f;
        // depois de alguns trancos seguidos, aguenta firme e revida
        const int FlinchesBeforeSteady = 3;
        // de vez em quando ela se faz ouvir, e quem presta atenção sabe o que há adiante
        const float ShortestQuiet = 5f, LongestQuiet = 13f, MurmurVolume = 0.8f, StepVolume = 0.9f;
        const float FlinchMemory = 2.2f, SteadySeconds = 1.8f;

        // depois de um ataque, os outros esperam um pouco: nunca vêm dois seguidos sem respiro
        const float BreathBetween = 1.6f, ChillSeconds = 1.5f, ShoveSpeed = 7f, ShoveSeconds = 0.16f;

        static readonly List<Enemy> alive = new();
        public static IReadOnlyList<Enemy> Alive => alive;

        [SerializeField] protected EnemyData data;
        [SerializeField] protected Sprite[] frames;
        [Tooltip("Na ordem de Motion.")]
        [SerializeField] MotionRange[] motions;
        [Tooltip("Pixels andados em um ciclo de passos: nessa conta o pé não desliza.")]
        [SerializeField] float stride = 32f;
        [SerializeField] protected PlayerController hero;
        [SerializeField] GameTime time;
        [SerializeField] SpriteRenderer shadow;
        [SerializeField] SpriteRenderer bar;
        [SerializeField] SpriteRenderer barFill;
        [SerializeField] protected EffectLibrary effects;
        [Tooltip("Quando aparece. À noite há menos criaturas, porém mais fortes.")]
        [SerializeField] Presence presence;
        [Tooltip("A gruta onde vive. Quando o herói sai dela, a criatura se refaz.")]
        [SerializeField] Rect area;
        [Tooltip("Zero: o nível da espécie.")]
        [SerializeField, Min(0)] int level;
        [Tooltip("Centena, dezena e unidade do nível, ao lado da barra de vida.")]
        [SerializeField] SpriteRenderer[] levelDigits;

        protected Rigidbody2D Body { get; private set; }
        protected HeroCombat Target { get; private set; }
        protected Vector2 Home { get; private set; }
        /// <summary>O tempo da criatura. Para junto com ela quando o herói conversa ou abre a mochila.</summary>
        protected float Now { get; private set; }
        /// <summary>Se o último golpe dela tirou vida.</summary>
        protected bool Wounded { get; private set; }

        SpriteRenderer image;
        Collider2D solid;
        float health, fullHealth, stunnedUntil, recoilUntil, pushUntil, tintUntil, barUntil, painStart = -9f, nextMark, deathStart = -1f;
        float angryUntil, heldUntil, steadyUntil, lastFlinch = -9f;
        int flinches, steps;
        float nextMurmur;
        bool present, heroWasHere, isNewDay, goingHome;
        float secondReady, thirdReady;

        /// <summary>De que distância até que distância um ataque serve, e quanto ele descansa.</summary>
        protected readonly struct Reach
        {
            public readonly float Near, Far, Wait;
            public Reach(float near, float far, float wait) => (Near, Far, Wait) = (near, far, wait);
        }

        protected abstract Reach SecondReach { get; }
        protected abstract Reach ThirdReach { get; }
        /// <summary>As mais fracas só aprendem o terceiro ataque a partir de um nível.</summary>
        protected virtual int ThirdFromLevel => 1;
        /// <summary>O próximo ataque, escolhido por fora. Nulo: ela decide.</summary>
        public Attack? Order { get; set; }
        /// <summary>Só o primeiro ataque, para medir um golpe de cada vez.</summary>
        public static bool OnlyFirst { get; set; }
        /// <summary>Com que o herói bateu agora: a arma, o especial, o contragolpe ou o elemento da magia.</summary>
        public static string Blow { get; set; } = string.Empty;
        /// <summary>Quanto da vida ainda tem, de 0 a 1.</summary>
        protected float Share => health / fullHealth;
        /// <summary>Quem tem regra própria decide quanto de um golpe passa.</summary>
        protected virtual float Accepts(DamageKind kind) => 1f;
        /// <summary>A vida que ela nunca perde por golpe. Zero: morre como as outras.</summary>
        protected virtual float Floor => 0f;

        public Vector2 HeroPlace => hero.transform.position;
        /// <summary>O herói conversa, mexe na mochila ou caiu: o que está no ar espera.</summary>
        public bool IsPaused => hero.IsLocked || Target.Vitals.IsDown;
        public EnemyData Kind => data;
        public float Radius => data.Radius;
        public float Health => health;
        public bool IsDead => deathStart >= 0f;
        /// <summary>Se um golpe a alcança agora.</summary>
        public virtual bool CanBeHit => present && !IsDead;
        public bool IsStunned => Now < stunnedUntil;
        /// <summary>Presa em uma bolha.</summary>
        public bool IsHeld => Now < heldUntil;
        protected bool IsNight => time.Clock.Hour is >= 20f or < 6f;
        public int Level => level > 0 ? level : data.Level;
        float Growth => 1f + EnemyData.PowerPerLevel * (Level - data.Level);
        float Power => Growth * (IsNight ? EnemyData.NightPower : 1f);
        protected Vector2 ToHero => (Vector2)hero.transform.position - (Vector2)transform.position;
        protected Vector2 ToHome => Home - (Vector2)transform.position;
        /// <summary>Persegue quem vê ou quem a feriu, até o limite do território. Passou dele, desiste até chegar perto de casa.</summary>
        protected bool Hunts { get; private set; }
        /// <summary>Persegue às claras. Quem está de tocaia não se entrega.</summary>
        public virtual bool IsChasing => Hunts;

        // o editor entra no modo de jogo sem recarregar o código, então limpa à mão
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear()
        {
            alive.Clear();
            OnlyFirst = false;
        }

        protected virtual void Awake()
        {
            if (hero == null) hero = WorldAnchor.Hero;
            if (time == null) time = WorldAnchor.Time;
            Body = GetComponent<Rigidbody2D>();
            image = GetComponent<SpriteRenderer>();
            solid = GetComponent<Collider2D>();
            Target = hero.GetComponent<HeroCombat>();
            Home = transform.position;
            present = BelongsNow;
            Id = $"{data.name}/{presence}@{Mathf.RoundToInt(Home.x * 32f)},{Mathf.RoundToInt(Home.y * 32f)}";
            Restore();
        }

        /// <summary>Estável: a espécie e o canto dela no mapa. Vai para o jogo salvo.</summary>
        public string Id { get; private set; }
        bool IsAway => Comeback.IsAway(Id, time.Clock.ElapsedMinutes, Comeback.CreatureHours);

        /// <summary>Ao carregar ou voltar a uma região: quem foi vencido há pouco ainda não está lá.</summary>
        public void Restore()
        {
            bool away = IsAway;
            double since = away ? Comeback.Gone[Id] : 0;
            Revive();
            if (!away) return;
            Comeback.Leave(Id, since);
            deathStart = Mathf.Max(0f, Time.time - DeathSeconds);
            SetPresent(present);
            image.enabled = shadow.enabled = false;
        }

        void OnEnable()
        {
            time.DayStarted += StartDay;
            // quem a história esconde e traz de volta precisa voltar também para a lista dos que apanham
            if (present && !IsDead && !alive.Contains(this)) alive.Add(this);
        }

        void OnDisable()
        {
            time.DayStarted -= StartDay;
            alive.Remove(this);
        }

        void StartDay(int day) => isNewDay = true;

        void Revive()
        {
            Comeback.Return(Id);
            deathStart = -1f;
            health = fullHealth = data.Health * Power;
            transform.position = Home;
            Body.position = Home;
            Body.linearVelocity = Vector2.zero;
            stunnedUntil = barUntil = recoilUntil = angryUntil = heldUntil = steadyUntil = 0f;
            painStart = lastFlinch = -9f;
            flinches = 0;
            isNewDay = goingHome = false;
            SetPresent(BelongsNow);
            OnRevived();
        }

        bool BelongsNow => presence == Presence.Always || presence == Presence.Night == IsNight;

        void SetPresent(bool value)
        {
            present = value;
            bool here = value && !IsDead;
            image.enabled = shadow.enabled = value;
            solid.enabled = here;
            if (here && !alive.Contains(this)) alive.Add(this);
            else if (!here) alive.Remove(this);
        }

        public static bool IsOnScreen(Vector2 place)
        {
            var camera = Camera.main;
            if (camera == null) return false;
            Vector2 offset = place - (Vector2)camera.transform.position;
            return Mathf.Abs(offset.x) < HalfViewWidth + ViewMargin && Mathf.Abs(offset.y) < HalfViewHeight + ViewMargin;
        }

        /// <summary>Nada aparece nem some na frente do jogador: espera ele sair da gruta ou o lugar deixar a tela.</summary>
        void ReturnWhenUnseen()
        {
            bool heroHere = area.Contains((Vector2)hero.transform.position);
            bool left = heroWasHere && !heroHere;
            heroWasHere = heroHere;
            if (IsDead)
            {
                if (!IsAway && Time.time - deathStart > DeathSeconds && !IsOnScreen(Home)) Revive();
            }
            else if (left || (isNewDay || present != BelongsNow) && !IsOnScreen(Home) && !IsOnScreen(transform.position)) Revive();
        }

        // ---------------------------------------------------------------- a cada quadro
        void Update()
        {
            ReturnWhenUnseen();
            ShowBar();
            if (IsDead)
            {
                float progress = (Time.time - deathStart) / DeathSeconds;
                if (progress < 1f) Act(Motion.Death, progress);
                else image.enabled = shadow.enabled = false;
                return;
            }
            if (!present) return;
            if (hero.IsLocked || Target.Vitals.IsDown || ToHero.magnitude > WakeUpDistance)
            {
                Body.linearVelocity = Vector2.zero;
                return;
            }
            Now += Time.deltaTime;
            image.color = Now < tintUntil ? new Color(1f, 0.5f, 0.45f) : IsHeld ? new Color(0.7f, 0.86f, 1f) : IsStunned ? new Color(0.78f, 0.8f, 1f) : Color.white;
            if (Now < recoilUntil)
            {
                if (InPain) ShowPain();
                if (Now > pushUntil) Body.linearVelocity = Vector2.zero;
                return;
            }
            if (IsStunned || IsHeld)
            {
                Body.linearVelocity = Vector2.zero;
                if (InPain) ShowPain();
                else Loop(Motion.Dazed, 4f);
                return;
            }
            DecideHunt();
            Think();
            Murmur();
            if (InPain && ShowsPain) ShowPain();
        }

        void DecideHunt()
        {
            bool angry = Now < angryUntil;
            float fromHome = ToHome.magnitude;
            if (fromHome > data.Territory * (angry ? AngryTerritory : 1f)) goingHome = true;
            else if (fromHome < HomeDistance) goingHome = false;
            bool wasHunting = Hunts;
            Hunts = !goingHome && (angry || ToHero.magnitude < data.Sight);
            if (!Hunts || wasHunting) return;
            // começa pelo ataque de sempre: os outros aparecem no meio da luta
            secondReady = Now + Random.Range(0.8f, 2.4f);
            thirdReady = Now + Random.Range(2.5f, 5f);
        }

        /// <summary>Se a presença dela pode ser ouvida agora. Quem se finge de árvore range do mesmo jeito.</summary>
        protected virtual bool MakesNoise => true;

        bool InPain => Now - painStart < PainSeconds;
        void ShowPain() => Act(Motion.Pain, (Now - painStart) / PainSeconds);

        // ---------------------------------------------------------------- para as criaturas
        protected abstract void Think();
        protected virtual void OnRevived() { }
        /// <summary>Apanhou ou ficou tonta: interrompe o que estava fazendo.</summary>
        protected virtual void OnInterrupted() { }
        /// <summary>Levou um golpe, mesmo que não tenha interrompido nada.</summary>
        protected virtual void OnHurt() { }
        /// <summary>Se um golpe comum a interrompe e empurra.</summary>
        protected virtual bool FlinchesWhenHit => true;
        /// <summary>Se a dor aparece no corpo agora. No meio de um ataque, o aviso do golpe vem primeiro.</summary>
        protected virtual bool ShowsPain => true;

        /// <summary>Se é hora de um dos outros ataques.</summary>
        protected bool Wants(Attack attack)
        {
            if (Order.HasValue) return Order == attack;
            if (OnlyFirst || attack == Attack.Third && Level < ThirdFromLevel) return false;
            var reach = attack == Attack.Second ? SecondReach : ThirdReach;
            float distance = ToHero.magnitude;
            return Now > (attack == Attack.Second ? secondReady : thirdReady) && distance > reach.Near && distance < reach.Far;
        }

        /// <summary>Começou um dos outros ataques: ele descansa, e o outro espera.</summary>
        protected void Begin(Attack attack)
        {
            Order = null;
            secondReady = Mathf.Max(secondReady, Now + BreathBetween);
            thirdReady = Mathf.Max(thirdReady, Now + BreathBetween);
            if (attack == Attack.Second) secondReady = Now + SecondReach.Wait * Random.Range(0.8f, 1.3f);
            else thirdReady = Now + ThirdReach.Wait * Random.Range(0.8f, 1.3f);
            Face(ToHero.x);
            Threaten();
        }

        /// <summary>Atiçada por outra: persegue mesmo sem ter visto.</summary>
        public void Rouse()
        {
            angryUntil = Mathf.Max(angryUntil, Now + AngrySeconds);
            goingHome = false;
        }

        protected void SetVisible(bool visible) => image.enabled = shadow.enabled = visible && present;

        protected void Loop(Motion motion, float fps) => image.sprite = frames[motions[(int)motion].Loop(Now, fps)];
        protected void Act(Motion motion, float progress) => image.sprite = frames[motions[(int)motion].At(progress)];

        /// <summary>Anda em uma direção, com os passos no compasso da velocidade.</summary>
        protected void Walk(Vector2 direction, float speed)
        {
            var walk = motions[(int)Motion.Walk];
            Face(direction.x);
            Body.linearVelocity = direction.normalized * speed;
            Loop(Motion.Walk, speed * 32f / stride * walk.count);
            if (data.Step == Sfx.None) return;
            // dois passos por ciclo, no compasso dos pés
            int now = (int)(Now * speed * 32f / stride * 2f);
            if (now != steps) SoundPlayer.PlayAt(data.Step, transform.position, StepVolume);
            steps = now;
        }

        /// <summary>O barulho de quem vai atacar: dá tempo de reagir mesmo sem olhar.</summary>
        protected void Threaten() => SoundPlayer.PlayAt(data.Warn, transform.position);

        void Murmur()
        {
            if (Now < nextMurmur) return;
            bool first = nextMurmur <= 0f;
            nextMurmur = Now + Random.Range(ShortestQuiet, LongestQuiet);
            if (!first && MakesNoise && !Hunts) SoundPlayer.PlayAt(data.Murmur, transform.position, MurmurVolume);
        }

        protected void Stand() => Body.linearVelocity = Vector2.zero;

        protected void Face(float x)
        {
            if (Mathf.Abs(x) > 0.05f) image.flipX = x < 0f;
        }

        /// <summary>O barulho do ataque dela.</summary>
        protected void Cry() => SoundPlayer.PlayAt(data.Attack, transform.position);

        /// <summary>Tenta acertar o herói se ele estiver perto. Verdadeiro se o golpe chegou nele, mesmo defendido.</summary>
        protected bool TryHit(float range) => TryHitAt(transform.position, range);

        /// <param name="share">Parte do dano dela.</param>
        protected bool TryHitAt(Vector2 point, float range, float share = 1f)
        {
            Wounded = false;
            if (Vector2.Distance(hero.transform.position, point) > range) return false;
            float before = Target.Vitals.Health;
            float stun = Target.TakeHit(data.Damage * Power * share, transform.position, data.Heavy);
            Wounded = Target.Vitals.Health < before;
            if (stun > 0f)
            {
                stunnedUntil = Now + stun;
                OnInterrupted();
            }
            return true;
        }

        /// <summary>O que ela jogou, fez brotar ou gritou chegou ao herói. Defender não a deixa tonta: ela está longe.</summary>
        /// <param name="way">De onde veio, para o escudo saber se estava virado para lá.</param>
        public bool StrikeFrom(Vector2 point, float range, float share, Aftermath after, Vector2 way = default)
        {
            if (Vector2.Distance(HeroPlace, point) > range) return false;
            float before = Target.Vitals.Health;
            Target.TakeHit(data.Damage * Power * share, HeroPlace - (way == default ? HeroPlace - point : way).normalized * 0.5f, false);
            if (Target.Vitals.Health >= before) return true;
            if (after == Aftermath.Chill) Target.Chill(ChillSeconds);
            else if (after == Aftermath.Shove) Shove(way == default ? HeroPlace - point : way);
            return true;
        }

        protected void Shove(Vector2 way) => hero.Drive(way.normalized * ShoveSpeed, ShoveSeconds);

        // ---------------------------------------------------------------- o que fazem com ela
        /// <summary>Arrastada por uma magia.</summary>
        public void Pull(Vector2 velocity)
        {
            if (!CanBeHit) return;
            Body.linearVelocity = velocity * (FlinchesWhenHit ? 1f : 0.5f);
            recoilUntil = pushUntil = Now + 0.06f;
        }

        /// <summary>Presa por um tempo. As grandes se soltam antes.</summary>
        public float Hold(float seconds)
        {
            if (!CanBeHit) return 0f;
            seconds *= FlinchesWhenHit ? 1f : 0.55f;
            heldUntil = Now + seconds;
            OnInterrupted();
            return seconds;
        }

        public void TakeHit(float damage, Vector2 push, DamageKind kind = DamageKind.Physical)
        {
            if (!CanBeHit) return;
            float passes = Accepts(kind);
            if (passes <= 0f) return;
            float factor = data.FactorFor(kind);
            health = Mathf.Max(Floor * fullHealth, health - damage * factor * passes);
            if (factor != 1f && Time.time > nextMark)
            {
                nextMark = Time.time + MarkEvery;
                AffinityMark.Show(effects, kind, factor > 1f, bar.transform.position + Vector3.up * 0.3f);
            }
            SoundPlayer.PlayAt(data.Voice, transform.position);
            painStart = Now;
            barUntil = Time.time + BarSeconds;
            angryUntil = Now + AngrySeconds;
            goingHome = false;
            if (FlinchesWhenHit && !IsSteady())
            {
                recoilUntil = Now + PainSeconds;
                pushUntil = Now + PushSeconds;
                Body.linearVelocity = push * data.Recoil;
                OnInterrupted();
            }
            else if (!ShowsPain) tintUntil = Now + 0.12f;
            OnHurt();
            if (health <= 0f) Die();
        }

        /// <summary>Quem apanha sem parar deixa de recuar por um instante, para poder reagir.</summary>
        bool IsSteady()
        {
            if (Now < steadyUntil) return true;
            flinches = Now - lastFlinch > FlinchMemory ? 1 : flinches + 1;
            lastFlinch = Now;
            if (flinches <= FlinchesBeforeSteady) return false;
            flinches = 0;
            steadyUntil = Now + SteadySeconds;
            return true;
        }

        void Die()
        {
            deathStart = Time.time;
            Comeback.Leave(Id, time.Clock.ElapsedMinutes);
            SoundPlayer.PlayAt(data.Death, transform.position);
            Body.linearVelocity = Vector2.zero;
            solid.enabled = false;
            image.color = Color.white;
            SetVisible(true);
            alive.Remove(this);
            hero.Growth.Gain(hero.Growth.WorthOf(Mathf.RoundToInt(data.Experience * Power), Level));
            float luck = IsNight ? 1.5f : 1f;
            foreach (var drop in data.Drops)
                if (Random.value < drop.chance * luck) Loot.Drop(drop.item, transform.position, hero, image.sharedMaterial);
        }

        // ---------------------------------------------------------------- barra e nível
        void ShowBar()
        {
            bool visible = present && !IsDead && image.enabled && Time.time < barUntil;
            bar.enabled = barFill.enabled = visible;
            ShowLevel(visible);
            if (visible) barFill.transform.localScale = new Vector3(Mathf.Clamp01(health / fullHealth), 1f, 1f);
        }

        /// <summary>O número fica vermelho quando a criatura está bem acima do herói.</summary>
        void ShowLevel(bool visible)
        {
            var color = Level - hero.Growth.Level >= 3 ? new Color(1f, 0.42f, 0.36f) : Color.white;
            for (int i = 0; i < levelDigits.Length; i++)
            {
                int place = levelDigits.Length - 1 - i, unit = place == 2 ? 100 : place == 1 ? 10 : 1, digit = Level / unit % 10;
                levelDigits[i].enabled = visible && (place == 0 || Level >= unit);
                if (!levelDigits[i].enabled) continue;
                levelDigits[i].sprite = effects.digits[digit];
                levelDigits[i].color = color;
            }
        }
    }
}
