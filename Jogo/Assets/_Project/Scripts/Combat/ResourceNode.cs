using System.Collections.Generic;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Pedra ou veio de minério que se quebra a pancadas. Volta depois de alguns dias.</summary>
    [RequireComponent(typeof(SpriteRenderer), typeof(Collider2D))]
    public sealed class ResourceNode : MonoBehaviour
    {
        const int DaysToReturn = 3;
        static readonly List<ResourceNode> standing = new();
        public static IReadOnlyList<ResourceNode> Standing => standing;

        [SerializeField] ItemData item;
        [SerializeField] int count = 2;
        [SerializeField] int blows = 3;
        [SerializeField] int experience = 3;
        [SerializeField] PlayerController hero;
        [SerializeField] GameTime time;

        SpriteRenderer image;
        Collider2D solid;
        Vector3 place;
        int left, brokenDay;
        float shakeUntil;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => standing.Clear();

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            solid = GetComponent<Collider2D>();
            place = transform.position;
            Stand();
        }

        void OnEnable() => time.DayStarted += StartDay;

        void OnDisable()
        {
            time.DayStarted -= StartDay;
            standing.Remove(this);
        }

        void StartDay(int day)
        {
            if (left <= 0 && day - brokenDay >= DaysToReturn) Stand();
        }

        void Stand()
        {
            left = blows;
            image.enabled = solid.enabled = true;
            if (!standing.Contains(this)) standing.Add(this);
        }

        public void Strike(int force = 1)
        {
            left -= force;
            shakeUntil = Time.time + 0.16f;
            if (left > 0) return;
            brokenDay = time.Clock.Day;
            SoundPlayer.PlayAt(Sfx.RockBreak, place);
            hero.Growth.Gain(experience);
            image.enabled = solid.enabled = false;
            standing.Remove(this);
            for (int i = 0; i < count; i++) Loot.Drop(item, place, hero, image.sharedMaterial);
        }

        void Update() =>
            transform.position = Time.time < shakeUntil ? place + new Vector3(Mathf.Round(Mathf.Sin(Time.time * 90f)) / 32f, 0f) : place;
    }
}
