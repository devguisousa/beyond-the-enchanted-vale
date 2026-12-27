using System.Collections.Generic;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    public enum Presence { Always, Day, Night }

    /// <summary>
    /// O que toda criatura tem: vida, dano, recuo, tontura, morte, itens, fraquezas e retorno.
    /// Volta quando o herói sai da gruta, um tempo depois de morta ou no dia seguinte.
    /// O jeito de cada uma fica nas classes que herdam daqui.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(SpriteRenderer))]
    public abstract class Enemy : MonoBehaviour
    {
        const float DeathFps = 9f, BarSeconds = 3f, WakeUpDistance = 16f;
        const int PainFrames = 4;
        const float PainSeconds = 0.26f, PushSeconds = 0.14f, MarkEvery = 0.6f;
        /// <summary>Morta, volta depois deste tempo, desde que o herói não esteja por perto para ver.</summary>
        public const float ReturnSeconds = 90f, ReturnDistance = 12f;
        static readonly List<Enemy> alive = new();
        public static IReadOnlyList<Enemy> Alive => alive;

        [SerializeField] protected EnemyData data;
        [SerializeField] protected Sprite[] frames;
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
        [Tooltip("Dezena e unidade do nível, ao lado da barra de vida.")]
        [SerializeField] SpriteRenderer[] levelDigits;

        protected Rigidbody2D Body { get; private set; }
        protected HeroCombat Target { get; private set; }
        protected Vector2 Home { get; private set; }
        SpriteRenderer image;
        Collider2D solid;
        float health, stunnedUntil, recoilUntil, pushUntil, tintUntil, barUntil, painStart = -1f, nextMark, deathStart = -1f;
        bool present, heroWasHere;

        public float Radius => data.Radius;
        public float Health => health;
        public bool IsDead => deathStart >= 0f;
        /// <summary>Se um golpe a alcança agora.</summary>
        public virtual bool CanBeHit => present && !IsDead;
        public bool IsStunned => Time.time < stunnedUntil;
        protected bool IsNight => time.Clock.Hour is >= 20f or < 6f;
        public int Level => level > 0 ? level : data.Level;
        float Growth => 1f + EnemyData.PowerPerLevel * (Level - data.Level);
        float Power => Growth * (IsNight ? EnemyData.NightPower : 1f);
        protected Vector2 ToHero => (Vector2)hero.transform.position - (Vector2)transform.position;
        protected float FromHome => Vector2.Distance(transform.position, Home);

        // o editor entra no modo de jogo sem recarregar o código, então limpa à mão
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => alive.Clear();

        protected virtual void Awake()
        {
            Body = GetComponent<Rigidbody2D>();
            image = GetComponent<SpriteRenderer>();
            solid = GetComponent<Collider2D>();
            Target = hero.GetComponent<HeroCombat>();
            Home = transform.position;
            present = BelongsNow;
            Revive();
        }

        void OnEnable() => time.DayStarted += StartDay;

        void OnDisable()
        {
            time.DayStarted -= StartDay;
            alive.Remove(this);
        }

        void StartDay(int day) => Revive();

        void Revive()
        {
            deathStart = -1f;
            health = data.Health * Power;
            transform.position = Home;
            Body.position = Home;
            Body.linearVelocity = Vector2.zero;
            stunnedUntil = barUntil = recoilUntil = 0f;
            painStart = -1f;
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

        /// <summary>Refaz a criatura quando o herói deixa a gruta, ou longe dos olhos dele algum tempo depois.</summary>
        void ReturnWhenUnseen()
        {
            bool heroHere = area.Contains((Vector2)hero.transform.position);
            bool left = heroWasHere && !heroHere;
            heroWasHere = heroHere;
            if (left || IsDead && Time.time - deathStart > ReturnSeconds && Vector2.Distance(hero.transform.position, Home) > ReturnDistance) Revive();
        }

        bool InPain => painStart >= 0f && Time.time - painStart < PainSeconds;
        void ShowPain() => Show(frames.Length - PainFrames + (int)((Time.time - painStart) / PainSeconds * PainFrames));

        void Update()
        {
            ReturnWhenUnseen();
            ShowBar();
            image.color = Time.time < tintUntil ? new Color(1f, 0.5f, 0.45f) : IsStunned ? new Color(0.78f, 0.8f, 1f) : Color.white;
            if (IsDead)
            {
                int frame = (int)((Time.time - deathStart) * DeathFps);
                if (frame < DeathFrames) image.sprite = frames[DeathStart + frame];
                else image.enabled = shadow.enabled = false;
                return;
            }
            float distance = ToHero.magnitude;
            // aparece ou some só com o herói longe
            if (distance > WakeUpDistance && present != BelongsNow) Revive();
            if (!present) return;
            if (hero.IsLocked || Target.Vitals.IsDown || distance > WakeUpDistance)
            {
                Body.linearVelocity = Vector2.zero;
                return;
            }
            if (Time.time < recoilUntil)
            {
                if (InPain) ShowPain();
                if (Time.time > pushUntil) Body.linearVelocity = Vector2.zero;
                return;
            }
            if (IsStunned)
            {
                Body.linearVelocity = Vector2.zero;
                if (InPain) ShowPain();
                else Show(HurtFrame);
                return;
            }
            Think();
            if (InPain && ShowsPain) ShowPain();
        }

        // ---------------------------------------------------------------- para as criaturas
        protected abstract int HurtFrame { get; }
        protected abstract int DeathStart { get; }
        protected abstract int DeathFrames { get; }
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

        protected void SetVisible(bool visible) => image.enabled = shadow.enabled = visible && present;

        protected void Show(int frame) => image.sprite = frames[frame];
        protected void Face(float x)
        {
            if (Mathf.Abs(x) > 0.05f) image.flipX = x < 0f;
        }

        /// <summary>Arrastada por uma magia.</summary>
        public void Pull(Vector2 velocity)
        {
            if (!CanBeHit) return;
            Body.linearVelocity = velocity * (FlinchesWhenHit ? 1f : 0.5f);
            recoilUntil = pushUntil = Time.time + 0.06f;
        }

        /// <summary>O barulho do ataque dela.</summary>
        protected void Cry() => SoundPlayer.PlayAt(data.Attack, transform.position);

        /// <summary>Acerta o herói se ele estiver perto o bastante.</summary>
        protected bool TryHit(float range) => TryHitAt(transform.position, range);

        protected bool TryHitAt(Vector2 point, float range)
        {
            if (Vector2.Distance(hero.transform.position, point) > range) return false;
            float stun = Target.TakeHit(data.Damage * Power, transform.position, data.Heavy);
            if (stun > 0f)
            {
                stunnedUntil = Time.time + stun;
                OnInterrupted();
            }
            return true;
        }

        public void TakeHit(float damage, Vector2 push, DamageKind kind = DamageKind.Physical)
        {
            if (!CanBeHit) return;
            float factor = data.FactorFor(kind);
            health -= damage * factor;
            if (factor != 1f && Time.time > nextMark)
            {
                nextMark = Time.time + MarkEvery;
                AffinityMark.Show(effects, kind, factor > 1f, bar.transform.position + Vector3.up * 0.3f);
            }
            SoundPlayer.PlayAt(data.Voice, transform.position);
            painStart = Time.time;
            barUntil = Time.time + BarSeconds;
            if (FlinchesWhenHit)
            {
                recoilUntil = Time.time + PainSeconds;
                pushUntil = Time.time + PushSeconds;
                Body.linearVelocity = push * data.Recoil;
                OnInterrupted();
            }
            else if (!ShowsPain) tintUntil = Time.time + 0.12f;
            OnHurt();
            if (health <= 0f) Die();
        }

        void Die()
        {
            deathStart = Time.time;
            SoundPlayer.PlayAt(data.Death, transform.position);
            Body.linearVelocity = Vector2.zero;
            solid.enabled = false;
            alive.Remove(this);
            hero.Growth.Gain(hero.Growth.WorthOf(Mathf.RoundToInt(data.Experience * Power), Level));
            float luck = IsNight ? 1.5f : 1f;
            foreach (var drop in data.Drops)
                if (Random.value < drop.chance * luck) Loot.Drop(drop.item, transform.position, hero, image.sharedMaterial);
        }

        /// <summary>O número fica vermelho quando a criatura está bem acima do herói.</summary>
        void ShowLevel(bool visible)
        {
            var color = Level - hero.Growth.Level >= 3 ? new Color(1f, 0.42f, 0.36f) : Color.white;
            for (int i = 0; i < levelDigits.Length; i++)
            {
                int digit = i == 0 ? Level / 10 : Level % 10;
                levelDigits[i].enabled = visible && (i > 0 || digit > 0);
                if (!levelDigits[i].enabled) continue;
                levelDigits[i].sprite = effects.digits[digit];
                levelDigits[i].color = color;
            }
        }

        void ShowBar()
        {
            bool visible = present && !IsDead && Time.time < barUntil;
            bar.enabled = barFill.enabled = visible;
            ShowLevel(visible);
            if (visible) barFill.transform.localScale = new Vector3(Mathf.Clamp01(health / (data.Health * Power)), 1f, 1f);
        }
    }
}
