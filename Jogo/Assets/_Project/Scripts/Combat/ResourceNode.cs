using System.Collections.Generic;
using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Pedra ou veio de minério que se quebra a pancadas. Volta depois de alguns dias.</summary>
    [RequireComponent(typeof(SpriteRenderer), typeof(Collider2D))]
    public sealed class ResourceNode : MonoBehaviour, IInteractable
    {
        const int DaysToReturn = 3;
        static readonly List<ResourceNode> standing = new();
        static readonly List<ResourceNode> all = new();
        public static IReadOnlyList<ResourceNode> Standing => standing;
        /// <summary>Inteiros e quebrados, para salvar e carregar.</summary>
        public static IReadOnlyList<ResourceNode> All => all;

        [SerializeField] ItemData item;
        [SerializeField] int count = 2;
        [SerializeField] int blows = 3;
        [SerializeField] int experience = 3;
        [Tooltip("Está solto no chão: apanha-se com a mão, sem bater.")]
        [SerializeField] bool byHand;
        [SerializeField] SpriteRenderer prompt;
        [SerializeField] PlayerController hero;
        [SerializeField] GameTime time;

        SpriteRenderer image;
        Collider2D solid;
        Vector3 place;
        int left, brokenDay;
        float shakeUntil;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear()
        {
            standing.Clear();
            all.Clear();
            remembered.Clear();
        }

        /// <summary>Estável: vem do minério e do lugar dele no mapa, e vai para o jogo salvo.</summary>
        public string Id { get; private set; }
        /// <summary>O dia em que foi quebrado, ou zero se está inteiro.</summary>
        public int BrokenDay => left > 0 ? 0 : brokenDay;

        void Awake()
        {
            if (hero == null) hero = WorldAnchor.Hero;
            if (time == null) time = WorldAnchor.Time;
            image = GetComponent<SpriteRenderer>();
            solid = GetComponent<Collider2D>();
            place = transform.position;
            if (prompt != null) prompt.enabled = false;
            Id = $"{item.Id}@{Mathf.RoundToInt(place.x * 32f)},{Mathf.RoundToInt(place.y * 32f)}";
            // de volta a uma região: o que foi quebrado continua quebrado
            if (remembered.TryGetValue(Id, out int day)) Load(day);
            else Stand();
        }

        public Vector2 Position => place;
        public string HintFor(PlayerController player) => !byHand || left <= 0 ? null : player.Inventory.Items.CanAdd(item, count) ? "Pegar" : "Mochila cheia";

        public void SetHighlighted(bool highlighted)
        {
            if (prompt != null) prompt.enabled = highlighted;
        }

        public void Interact(PlayerController player)
        {
            if (!player.Inventory.Items.CanAdd(item, count)) return;
            Break(time.Clock.Day);
            player.Inventory.Items.Add(item, count);
            player.Inventory.Announce(item, count);
            SoundPlayer.Play(Sfx.Pick);
        }

        /// <summary>Quando cada veio de uma região descarregada foi quebrado.</summary>
        static readonly Dictionary<string, int> remembered = new();
        public static IReadOnlyDictionary<string, int> Remembered => remembered;

        public static void Remember(IEnumerable<(string id, int day)> nodes)
        {
            remembered.Clear();
            foreach (var (id, day) in nodes) remembered[id] = day;
        }

        void OnEnable()
        {
            time.DayStarted += StartDay;
            all.Add(this);
        }

        void OnDisable()
        {
            time.DayStarted -= StartDay;
            standing.Remove(this);
            all.Remove(this);
        }

        /// <summary>Ao carregar: volta ao estado de quando o jogo foi salvo.</summary>
        public void Load(int day)
        {
            if (day <= 0 || time.Clock.Day - day >= DaysToReturn) Stand();
            else Break(day);
        }

        void StartDay(int day)
        {
            if (left <= 0 && day - brokenDay >= DaysToReturn) Stand();
        }

        void Stand()
        {
            left = blows;
            remembered.Remove(Id);
            image.enabled = solid.enabled = true;
            if (!byHand && !standing.Contains(this)) standing.Add(this);
        }

        public void Strike(int force = 1)
        {
            left -= force;
            shakeUntil = Time.time + 0.16f;
            if (left > 0) return;
            Break(time.Clock.Day);
            SoundPlayer.PlayAt(Sfx.RockBreak, place);
            hero.Growth.Gain(experience);
            for (int i = 0; i < count; i++) Loot.Drop(item, place, hero, image.sharedMaterial);
        }

        void Break(int day)
        {
            left = 0;
            brokenDay = day;
            remembered[Id] = day;
            image.enabled = solid.enabled = false;
            standing.Remove(this);
        }

        void Update() =>
            transform.position = Time.time < shakeUntil ? place + new Vector3(Mathf.Round(Mathf.Sin(Time.time * 90f)) / 32f, 0f) : place;
    }
}
