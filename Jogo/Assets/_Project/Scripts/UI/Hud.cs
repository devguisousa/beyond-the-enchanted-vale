using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Relógio, dica de ação, barra rápida e janela do inventário.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class Hud : MonoBehaviour
    {
        [SerializeField] PlayerController player;
        [SerializeField] PlayerInteractor interactor;
        [SerializeField] GameTime time;

        readonly SlotView[] hotbar = new SlotView[PlayerInventory.HotbarSize];
        readonly SlotView[] bag = new SlotView[PlayerInventory.Capacity];
        VisualElement hintRow, window;
        Label clock, hint, itemName, coins;
        PlayerInventory inventory;
        ItemCard card;
        int shownClock = -1;
        string shownHint;
        int picked = -1;

        public bool IsBagOpen { get; private set; }

        void Start()
        {
            inventory = player.Inventory;
            var root = GetComponent<UIDocument>().rootVisualElement;
            clock = root.Q<Label>("clock");
            hint = root.Q<Label>("hint");
            hintRow = root.Q("hint-row");
            window = root.Q("bag");
            itemName = root.Q<Label>("item-name");
            coins = root.Q<Label>("coins");
            window.style.display = DisplayStyle.None;
            hintRow.style.visibility = Visibility.Hidden;

            var bar = root.Q("hotbar");
            for (int i = 0; i < hotbar.Length; i++) bar.Add(hotbar[i] = new SlotView((i + 1).ToString()));
            root.Q("bag-side").Add(card = new ItemCard { name = "bag-card" });
            var grid = root.Q("bag-grid");
            for (int i = 0; i < bag.Length; i++)
            {
                int index = i;
                grid.Add(bag[i] = new SlotView(null));
                bag[i].RegisterCallback<PointerDownEvent>(_ => ClickSlot(index));
                bag[i].RegisterCallback<PointerEnterEvent>(_ => ShowCard(index));
            }

            inventory.Items.Changed += RefreshItems;
            inventory.SelectionChanged += RefreshItems;
            inventory.Wallet.Changed += RefreshCoins;
            RefreshItems();
            RefreshCoins();
        }

        void OnDestroy()
        {
            if (inventory == null) return;
            inventory.Items.Changed -= RefreshItems;
            inventory.SelectionChanged -= RefreshItems;
            inventory.Wallet.Changed -= RefreshCoins;
        }

        void Update()
        {
            ReadInput();

            // o relógio muda de 10 em 10 minutos
            int now = time.Clock.Day * 144 + (int)(time.Clock.Hour * 6f);
            if (now != shownClock)
            {
                shownClock = now;
                int minutes = (int)(time.Clock.Hour * 6f) * 10;
                clock.text = $"Dia {time.Clock.Day}   {minutes / 60:00}:{minutes % 60:00}";
            }
            if (interactor.Hint != shownHint)
            {
                shownHint = interactor.Hint;
                hint.text = shownHint;
                hintRow.style.visibility = shownHint == null ? Visibility.Hidden : Visibility.Visible;
            }
        }

        void RefreshCoins() => coins.text = inventory.Wallet.Coins.ToString();

        void ReadInput()
        {
            var keyboard = Keyboard.current;
            if (keyboard == null) return;
            bool toggle = keyboard.tabKey.wasPressedThisFrame || keyboard.iKey.wasPressedThisFrame;
            if (IsBagOpen)
            {
                if (toggle || keyboard.escapeKey.wasPressedThisFrame) SetBagOpen(false);
                return;
            }
            if (!player.CanAct) return;
            if (toggle)
            {
                SetBagOpen(true);
                return;
            }
            for (int i = 0; i < PlayerInventory.HotbarSize; i++)
                if (keyboard[Key.Digit1 + i].wasPressedThisFrame) inventory.Select(i);
            float wheel = Mouse.current?.scroll.ReadValue().y ?? 0f;
            if (wheel != 0f) inventory.Select(inventory.SelectedIndex - (int)Mathf.Sign(wheel));
        }

        void SetBagOpen(bool open)
        {
            IsBagOpen = open;
            picked = -1;
            window.style.display = open ? DisplayStyle.Flex : DisplayStyle.None;
            if (open) ShowCard(inventory.SelectedIndex);
            if (open) player.Lock();
            else player.Unlock();
            RefreshItems();
        }

        void ShowCard(int index)
        {
            var stack = inventory.Items[index];
            if (stack.IsEmpty) return;
            card.Show(stack.Item, stack.Item.SellPrice > 0 ? $"A Cecília paga {stack.Item.SellPrice} em cada." : string.Empty);
        }

        // primeiro clique pega, segundo solta
        void ClickSlot(int index)
        {
            if (picked < 0) picked = inventory.Items[index].IsEmpty ? -1 : index;
            else
            {
                int from = picked;
                picked = -1;
                inventory.Items.Move(from, index);
            }
            ShowCard(index);
            RefreshItems();
        }

        void RefreshItems()
        {
            for (int i = 0; i < hotbar.Length; i++) hotbar[i].Show(inventory.Items[i], i == inventory.SelectedIndex);
            for (int i = 0; i < bag.Length; i++) bag[i].Show(inventory.Items[i], i == picked);
            var shown = IsBagOpen && picked >= 0 ? inventory.Items[picked] : inventory.Selected;
            itemName.text = shown.IsEmpty ? string.Empty : shown.Item.DisplayName;
        }

        sealed class SlotView : VisualElement
        {
            readonly VisualElement icon = new();
            readonly Label count = new();

            public SlotView(string key)
            {
                AddToClassList("slot");
                icon.AddToClassList("slot-icon");
                count.AddToClassList("slot-count");
                icon.pickingMode = count.pickingMode = PickingMode.Ignore;
                Add(icon);
                Add(count);
                if (key == null) return;
                var label = new Label(key);
                label.AddToClassList("slot-key");
                Add(label);
            }

            public void Show(ItemStack stack, bool selected)
            {
                EnableInClassList("selected", selected);
                icon.style.backgroundImage = stack.IsEmpty ? new StyleBackground(StyleKeyword.None) : new StyleBackground(stack.Item.Icon);
                count.text = stack.IsEmpty || stack.Item.MaxStack == 1 ? string.Empty : stack.Count.ToString();
            }
        }
    }
}
