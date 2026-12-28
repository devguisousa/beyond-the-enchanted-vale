using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Item caído no chão. Salta ao cair e vai para a mochila quando o herói chega perto.</summary>
    public sealed class Loot : MonoBehaviour
    {
        const float JumpSeconds = 0.4f, PickDistance = 0.75f;

        ItemData item;
        PlayerController hero;
        Vector2 from, to;
        float start;
        bool warned;

        public static void Drop(ItemData item, Vector2 position, PlayerController hero, Material material)
        {
            var go = new GameObject("Loot " + item.Id);
            var image = go.AddComponent<SpriteRenderer>();
            image.sprite = item.Icon;
            image.sharedMaterial = material;
            image.spriteSortPoint = SpriteSortPoint.Pivot;
            var loot = go.AddComponent<Loot>();
            loot.item = item;
            loot.hero = hero;
            loot.from = position;
            loot.to = position + Random.insideUnitCircle * 0.5f;
            loot.start = Time.time;
            go.transform.position = position;
        }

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
            if (Vector2.Distance(hero.transform.position, to) > PickDistance)
            {
                warned = false;
                return;
            }
            if (!hero.Inventory.Items.CanAdd(item, 1))
            {
                if (!warned) hero.Inventory.Warn("Mochila cheia.");
                warned = true; // um aviso a cada vez que chega perto
                return;
            }
            hero.Inventory.Items.Add(item, 1);
            hero.Inventory.Announce(item, 1);
            SoundPlayer.Play(Sfx.Pick);
            Destroy(gameObject);
        }
    }
}
