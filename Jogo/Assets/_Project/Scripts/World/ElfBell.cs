using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Sino élfico: tocado uma vez, acorda. Depois, responde aos outros já acordados do lugar e leva de um ao seguinte.</summary>
    public sealed class ElfBell : MonoBehaviour, IInteractable
    {
        public const string MarkPrefix = "Sino:";
        static readonly List<ElfBell> bells = new();

        [SerializeField] string id;
        [SerializeField] SpriteRenderer image, prompt;
        [SerializeField] Sprite awake;
        [SerializeField] UnityEngine.Rendering.Universal.Light2D glow;

        string Mark => MarkPrefix + id;
        bool IsAwake => WorldAnchor.Hero.Story.Has(Mark);
        public Vector2 Position => transform.position;

        void OnEnable() => bells.Add(this);
        void OnDisable() => bells.Remove(this);

        void Start()
        {
            prompt.enabled = false;
            Show(IsAwake);
        }

        public string HintFor(PlayerController player) => !IsAwake ? "Tocar o sino" : Next() == null ? "Tocar" : "Ir até o outro sino";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        ElfBell Next()
        {
            var ring = bells.Where(b => b == this || b.IsAwake).OrderBy(b => b.id, System.StringComparer.Ordinal).ToList();
            return ring.Count < 2 ? null : ring[(ring.IndexOf(this) + 1) % ring.Count];
        }

        public void Interact(PlayerController player)
        {
            SoundPlayer.Play(Sfx.FarBell);
            if (!IsAwake)
            {
                Show(true);
                player.Story.Add(Mark);
                return;
            }
            var next = Next();
            if (next == null)
            {
                player.Inventory.Warn("O som vai longe, e nada responde.\nDeve haver outro.");
                return;
            }
            player.Lock();
            WorldAnchor.Fader.FadeThrough(() =>
            {
                player.Teleport((Vector2)next.transform.position + Vector2.down * 0.9f, Vector2.down);
                return string.Empty;
            }, player.Unlock, quick: true);
        }

        void Show(bool ringing)
        {
            glow.enabled = ringing;
            if (ringing) image.sprite = awake;
        }
    }
}
