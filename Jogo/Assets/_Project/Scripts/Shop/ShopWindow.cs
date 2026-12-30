using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.Shop
{
    /// <summary>
    /// Janela da banca. À esquerda, os produtos; à direita, o cartão do escolhido, com a
    /// quantidade; embaixo, a cesta. Só fecha negócio quando o jogador confirma.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class ShopWindow : MonoBehaviour
    {
        const string Welcome = "O que vai ser hoje?";

        /// <summary>Quanto o preço de um item mudou hoje, em porcentagem, e como a banca recebe o freguês. Vazios: tudo como sempre.</summary>
        public static Func<ItemData, int> Rate { get; set; }
        public static Func<ShopData, string> Greeting { get; set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => (Rate, Greeting) = (null, null);

        // medidas da banca desenhada em janela_loja.png
        const int PerShelf = 4, MaxOffers = 8;
        const float OfferWidth = 74f, ShelfHeight = 82f;

        VisualElement root, shelf, basketRow, addCoin;
        Label title, message, amount, total, addText, addPrice;
        Button buyTab, sellTab, minus, plus, max, add, checkout;
        ItemCard card;
        Pager pager;
        ShopData shop;
        PlayerController player;
        readonly Basket buying = new(), selling = new();
        ItemData chosen;
        bool isSelling;
        int count = 1, openedFrame;

        public bool IsOpen => shop != null;
        Basket Current => isSelling ? selling : buying;
        Inventory Bag => player.Inventory.Items;
        Wallet Wallet => player.Inventory.Wallet;

        void Start()
        {
            root = GetComponent<UIDocument>().rootVisualElement.Q("shop");
            title = root.Q<Label>("shop-title");
            message = root.Q<Label>("shop-message");
            total = root.Q<Label>("shop-total");
            shelf = root.Q("shop-shelf");
            basketRow = root.Q("shop-basket");
            (buyTab = root.Q<Button>("tab-buy")).clicked += () => ShowTab(false);
            (sellTab = root.Q<Button>("tab-sell")).clicked += () => ShowTab(true);
            (checkout = root.Q<Button>("shop-checkout")).clicked += CloseDeal;
            root.Q<Button>("shop-close").clicked += Close;

            card = new ItemCard { name = "shop-card" };
            root.Q("shop-side").Add(card);
            var quantity = new VisualElement { name = "shop-quantity" };
            quantity.Add(minus = SmallButton("qty-minus", "-", () => SetCount(count - 1)));
            quantity.Add(amount = new Label { name = "qty" });
            quantity.Add(plus = SmallButton("qty-plus", "+", () => SetCount(count + 1)));
            quantity.Add(max = SmallButton("qty-max", "Máx", () => SetCount(Available())));
            card.Footer.Add(quantity);
            card.Footer.Add(add = SmallButton("shop-add", string.Empty, PutInBasket));
            add.Add(addText = Text(string.Empty, "add-text"));
            add.Add(addCoin = Coin());
            add.Add(addPrice = Text(string.Empty, "number"));
            root.Add(pager = new Pager("shop-pager", page => Choose(Products().ElementAt(page * MaxOffers).item)));
            root.style.display = DisplayStyle.None;
        }

        public void Open(ShopData data, PlayerController customer)
        {
            shop = data;
            player = customer;
            player.Lock();
            openedFrame = Time.frameCount;
            buying.Clear();
            selling.Clear();
            title.text = data.DisplayName;
            root.Q("shop-keeper").style.backgroundImage = new StyleBackground(data.Keeper);
            root.style.display = DisplayStyle.Flex;
            ShowTab(false);
            message.text = Greeting?.Invoke(shop) ?? Welcome;
        }

        void Update()
        {
            if (!IsOpen || Time.frameCount == openedFrame || Keyboard.current == null) return;
            if (Keyboard.current.escapeKey.wasPressedThisFrame || KeyMap.Pressed(Command.Bag)) Close();
        }

        void Close()
        {
            shop = null;
            root.style.display = DisplayStyle.None;
            player.Unlock();
        }

        void ShowTab(bool sell)
        {
            isSelling = sell;
            chosen = null;
            message.text = sell ? "Mostra aí o que você trouxe." : Welcome;
            Choose(Products().Select(p => p.item).FirstOrDefault());
        }

        IEnumerable<(ItemData item, int price)> Products()
        {
            if (!isSelling) return shop.Offers.Select(o => (o.item, PriceNow(o.item, o.price)));
            return Enumerable.Range(0, Bag.Capacity).Select(i => Bag[i]).Where(s => !s.IsEmpty && s.Item.SellPrice > 0).Select(s => (s.Item, PriceNow(s.Item, s.Item.SellPrice))).Distinct();
        }

        /// <summary>O preço de hoje: o de sempre, mais o que os acontecimentos do vilarejo mudaram. Nunca chega a zero.</summary>
        static int PriceNow(ItemData item, int price) => Rate == null ? price : Mathf.Max(1, Mathf.RoundToInt(price * (100 + Rate(item)) / 100f));

        int PriceOf(ItemData item) => Products().First(p => p.item == item).price;

        /// <summary>Quantos ainda dá para pôr na cesta.</summary>
        int Available()
        {
            if (chosen == null) return 0;
            if (isSelling) return Bag.CountOf(chosen) - selling.CountOf(chosen);
            return Mathf.Min(99, (Wallet.Coins - buying.Total) / PriceOf(chosen));
        }

        void Choose(ItemData item)
        {
            chosen = item;
            count = 1;
            Refresh();
            root.Q<Button>(item == null ? "shop-close" : "offer-" + item.Id)?.Focus();
        }

        void SetCount(int value)
        {
            count = Mathf.Clamp(value, 1, Mathf.Max(1, Available()));
            RefreshCard();
        }

        void PutInBasket()
        {
            if (Available() < count) return;
            Current.Add(chosen, PriceOf(chosen), count);
            message.text = isSelling ? "Hum, bonito isso aqui." : "Separei pra você.";
            count = 1;
            Refresh();
        }

        void CloseDeal()
        {
            var result = isSelling ? Trade.Sell(Bag, Wallet, selling) : Trade.Buy(Bag, Wallet, buying);
            if (result == TradeResult.Done) SoundPlayer.Play(Sfx.Coins);
            message.text = result switch
            {
                TradeResult.Done => isSelling ? "Fechado! Tá aqui o dinheiro." : "Obrigada! Volta sempre, tá?",
                TradeResult.NoCoins => "Ih, faltou moeda.",
                TradeResult.NoRoom => "Não vai caber tudo na sua mochila.",
                _ => "A cesta tá vazia."
            };
            if (isSelling && chosen != null && Bag.CountOf(chosen) == 0) chosen = Products().Select(p => p.item).FirstOrDefault();
            count = 1;
            Refresh();
        }

        void Refresh()
        {
            buyTab.EnableInClassList("active", !isSelling);
            sellTab.EnableInClassList("active", isSelling);

            shelf.Clear();
            var products = Products().ToArray();
            int page = Mathf.Max(0, Array.FindIndex(products, p => p.item == chosen)) / MaxOffers;
            pager.Show(page, (products.Length + MaxOffers - 1) / MaxOffers);
            for (int i = 0; i < MaxOffers && page * MaxOffers + i < products.Length; i++)
            {
                var (item, price) = products[page * MaxOffers + i];
                var offer = Offer(item, price);
                offer.style.left = i % PerShelf * OfferWidth;
                offer.style.top = i / PerShelf * ShelfHeight;
                shelf.Add(offer);
            }
            if (products.Length == 0) shelf.Add(Text("Nada pra vender por enquanto.", "shop-empty"));

            basketRow.Clear();
            foreach (var line in Current.Lines) basketRow.Add(InBasket(line));
            if (Current.IsEmpty) basketRow.Add(Text("A cesta está vazia.", "shop-empty"));
            total.text = Current.Total.ToString();
            checkout.text = isSelling ? "Vender" : "Comprar";
            checkout.SetEnabled(!Current.IsEmpty);
            RefreshCard();
        }

        void RefreshCard()
        {
            int available = Available();
            string extra = chosen == null ? string.Empty : isSelling ? $"Você tem {Bag.CountOf(chosen)}." : Bag.CountOf(chosen) > 0 ? $"Você já tem {Bag.CountOf(chosen)}." : string.Empty;
            card.Show(chosen, extra);
            card.Footer.style.display = chosen == null ? DisplayStyle.None : DisplayStyle.Flex;
            if (chosen == null) return;
            amount.text = count.ToString();
            minus.SetEnabled(count > 1);
            plus.SetEnabled(count < available);
            max.SetEnabled(count < available);
            add.SetEnabled(available >= count);
            bool enough = available >= count;
            addText.text = enough ? "Pôr na cesta" : isSelling ? "Já está na cesta" : "Faltam moedas";
            addPrice.text = (count * PriceOf(chosen)).ToString();
            addCoin.style.display = addPrice.style.display = enough ? DisplayStyle.Flex : DisplayStyle.None;
        }

        Button Offer(ItemData item, int price)
        {
            var offer = new Button(() => Choose(item)) { name = "offer-" + item.Id };
            offer.AddToClassList("offer");
            offer.EnableInClassList("chosen", item == chosen);
            var icon = new VisualElement { pickingMode = PickingMode.Ignore };
            icon.AddToClassList("offer-icon");
            icon.style.backgroundImage = new StyleBackground(item.Icon);
            offer.Add(icon);
            var basket = new VisualElement { pickingMode = PickingMode.Ignore };
            basket.AddToClassList("offer-basket");
            offer.Add(basket);
            var tag = new VisualElement { pickingMode = PickingMode.Ignore };
            tag.AddToClassList("offer-tag");
            tag.Add(Coin());
            tag.Add(Text(price.ToString(), "offer-price"));
            offer.Add(tag);
            return offer;
        }

        Button InBasket(BasketLine line)
        {
            var chip = new Button(() =>
            {
                Current.Remove(line.Item);
                message.text = "Tirei da cesta.";
                Refresh();
            }) { name = "basket-" + line.Item.Id, tooltip = "Tirar da cesta" };
            chip.AddToClassList("slot");
            var icon = new VisualElement { pickingMode = PickingMode.Ignore };
            icon.AddToClassList("slot-icon");
            icon.style.backgroundImage = new StyleBackground(line.Item.Icon);
            chip.Add(icon);
            chip.Add(Text(line.Count.ToString(), "slot-count"));
            return chip;
        }

        static Button SmallButton(string name, string text, Action onClick)
        {
            var button = new Button(onClick) { name = name, text = text };
            button.AddToClassList("wood-button");
            return button;
        }

        static VisualElement Coin()
        {
            var coin = new VisualElement { pickingMode = PickingMode.Ignore };
            coin.AddToClassList("coin");
            return coin;
        }

        static Label Text(string content, string style)
        {
            var label = new Label(content) { pickingMode = PickingMode.Ignore };
            label.AddToClassList(style);
            return label;
        }
    }
}
