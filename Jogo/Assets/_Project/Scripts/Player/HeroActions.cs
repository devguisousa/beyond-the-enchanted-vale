using System;
using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Core;
using EnchantedVale.Settings;
using UnityEngine;

namespace EnchantedVale.Player
{
    public enum HeroAction { Water, Plant }

    /// <summary>Animações de trabalho do herói. O efeito acontece no meio do gesto.</summary>
    public sealed class HeroActions : MonoBehaviour
    {
        const int FramesPerAction = 8;
        const int ViewCount = 5;
        const int EffectFrame = 4;

        [Tooltip("Na ordem da folha: regar e plantar, cada um com 5 vistas de 8 quadros.")]
        [SerializeField] Sprite[] frames;
        [SerializeField] CharacterView view;
        [SerializeField] float frameSeconds = 0.09f;

        PlayerController player;

        public void SetFrames(Sprite[] value) => frames = value;

        void Awake() => player = GetComponent<PlayerController>();

        /// <summary>Com as animações desligadas nas configurações, o efeito é imediato.</summary>
        public void Play(HeroAction action, Vector2 target, Action effect)
        {
            if (!GameSettings.ActionAnimations)
            {
                effect();
                return;
            }
            player.Lock(target);
            StartCoroutine(Run(action, effect));
        }

        IEnumerator Run(HeroAction action, Action effect)
        {
            int first = ((int)action * ViewCount + (int)view.Facing.View) * FramesPerAction;
            for (int i = 0; i < FramesPerAction; i++)
            {
                view.Override(frames[first + i]);
                if (i == EffectFrame) effect();
                yield return new WaitForSeconds(frameSeconds);
            }
            view.ClearOverride();
            player.Unlock();
        }
    }
}
