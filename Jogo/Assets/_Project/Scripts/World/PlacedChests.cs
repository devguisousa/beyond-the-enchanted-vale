using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Os baús que o Thorne faz: o herói põe onde houver espaço, em casa ou no terreno, e recolhe quando estão vazios.</summary>
    public sealed class PlacedChests : MonoBehaviour
    {
        const float Ahead = 1.05f, LargestSpot = 3f;
        static readonly Vector2 Size = new(0.95f, 0.5f);

        [SerializeField] ItemData item;
        [SerializeField] PlacedChest template;
        [SerializeField] PlayerController player;
        [Tooltip("Onde pode: a sala de casa e o terreno.")]
        [SerializeField] Rect[] zones;

        readonly List<PlacedChest> chests = new();
        public IReadOnlyList<PlacedChest> All => chests;
        public bool IsHolding => player.Inventory.Selected.Item == item && !player.Inventory.Selected.IsEmpty;

        void Update()
        {
            if (IsHolding && player.CanAct && KeyMap.Pressed(Command.Eat)) Place();
        }

        public bool Place()
        {
            Vector2 look = player.LookDirection.normalized, spot = (Vector2)player.transform.position + look * Ahead;
            spot = new Vector2(Mathf.Round(spot.x * 32f), Mathf.Round(spot.y * 32f)) / 32f;
            if (!zones.Any(z => z.Contains(spot)))
            {
                player.Inventory.Warn("Aqui não. Só em casa ou no terreno.");
                return false;
            }
            if (!IsClear(spot))
            {
                player.Inventory.Warn("Não cabe aqui.");
                return false;
            }
            player.Inventory.Items.RemoveAt(player.Inventory.SelectedIndex);
            Put(spot);
            SoundPlayer.Play(Sfx.HeavyStep);
            return true;
        }

        /// <summary>Nem em cima de coisa sólida nem tapando porta, cama ou canteiro. Áreas grandes, como as da música, não contam.</summary>
        bool IsClear(Vector2 spot) => Physics2D.OverlapBoxAll(spot + Vector2.up * Size.y / 2f, Size, 0f)
            .All(c => c.transform.IsChildOf(player.transform) || c.isTrigger && c.bounds.size.x > LargestSpot);

        PlacedChest Put(Vector2 spot)
        {
            var chest = Instantiate(template, spot, Quaternion.identity, transform);
            chest.name = "Placed Chest";
            chest.gameObject.SetActive(true);
            chest.Owner = this;
            chests.Add(chest);
            return chest;
        }

        /// <summary>Volta para a mochila. Só vazio, e só se couber.</summary>
        public bool PickUp(PlacedChest chest)
        {
            if (!chest.IsEmpty) return false;
            if (player.Inventory.Items.Add(item, 1) > 0)
            {
                player.Inventory.Warn("Mochila cheia.");
                return false;
            }
            chests.Remove(chest);
            Destroy(chest.gameObject);
            return true;
        }

        public void Load(IEnumerable<(Vector2 place, ItemStack[] items)> saved)
        {
            foreach (var chest in chests) Destroy(chest.gameObject);
            chests.Clear();
            foreach (var (place, items) in saved) Put(place).Items.Load(items);
        }
    }
}
