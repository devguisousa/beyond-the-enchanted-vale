using System;
using System.Collections.Generic;
using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Forge
{
    [Serializable]
    public struct Ingredient
    {
        public ItemData item;
        [Min(1)] public int count;
    }

    /// <summary>O que um trabalho da ferraria gasta.</summary>
    [Serializable]
    public struct ForgeCost
    {
        public Ingredient[] ingredients;
        [Min(0)] public int coins;
    }

    [Serializable]
    public struct ForgeRecipe
    {
        public ItemData result;
        public ForgeCost cost;
    }

    /// <summary>Tudo o que a ferraria faz e quanto custa.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Forge")]
    public sealed class ForgeData : ScriptableObject
    {
        [SerializeField] Sprite keeper;
        [SerializeField] ForgeRecipe[] smelting;
        [SerializeField] ForgeRecipe[] crafting;
        [Tooltip("Custo de cada nível de qualidade, do primeiro ao último.")]
        [SerializeField] ForgeCost[] upgrades;
        [Tooltip("Conserto de uma peça toda gasta. Pela metade, custa metade das moedas.")]
        [SerializeField] int repairCoins = 24;
        [Tooltip("Metal pedido quando a peça passou da metade.")]
        [SerializeField] ItemData repairMetal;

        public Sprite Keeper => keeper;
        public IReadOnlyList<ForgeRecipe> Smelting => smelting;
        public IReadOnlyList<ForgeRecipe> Crafting => crafting;
        public IReadOnlyList<ForgeCost> Upgrades => upgrades;
        public int RepairCoins => repairCoins;
        public ItemData RepairMetal => repairMetal;
    }
}
