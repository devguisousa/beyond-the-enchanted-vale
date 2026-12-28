using System;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Números de uma criatura. O estado de cada uma fica em Enemy, nunca aqui.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Enemy")]
    public sealed class EnemyData : ScriptableObject
    {
        [Serializable] public struct Drop { public ItemData item; [Range(0f, 1f)] public float chance; }

        [Serializable] public struct Affinity { public DamageKind kind; [Tooltip("Acima de 1, fraqueza; abaixo, resistência.")] public float factor; }

        public const float NightPower = 1.35f, PowerPerLevel = 0.12f;

        [SerializeField] string displayName;
        [Tooltip("Nível em que valem a vida, o dano e a experiência abaixo.")]
        [SerializeField, Min(1)] int level = 1;
        [SerializeField, Min(0)] int experience = 10;
        [SerializeField] float health = 30f;
        [SerializeField] float damage = 10f;
        [Tooltip("Golpe forte: o bloqueio no momento certo desequilibra por mais tempo.")]
        [SerializeField] bool heavy;
        [SerializeField] float speed = 2f;
        [Tooltip("De quão longe percebe o herói.")]
        [SerializeField] float sight = 4f;
        [Tooltip("Até onde persegue, a partir do próprio canto.")]
        [SerializeField] float territory = 7f;
        [SerializeField] float radius = 0.35f;
        [Tooltip("Recuo ao apanhar: menor para as criaturas pesadas.")]
        [SerializeField] float recoil = 5f;
        [Tooltip("Presença: de vez em quando, sem lutar. Aviso: antes do golpe. Voz: ao apanhar.")]
        [SerializeField] Sfx murmur, warn, attack, voice, death;
        [Tooltip("Passo que se ouve de longe. None: anda em silêncio.")]
        [SerializeField] Sfx step;
        [SerializeField] Affinity[] affinities;
        [SerializeField] Drop[] drops;

        public string DisplayName => displayName;
        public int Level => level;
        public int Experience => experience;
        public float Health => health;
        public float Damage => damage;
        public bool Heavy => heavy;
        public float Speed => speed;
        public float Sight => sight;
        public float Territory => territory;
        public float Radius => radius;
        public float Recoil => recoil;
        public Sfx Murmur => murmur;
        public Sfx Warn => warn;
        public Sfx Step => step;
        public Sfx Voice => voice;
        public Sfx Attack => attack;
        public Sfx Death => death;
        public Drop[] Drops => drops;

        /// <summary>Quanto do dano passa. Sem nada marcado, passa inteiro.</summary>
        public float FactorFor(DamageKind kind)
        {
            foreach (var a in affinities ?? Array.Empty<Affinity>()) if (a.kind == kind) return a.factor;
            return 1f;
        }
    }
}
