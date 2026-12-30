using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Farming;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>
    /// Junta o estado de todos os sistemas para salvar, e devolve a cada um ao carregar.
    /// Também salva sozinho ao chegar em outra região e ao amanhecer, sempre fora de perigo.
    /// </summary>
    [DefaultExecutionOrder(-40)]
    public sealed class SaveManager : MonoBehaviour
    {
        [SerializeField] GameCatalog catalog;
        [SerializeField] PlayerController player;
        [SerializeField] GameTime time;
        [SerializeField] Garden garden;
        [SerializeField] MusicDirector places;
        [SerializeField] Hud hud;
        [SerializeField] RegionLoader regions;
        [SerializeField] HomeChest chest;
        [SerializeField] PlacedChests placed;

        const float DangerRange = 10f, ShelterSeconds = 3f, HeadRoom = 0.8f;

        readonly List<string> owed = new();
        string region;
        bool isDue;
        double played;

        /// <summary>Quando esta jornada foi salva pela última vez, ou nulo.</summary>
        public DateTime? LastSaved { get; private set; }

        /// <summary>Em luta, ou com alguém no encalço do herói.</summary>
        public bool IsInDanger => places.IsFightOn || Enemy.Alive.Any(e => e.IsChasing && Vector2.Distance(e.transform.position, player.transform.position) < DangerRange);

        void Start()
        {
            player.HeroName = GameSession.HeroName;
            var appearance = catalog.Dressed(GameSession.AppearanceId, GameSession.Look);
            player.SetAppearance(appearance);
            StartCoroutine(appearance.DressAll());
            if (GameSession.Loaded != null) Apply(GameSession.Loaded);
            player.Inventory.Items.Changed += DeliverOwed;
            time.DayStarted += ExpectSave;
            region = RegionHere();
        }

        void ExpectSave(int day) => isDue = true;

        string RegionHere() => Places.RegionOf(places.PlaceAt(player.transform.position));

        void Update()
        {
            played += Time.deltaTime;
            var here = RegionHere();
            if (here != null && here != region)
            {
                region = here;
                isDue = true;
            }
            if (isDue && player.CanAct && !IsInDanger) SaveAlone();
        }

        void SaveAlone()
        {
            isDue = false;
            if (!GameSession.IsSaved) return;
            // se falhar, tenta de novo na próxima região: avisar no meio da andança só atrapalharia
            if (Write(auto: true)) hud.ShowSaved();
        }

        void OnDestroy()
        {
            if (player != null && player.Appearance != null) player.Appearance.Discard();
            if (player != null) player.Inventory.Items.Changed -= DeliverOwed;
            time.DayStarted -= ExpectSave;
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

        /// <summary>Dá um item na história. O que não couber fica devendo e chega quando houver espaço.</summary>
        public void Deliver(string id, int count)
        {
            var item = catalog.Item(id) ?? throw new ArgumentException("Cenas.txt: não existe o item " + id);
            int left = player.Inventory.Items.Add(item, count);
            if (count > left) player.Inventory.Announce(item, count - left);
            for (int i = 0; i < left; i++) owed.Add(id);
            SoundPlayer.Play(Sfx.Pick);
        }

        public int CountOf(string id) => player.Inventory.Items.CountOf(catalog.Item(id) ?? throw new ArgumentException("Cenas.txt: não existe o item " + id));

        /// <summary>Tira um item da mochila, ou o que houver dele.</summary>
        public void TakeAway(string id, int count)
        {
            var item = catalog.Item(id) ?? throw new ArgumentException("Cenas.txt: não existe o item " + id);
            count = Math.Min(count, player.Inventory.Items.CountOf(item));
            if (count > 0) player.Inventory.Items.Remove(item, count);
        }

        /// <summary>Salva no espaço desta jornada.</summary>
        public bool Save()
        {
            isDue = false;
            return Write(auto: false);
        }

        /// <summary>Salva em outro espaço, e a jornada continua nele.</summary>
        public bool SaveIn(int space)
        {
            if (!GameSession.IsSaved) return false;
            int before = GameSession.Space;
            GameSession.Space = space;
            if (Save()) return true;
            GameSession.Space = before;
            return false;
        }

        bool Write(bool auto)
        {
            if (!GameSession.IsSaved) return false;
            var data = Capture();
            if (!SaveFile.Write(data, GameSession.Space, auto, SavePicture.Take(player.transform.position + Vector3.up * HeadRoom))) return false;
            LastSaved = DateTime.Now;
            return true;
        }

        static SaveData.Slot Pack(ItemStack s) => s.IsEmpty ? default : new SaveData.Slot { item = s.Item.Id, count = s.Count, wear = s.Wear, level = s.Level };
        static SaveData.Slot[] Pack(Inventory items) => Enumerable.Range(0, items.Capacity).Select(i => Pack(items[i])).ToArray();
        ItemStack Unpack(SaveData.Slot s) => new(catalog.Item(s.item), s.count, s.wear, s.level);

        public SaveData Capture()
        {
            var bag = player.Inventory.Items;
            var combat = player.GetComponent<HeroCombat>();
            return new SaveData
            {
                journey = GameSession.Journey,
                isStory = GameSession.IsStory,
                playedSeconds = played,
                place = places.PlaceAt(player.transform.position),
                health = combat.Vitals.Health,
                energy = combat.Vitals.Energy,
                special = combat.Special.Value,
                heroName = player.HeroName,
                appearance = player.Appearance.Id,
                look = GameSession.Look,
                elapsedMinutes = time.Clock.ElapsedMinutes,
                day = time.Clock.Day,
                heroPosition = player.transform.position,
                selectedSlot = player.Inventory.SelectedIndex,
                coins = player.Inventory.Wallet.Coins,
                inventory = Pack(bag),
                chest = Pack(chest.Items),
                boxes = placed.All.Select(b => new SaveData.Box { place = b.transform.position, slots = Pack(b.Items) }).ToArray(),
                left = Loot.Left.Select(l => new SaveData.Left { slot = Pack(l.Stack), place = l.Place }).ToArray(),
                garden = garden.Plots.Select(p => new SaveData.Plot { crop = p.State.Crop != null ? p.State.Crop.Id : null, grownDays = p.State.GrownDays, watered = p.State.Watered }).ToArray(),
                level = player.Growth.Level,
                experience = player.Growth.Experience,
                talents = player.Growth.Ranks,
                nodes = Comeback.Gone.Select(n => new SaveData.Node { id = n.Key, minutes = n.Value }).ToArray(),
                owed = owed.ToArray(),
                story = player.Story.ToArray(),
                relations = player.Relations.ToArray(),
                mind = player.Mind.ToRecord()
            };
        }

        void Apply(SaveData data)
        {
            time.Clock.ElapsedMinutes = data.elapsedMinutes;
            player.Teleport(data.heroPosition);
            regions.Restore();
            // item que não existe mais no jogo vira espaço vazio, em vez de impedir o carregamento
            player.Inventory.Items.Load(data.inventory.Select(Unpack).ToArray());
            chest.Items.Load(data.chest.Select(Unpack).ToArray());
            placed.Load(data.boxes.Select(b => (b.place, b.slots.Select(Unpack).ToArray())));
            foreach (var lost in data.left)
                if (Unpack(lost.slot) is { IsEmpty: false } stack) Loot.Leave(stack, lost.place, player);
            player.Inventory.Select(data.selectedSlot);
            player.Inventory.Wallet.Load(data.coins);
            player.Growth.Load(data.level, data.experience, data.talents);
            var combat = player.GetComponent<HeroCombat>();
            if (data.health > 0f) combat.Vitals.Load(data.health, data.energy);
            else combat.Vitals.Restore();
            combat.Special.Add(data.special);
            combat.Shelter(ShelterSeconds); // quem salvou em uma gruta tem tempo de olhar em volta
            played = data.playedSeconds;
            LastSaved = new DateTime(data.savedAt, DateTimeKind.Utc).ToLocalTime();
            for (int i = 0; i < garden.Plots.Count && i < data.garden.Length; i++)
                garden.Plots[i].Load(catalog.Crop(data.garden[i].crop), data.garden[i].grownDays, data.garden[i].watered);
            Comeback.Load(data.nodes.Select(n => (n.id, n.brokenDay > 0 ? (n.brokenDay - 1) * 24 * 60 : n.minutes)));
            foreach (var node in ResourceNode.All.ToArray()) node.Restore();
            foreach (var enemy in FindObjectsByType<Enemy>(FindObjectsSortMode.None)) enemy.Restore();
            owed.Clear();
            owed.AddRange(data.owed);
            player.Story.Load(data.story);
            player.Relations.Load(data.relations);
            player.Mind.Load(data.mind);
            // jogos salvos antes das relações: quem já conversou vira conhecido
            foreach (var id in data.story.Where(s => s.EndsWith("FirstMeeting"))) player.Relations.Ensure(id, RelationLevel.Acquaintance);
        }
    }
}
