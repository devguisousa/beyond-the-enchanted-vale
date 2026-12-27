using System;
using System.Linq;
using EnchantedVale.Items;
using EnchantedVale.Player;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.Shop
{
    /// <summary>Janela da banca: comprar à esquerda, vender à direita. Um clique troca uma unidade; com Shift, cinco.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class ShopWindow : MonoBehaviour
    {
        const int Bulk = 5;

        VisualElement root, buyList, sellList;
        Label title, coins, message;
        ShopData shop;
        PlayerController player;
        int openedFrame;

        public bool IsOpen => shop != null;

        void Start()
        {
            root = GetComponent<UIDocument>().rootVisualElement.Q("shop");
            title = root.Q<Label>("shop-title");
            coins = root.Q<Label>("shop-coins");
            message = root.Q<Label>("shop-message");
            buyList = root.Q("shop-buy");
            sellList = root.Q("shop-sell");
            root.Q<Button>("shop-close").clicked += Close;
            root.style.display = DisplayStyle.None;
        }

        public void Open(ShopData data, PlayerController customer)
        {
            shop = data;
            player = customer;
            player.Lock();
            openedFrame = Time.frameCount;
            title.text = data.DisplayName;
            message.text = "Clique para trocar uma unidade. Com Shift, cinco.";
            root.style.display = DisplayStyle.Flex;
            Refresh();
            buyList.Q<Button>()?.Focus();
        }

        void Update()
        {
            if (!IsOpen || Time.frameCount == openedFrame || Keyboard.current == null) return;
            if (Keyboard.current.escapeKey.wasPressedThisFrame || Keyboard.current.tabKey.wasPressedThisFrame) Close();
        }

        void Close()
        {
            shop = null;
            root.style.display = DisplayStyle.None;
            player.Unlock();
        }

        static int Amount => Keyboard.current != null && Keyboard.current.shiftKey.isPressed ? Bulk : 1;

        void Buy(ShopOffer offer)
        {
            int count = Amount;
            message.text = Trade.Buy(player.Inventory.Items, player.Inventory.Wallet, offer, count) switch
            {
                TradeResult.Done => count == 1 ? $"Levou {offer.item.DisplayName.ToLower()}." : $"Levou {count} de {offer.item.DisplayName.ToLower()}.",
                TradeResult.NoCoins => "Faltam moedas.",
                _ => "Não cabe mais nada na mochila."
            };
            Refresh("buy-" + offer.item.Id);
        }

        void Sell(ItemData item)
        {
            int sold = Trade.Sell(player.Inventory.Items, player.Inventory.Wallet, item, Amount);
            message.text = sold == 0 ? "Acabou." : $"Vendeu {sold} por {sold * item.SellPrice}.";
            Refresh("sell-" + item.Id);
        }

        void Refresh(string keepFocus = null)
        {
            var bag = player.Inventory.Items;
            coins.text = player.Inventory.Wallet.Coins.ToString();
            buyList.Clear();
            foreach (var offer in shop.Offers)
                buyList.Add(Row("buy-" + offer.item.Id, offer.item, offer.price, bag.CountOf(offer.item), player.Inventory.Wallet.Coins >= offer.price, () => Buy(offer)));

            sellList.Clear();
            var forSale = Enumerable.Range(0, bag.Capacity).Select(i => bag[i]).Where(s => !s.IsEmpty && s.Item.SellPrice > 0).Select(s => s.Item).Distinct().ToArray();
            foreach (var item in forSale) sellList.Add(Row("sell-" + item.Id, item, item.SellPrice, bag.CountOf(item), true, () => Sell(item)));
            if (forSale.Length == 0)
            {
                var empty = new Label("Nada da horta por enquanto.");
                empty.AddToClassList("shop-empty");
                sellList.Add(empty);
            }
            if (keepFocus != null) (root.Q<Button>(keepFocus) ?? root.Q<Button>("shop-close")).Focus();
        }

        static Button Row(string name, ItemData item, int price, int owned, bool affordable, Action onClick)
        {
            var row = new Button(onClick) { name = name };
            row.AddToClassList("shop-row");
            row.EnableInClassList("too-expensive", !affordable);
            var icon = new VisualElement { pickingMode = PickingMode.Ignore };
            icon.AddToClassList("shop-icon");
            icon.style.backgroundImage = new StyleBackground(item.Icon);
            row.Add(icon);
            row.Add(Text(item.DisplayName, "shop-name"));
            row.Add(Text(owned > 0 ? "x" + owned : string.Empty, "shop-owned"));
            row.Add(Text(price.ToString(), "shop-price"));
            return row;
        }

        static Label Text(string content, string style)
        {
            var label = new Label(content) { pickingMode = PickingMode.Ignore };
            label.AddToClassList(style);
            return label;
        }
    }
}
