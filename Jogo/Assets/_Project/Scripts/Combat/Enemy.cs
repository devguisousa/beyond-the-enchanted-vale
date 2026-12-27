using System.Collections.Generic;
using EnchantedVale.Player;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    public enum Presence { Always, Day, Night }

    /// <summary>
    /// O que toda criatura tem: vida, dano, recuo, tontura, morte, itens e retorno no dia seguinte.
    /// O jeito de cada uma fica nas classes que herdam daqui.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(SpriteRenderer))]
    public abstract class Enemy : MonoBehaviour
    {
        const float DeathFps = 9f, BarSeconds = 3f, WakeUpDistance = 16f;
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

        protected Rigidbody2D Body { get; private set; }
        protected HeroCombat Target { get; private set; }
        protected Vector2 Home { get; private set; }
        SpriteRenderer image;
        Collider2D solid;
        float health, stunnedUntil, recoilUntil, tintUntil, barUntil, deathStart = -1f;
        bool present;

        public float Radius => data.Radius;
        public float Health => health;
        public bool IsDead => deathStart >= 0f;
        /// <summary>Se um golpe a alcança agora.</summary>
        public virtual bool CanBeHit => present && !IsDead;
        public bool IsStunned => Time.time < stunnedUntil;
        protected bool IsNight => time.Clock.Hour is >= 20f or < 6f;
        float Power => IsNight ? EnemyData.NightPower : 1f;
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
            stunnedUntil = barUntil = 0f;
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

        void Update()
        {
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
            if (Time.time < recoilUntil) return;
            if (IsStunned)
            {
                Body.linearVelocity = Vector2.zero;
                Show(HurtFrame);
                return;
            }
            Think();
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
            recoilUntil = Time.time + 0.06f;
        }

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

        public void TakeHit(float damage, Vector2 push)
        {
            if (!CanBeHit) return;
            health -= damage;
            tintUntil = Time.time + 0.12f;
            barUntil = Time.time + BarSeconds;
            if (FlinchesWhenHit)
            {
                recoilUntil = Time.time + 0.14f;
                Body.linearVelocity = push * data.Recoil;
                Show(HurtFrame);
                OnInterrupted();
            }
            OnHurt();
            if (health <= 0f) Die();
        }

        void Die()
        {
            deathStart = Time.time;
            Body.linearVelocity = Vector2.zero;
            solid.enabled = false;
            alive.Remove(this);
            float luck = IsNight ? 1.5f : 1f;
            foreach (var drop in data.Drops)
                if (Random.value < drop.chance * luck) Loot.Drop(drop.item, transform.position, hero, image.sharedMaterial);
        }

        void ShowBar()
        {
            bool visible = present && !IsDead && Time.time < barUntil;
            bar.enabled = barFill.enabled = visible;
            if (visible) barFill.transform.localScale = new Vector3(Mathf.Clamp01(health / (data.Health * Power)), 1f, 1f);
        }
    }
}
