using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Farming;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>Junta o estado de todos os sistemas para salvar, e devolve a cada um ao carregar.</summary>
    [DefaultExecutionOrder(-40)]
    public sealed class SaveManager : MonoBehaviour
    {
        [SerializeField] GameCatalog catalog;
        [SerializeField] PlayerController player;
        [SerializeField] GameTime time;
        [SerializeField] Garden garden;

        readonly List<string> owed = new();

        void Start()
        {
            player.HeroName = GameSession.HeroName;
            player.SetAppearance(catalog.Appearance(GameSession.AppearanceId));
            if (GameSession.Loaded != null) Apply(GameSession.Loaded);
            player.Inventory.Items.Changed += DeliverOwed;
        }

        void OnDestroy()
        {
            if (player != null) player.Inventory.Items.Changed -= DeliverOwed;
        }

        /// <summary>Entrega, um por um, o que ficou devendo por falta de espaço.</summary>
        void DeliverOwed()
        {
            if (owed.Count == 0) return;
            var item = catalog.Item(owed[0]);
            if (item != null && !player.Inventory.Items.CanAdd(item, 1)) return;
            owed.RemoveAt(0);
            if (item == null) return;
            player.Inventory.Items.Add(item, 1); // avisa a mudança, que entrega o próximo
            player.Inventory.Announce(item, 1);
        }

        public bool Save() => SaveFile.Write(Capture());

        public SaveData Capture()
        {
            var bag = player.Inventory.Items;
            return new SaveData
            {
                heroName = player.HeroName,
                appearance = player.Appearance.Id,
                elapsedMinutes = time.Clock.ElapsedMinutes,
                day = time.Clock.Day,
                heroPosition = player.transform.position,
                selectedSlot = player.Inventory.SelectedIndex,
                coins = player.Inventory.Wallet.Coins,
                inventory = Enumerable.Range(0, bag.Capacity).Select(i => bag[i].IsEmpty ? default : new SaveData.Slot { item = bag[i].Item.Id, count = bag[i].Count, wear = bag[i].Wear, level = bag[i].Level }).ToArray(),
                garden = garden.Plots.Select(p => new SaveData.Plot { crop = p.State.Crop != null ? p.State.Crop.Id : null, grownDays = p.State.GrownDays, watered = p.State.Watered }).ToArray(),
                level = player.Growth.Level,
                experience = player.Growth.Experience,
                talents = player.Growth.Ranks,
                nodes = ResourceNode.All.Where(n => n.BrokenDay > 0).Select(n => new SaveData.Node { id = n.Id, brokenDay = n.BrokenDay }).ToArray(),
                owed = owed.ToArray(),
                story = player.Story.ToArray(),
                relations = player.Relations.ToArray()
            };
        }

        void Apply(SaveData data)
        {
            time.Clock.ElapsedMinutes = data.elapsedMinutes;
            player.Teleport(data.heroPosition);
            // item que não existe mais no jogo vira espaço vazio, em vez de impedir o carregamento
            player.Inventory.Items.Load(data.inventory.Select(s => new ItemStack(catalog.Item(s.item), s.count, s.wear, s.level)).ToArray());
            player.Inventory.Select(data.selectedSlot);
            player.Inventory.Wallet.Load(data.coins);
            player.Growth.Load(data.level, data.experience, data.talents);
            player.GetComponent<HeroCombat>().Vitals.Restore();
            for (int i = 0; i < garden.Plots.Count && i < data.garden.Length; i++)
                garden.Plots[i].Load(catalog.Crop(data.garden[i].crop), data.garden[i].grownDays, data.garden[i].watered);
            foreach (var node in ResourceNode.All.ToArray()) node.Load(data.nodes.FirstOrDefault(n => n.id == node.Id).brokenDay);
            owed.Clear();
            owed.AddRange(data.owed);
            player.Story.Load(data.story);
            player.Relations.Load(data.relations);
            // jogos salvos antes das relações: quem já conversou vira conhecido
            foreach (var id in data.story.Where(s => s.EndsWith("FirstMeeting"))) player.Relations.Ensure(id, RelationLevel.Acquaintance);
        }
    }
}
