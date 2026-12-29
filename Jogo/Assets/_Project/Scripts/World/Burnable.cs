using System.Collections;
using System.Collections.Generic;
using EnchantedVale.Combat;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Raízes ou madeira que fecham um caminho. Só fogo tira.</summary>
    public sealed class Burnable : MonoBehaviour
    {
        const float Reach = 1.5f, BurnSeconds = 1.5f;

        static readonly List<Burnable> all = new();

        [SerializeField] string mark;
        [SerializeField] SpriteRenderer image;
        [SerializeField] Sprite burned;
        [SerializeField] Collider2D[] barriers;
        [SerializeField] EffectLibrary effects;

        bool isBurned;

        void OnEnable() => all.Add(this);
        void OnDisable() => all.Remove(this);

        void Start()
        {
            if (WorldAnchor.Hero.Story.Has(mark)) Clear();
        }

        /// <summary>Um feitiço estourou aqui. Só o fogo faz alguma coisa.</summary>
        public static void Touch(DamageKind kind, Vector2 point, float radius)
        {
            if (kind != DamageKind.Fire) return;
            foreach (var thing in all.ToArray())
                if (!thing.isBurned && Vector2.Distance(thing.transform.position, point) < radius + Reach) thing.StartCoroutine(thing.Burn());
        }

        IEnumerator Burn()
        {
            isBurned = true;
            SoundPlayer.PlayAt(Sfx.FireWall, transform.position);
            for (int i = -1; i <= 1; i++) Effect.Play(effects, effects.wall, (Vector2)transform.position + new Vector2(i * 0.9f, 0.1f * (i & 1)), 22);
            for (float t = 0f; t < 1f; t += Time.deltaTime / BurnSeconds)
            {
                image.color = Color.Lerp(Color.white, new Color(0.35f, 0.2f, 0.16f), t);
                yield return null;
            }
            image.color = Color.white;
            Clear();
            WorldAnchor.Hero.Story.Add(mark);
        }

        void Clear()
        {
            isBurned = true;
            image.sprite = burned;
            foreach (var barrier in barriers) barrier.enabled = false;
        }
    }
}
