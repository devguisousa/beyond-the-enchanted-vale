using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.Shop
{
    /// <summary>O baú aberto ao lado da mochila. Um clique passa a pilha para o outro lado; o botão direito passa um só.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class StorageWindow : MonoBehaviour
    {
        VisualElement root;
        Label message;
        SlotView[] chestSlots, bagSlots;
        Inventory chest;
        PlayerController player;
        int openedFrame;
        Button pick;
        System.Func<bool> takeAway;

        const string Help = "Clique para passar tudo. Botão direito passa um.";

        public bool IsOpen => chest != null;

        void Start()
        {
            root = GetComponent<UIDocument>().rootVisualElement.Q("storage");
            message = root.Q<Label>("storage-message");
            root.Q<Button>("storage-close").clicked += Close;
            (pick = root.Q<Button>("storage-pick")).clicked += () =>
            {
                if (takeAway()) Close();
            };
            chestSlots = Fill("storage-chest", World.HomeChest.Capacity, i => (chest, player.Inventory.Items));
            bagSlots = Fill("storage-bag", PlayerInventory.Capacity, i => (player.Inventory.Items, chest));
            root.style.display = DisplayStyle.None;
        }

        SlotView[] Fill(string grid, int count, System.Func<int, (Inventory from, Inventory to)> sides)
        {
            var slots = new SlotView[count];
            for (int i = 0; i < count; i++)
            {
                int index = i;
                root.Q(grid).Add(slots[i] = new SlotView(null) { name = $"{grid}-{i}" });
                slots[i].RegisterCallback<PointerDownEvent>(e =>
                {
                    var (from, to) = sides(index);
                    Pass(from, to, index, e.button == 1 ? 1 : int.MaxValue);
                });
                slots[i].RegisterCallback<PointerEnterEvent>(_ =>
                {
                    var stack = sides(index).from[index];
                    message.text = stack.IsEmpty ? Help : stack.Name;
                });
            }
            return slots;
        }

        /// <param name="pickUp">Para baús que se recolhem: tira do lugar e devolve à mochila. Falso se não coube.</param>
        public void Open(Inventory items, PlayerController hero, System.Func<bool> pickUp = null)
        {
            takeAway = pickUp;
            chest = items;
            player = hero;
            player.Lock();
            openedFrame = Time.frameCount;
            message.text = Help;
            root.style.display = DisplayStyle.Flex;
            Refresh();
        }

        void Pass(Inventory from, Inventory to, int index, int count)
        {
            if (from[index].IsEmpty) return;
            int moved = from.Give(index, to, count);
            if (moved > 0) SoundPlayer.Play(Sfx.Bag);
            else message.text = to == chest ? "O baú está cheio." : "Mochila cheia.";
            Refresh();
        }

        void Update()
        {
            if (!IsOpen || Time.frameCount == openedFrame || Keyboard.current == null) return;
            if (Keyboard.current.escapeKey.wasPressedThisFrame || KeyMap.Pressed(Command.Bag)) Close();
        }

        void Close()
        {
            chest = null;
            root.style.display = DisplayStyle.None;
            SoundPlayer.Play(Sfx.Bag);
            player.Unlock();
        }

        void Refresh()
        {
            for (int i = 0; i < chestSlots.Length; i++) chestSlots[i].Show(chest[i], false);
            for (int i = 0; i < bagSlots.Length; i++) bagSlots[i].Show(player.Inventory.Items[i], i == player.Inventory.SelectedIndex);
            pick.style.display = takeAway == null ? DisplayStyle.None : DisplayStyle.Flex;
            pick.SetEnabled(System.Array.TrueForAll(chestSlots, s => s.IsEmpty));
        }
    }
}
