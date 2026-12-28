using System.Collections.Generic;
using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Pedra ou veio de minério que se quebra a pancadas. Volta depois de algumas horas do jogo, fora da vista do herói.</summary>
    [RequireComponent(typeof(SpriteRenderer), typeof(Collider2D))]
    public sealed class ResourceNode : MonoBehaviour, IInteractable
    {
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
        int left;
        float shakeUntil;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear()
        {
            standing.Clear();
            all.Clear();
        }

        /// <summary>Estável: vem do minério e do lugar dele no mapa, e vai para o jogo salvo.</summary>
        public string Id { get; private set; }
        public bool IsBroken => left <= 0;

        void Awake()
        {
            if (hero == null) hero = WorldAnchor.Hero;
            if (time == null) time = WorldAnchor.Time;
            image = GetComponent<SpriteRenderer>();
            solid = GetComponent<Collider2D>();
            place = transform.position;
            if (prompt != null) prompt.enabled = false;
            Id = $"{item.Id}@{Mathf.RoundToInt(place.x * 32f)},{Mathf.RoundToInt(place.y * 32f)}";
            Restore();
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
            Break();
            player.Inventory.Items.Add(item, count);
            player.Inventory.Announce(item, count);
            SoundPlayer.Play(Sfx.Pick);
        }

        void OnEnable() => all.Add(this);

        void OnDisable()
        {
            standing.Remove(this);
            all.Remove(this);
        }

        bool IsAway => Comeback.IsAway(Id, time.Clock.ElapsedMinutes, Comeback.ResourceHours);

        /// <summary>Ao carregar ou voltar a uma região: o que foi quebrado há pouco continua quebrado.</summary>
        public void Restore()
        {
            if (IsAway) Vanish();
            else Stand();
        }

        void Stand()
        {
            left = blows;
            Comeback.Return(Id);
            image.enabled = solid.enabled = true;
            if (!byHand && !standing.Contains(this)) standing.Add(this);
        }

        public void Strike(int force = 1)
        {
            left -= force;
            shakeUntil = Time.time + 0.16f;
            if (left > 0) return;
            Break();
            SoundPlayer.PlayAt(Sfx.RockBreak, place);
            hero.Growth.Gain(experience);
            for (int i = 0; i < count; i++) Loot.Drop(item, place, hero, image.sharedMaterial);
        }

        void Break()
        {
            Comeback.Leave(Id, time.Clock.ElapsedMinutes);
            Vanish();
        }

        void Vanish()
        {
            left = 0;
            image.enabled = solid.enabled = false;
            standing.Remove(this);
        }

        void Update()
        {
            if (left <= 0 && !IsAway && !Enemy.IsOnScreen(place)) Stand();
            transform.position = Time.time < shakeUntil ? place + new Vector3(Mathf.Round(Mathf.Sin(Time.time * 90f)) / 32f, 0f) : place;
        }
    }
}
