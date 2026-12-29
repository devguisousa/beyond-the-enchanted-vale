using EnchantedVale.Combat;
using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Alavanca, comporta ou registro de uma máquina: guarda uma marca quando acionada. Pode pedir uma peça que falta, e pode
    /// não fazer nada enquanto outra parte da máquina está parada.
    /// </summary>
    public sealed class MachineLever : MonoBehaviour, IInteractable
    {
        [SerializeField] string mark;
        [SerializeField] string hint = "Puxar";
        [Tooltip("Sem esta marca, a máquina não responde.")]
        [SerializeField] string needs;
        [SerializeField, TextArea] string idleText;
        [Tooltip("A peça que falta, gasta ao usar.")]
        [SerializeField] ItemData part;
        [SerializeField, TextArea] string missingText;
        [SerializeField] SpriteRenderer image, prompt;
        [SerializeField] Sprite off, on;
        [SerializeField] Sfx sound = Sfx.FarCreak;
        [Tooltip("Até onde se ouve, em tiles.")]
        [SerializeField] float loudness = 10f;

        bool isOn;
        public Vector2 Position => transform.position;

        void Start()
        {
            prompt.enabled = false;
            Set(WorldAnchor.Hero.Story.Has(mark));
        }

        public string HintFor(PlayerController player) => isOn ? null : hint;
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (isOn) return;
            if (part != null && player.Inventory.Items.CountOf(part) == 0)
            {
                player.Inventory.Warn(missingText);
                return;
            }
            if (!string.IsNullOrEmpty(needs) && !player.Story.Has(needs))
            {
                SoundPlayer.Play(Sfx.Block, 0.6f);
                player.Inventory.Warn(idleText);
                return;
            }
            if (part != null) player.Inventory.Items.Remove(part, 1);
            SoundPlayer.Play(sound);
            CameraShake.Kick(2f);
            Set(true);
            player.Story.Add(mark);
            Noise.Make(transform.position, loudness);
        }

        void Set(bool value)
        {
            isOn = value;
            image.sprite = value ? on : off;
        }
    }
}
