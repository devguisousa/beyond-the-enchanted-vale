using UnityEngine;

namespace EnchantedVale.Items
{
    public enum ItemKind { Material, Seed, WateringCan, Weapon, Shield, Staff }

    /// <summary>Descrição de um item. O id é estável: é ele que vai para o salvamento.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Item")]
    public sealed class ItemData : ScriptableObject
    {
        [SerializeField] string id;
        [SerializeField] string displayName;
        [SerializeField, TextArea] string description;
        [SerializeField] Sprite icon;
        [SerializeField] ItemKind kind;
        [SerializeField, Min(1)] int maxStack = 99;
        [Tooltip("Quanto a banca paga por um. Zero: ela não compra.")]
        [SerializeField, Min(0)] int sellPrice;
        [Tooltip("Vida recuperada ao comer. Zero: não é comida.")]
        [SerializeField, Min(0)] int healing;
        [Tooltip("Coisa da história, que não se acha de novo: não pode ser solta nem jogada fora.")]
        [SerializeField] bool keepsake;
        [Header("Só para armas")]
        [SerializeField] WeaponStyle style;
        [SerializeField] DamageKind element;
        [SerializeField] float damage;
        [Tooltip("Alcance do golpe, em tiles.")]
        [SerializeField] float reach;
        [SerializeField] float energyCost;
        [SerializeField] float swingSeconds = 0.36f;
        [Tooltip("Quantos golpes ou bloqueios aguenta. Zero: não gasta.")]
        [SerializeField, Min(0)] int endurance;
        [Tooltip("O degrau na hierarquia: 1 é o que se tem no começo. Mais alto, mais dano ou mais defesa.")]
        [SerializeField, Min(0)] int tier;

        public string Id => id;
        public string DisplayName => displayName;
        public string Description => description;
        public Sprite Icon => icon;
        public ItemKind Kind => kind;
        public int MaxStack => maxStack;
        public int SellPrice => sellPrice;
        public int Healing => healing;
        public bool IsKeepsake => keepsake;
        public WeaponStyle Style => style;
        public DamageKind Element => element;
        public float Damage => damage;
        public float Reach => reach;
        public float EnergyCost => energyCost;
        public float SwingSeconds => swingSeconds;
        public int Endurance => endurance;
        public int Tier => tier;
        /// <summary>Arma física ou escudo: o que o Garrick sabe fazer e melhorar.</summary>
        public bool IsForged => kind is ItemKind.Weapon or ItemKind.Shield;
    }
}
