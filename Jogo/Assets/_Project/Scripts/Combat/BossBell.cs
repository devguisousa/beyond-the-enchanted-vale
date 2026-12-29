using System;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Sino do salão dos registros. Mudo até a última parte da luta; aí, cada um devolve um pedaço do som.</summary>
    public sealed class BossBell : MonoBehaviour, IInteractable
    {
        [SerializeField] SpriteRenderer image, prompt;
        [SerializeField] Sprite awake;
        [SerializeField] UnityEngine.Rendering.Universal.Light2D glow;

        Action<BossBell> rung;
        public bool HasRung { get; private set; }
        public Vector2 Position => transform.position;

        void Awake() => prompt.enabled = glow.enabled = false;
        public string HintFor(PlayerController player) => rung == null || HasRung ? null : "Tocar o sino";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        /// <summary>Agora ele pode ser tocado: uma luz fraca chama o olhar.</summary>
        public void Wake(Action<BossBell> whenRung)
        {
            rung = whenRung;
            glow.enabled = true;
            glow.intensity = 0.55f;
        }

        public void Interact(PlayerController player)
        {
            if (rung == null || HasRung) return;
            HasRung = true;
            SoundPlayer.Muted = false;
            SoundPlayer.Play(Sfx.FarBell);
            image.sprite = awake;
            glow.intensity = 1.5f;
            rung(this);
        }
    }
}
