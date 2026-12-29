using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>Um vitral. Sem as tábuas, a cor dele entra e desenha uma mancha no chão.</summary>
    public sealed class StainedGlass : MonoBehaviour, IInteractable
    {
        [SerializeField] SpriteRenderer image, stain, prompt;
        [SerializeField] Sprite closed, open;
        [SerializeField] Light2D glow;

        GlassPuzzle puzzle;
        public bool IsOpen { get; private set; }
        public Vector2 Position => transform.position;

        void Awake()
        {
            prompt.enabled = false;
            SetOpen(false);
        }

        public void Join(GlassPuzzle owner) => puzzle = owner;
        public string HintFor(PlayerController player) => IsOpen || puzzle == null || !puzzle.CanTouch ? null : "Tirar as tábuas";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (HintFor(player) == null) return;
            SoundPlayer.Play(Sfx.RockBreak, 0.6f);
            SetOpen(true);
            puzzle.Opened(this);
        }

        public void SetOpen(bool value)
        {
            IsOpen = value;
            image.sprite = value ? open : closed;
            stain.enabled = glow.enabled = value;
        }
    }
}
