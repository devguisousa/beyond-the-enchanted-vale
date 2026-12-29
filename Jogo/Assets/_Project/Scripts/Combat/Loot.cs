using System.Collections.Generic;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Item caído no chão. Salta ao cair e vai para a mochila quando o herói chega perto. O que o próprio herói soltou espera ele
    /// se afastar antes de voltar para a mochila, e fica no jogo salvo.
    /// </summary>
    public sealed class Loot : MonoBehaviour
    {
        const float JumpSeconds = 0.4f, PickDistance = 0.75f, AwayDistance = 1.3f;

        static readonly List<Loot> left = new();
        /// <summary>O que o herói soltou e ainda está no chão.</summary>
        public static IReadOnlyList<Loot> Left => left;

        ItemStack stack;
        PlayerController hero;
        Vector2 from, to;
        float start;
        bool warned, waitsAway;

        public ItemStack Stack => stack;
        public Vector2 Place => to;

        public static void Drop(ItemData item, Vector2 position, PlayerController hero, Material material) =>
            Create(new ItemStack(item, 1), position, position + Random.insideUnitCircle * 0.5f, hero, material);

        /// <summary>Solto de propósito, aos pés do herói.</summary>
        public static void Leave(ItemStack stack, Vector2 position, PlayerController hero)
        {
            var loot = Create(stack, position, position, hero, hero.GetComponentInChildren<SpriteRenderer>().sharedMaterial);
            loot.waitsAway = true;
            left.Add(loot);
        }

        static Loot Create(ItemStack stack, Vector2 from, Vector2 to, PlayerController hero, Material material)
        {
            var go = new GameObject("Loot " + stack.Item.Id);
            var image = go.AddComponent<SpriteRenderer>();
            image.sprite = stack.Item.Icon;
            image.sharedMaterial = material;
            image.spriteSortPoint = SpriteSortPoint.Pivot;
            var loot = go.AddComponent<Loot>();
            (loot.stack, loot.hero, loot.from, loot.to, loot.start) = (stack, hero, from, to, Time.time);
            go.transform.position = from;
            return loot;
        }

        void OnDestroy() => left.Remove(this);

        void Update()
        {
            float t = (Time.time - start) / JumpSeconds;
            if (t < 1f)
            {
                transform.position = Vector2.Lerp(from, to, t) + Vector2.up * (Mathf.Sin(t * Mathf.PI) * 0.6f);
                return;
            }
            transform.position = to;
            if (hero.IsLocked) return;
            float distance = Vector2.Distance(hero.transform.position, to);
            if (distance > AwayDistance) waitsAway = false;
            if (distance > PickDistance)
            {
                warned = false;
                return;
            }
            if (waitsAway) return;
            int over = hero.Inventory.Items.Add(stack), taken = stack.Count - over;
            if (taken > 0)
            {
                hero.Inventory.Announce(stack.Item, taken);
                SoundPlayer.Play(Sfx.Pick);
            }
            if (over == 0)
            {
                Destroy(gameObject);
                return;
            }
            stack = new ItemStack(stack.Item, over, stack.Wear, stack.Level);
            if (!warned) hero.Inventory.Warn("Mochila cheia.");
            warned = true; // um aviso a cada vez que chega perto
        }
    }
}
