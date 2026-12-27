using System;
using System.Collections.Generic;
using EnchantedVale.Items;
using UnityEngine;

namespace EnchantedVale.Shop
{
    [Serializable]
    public struct ShopOffer
    {
        public ItemData item;
        [Min(1)] public int price;
    }

    /// <summary>O que uma banca vende. Ela compra qualquer item que tenha preço de venda.</summary>
    [CreateAssetMenu(menuName = "Enchanted Vale/Shop")]
    public sealed class ShopData : ScriptableObject
    {
        [SerializeField] string displayName;
        [SerializeField] Sprite keeper;
        [SerializeField] ShopOffer[] offers;

        public string DisplayName => displayName;
        public Sprite Keeper => keeper;
        public IReadOnlyList<ShopOffer> Offers => offers;
    }
}
