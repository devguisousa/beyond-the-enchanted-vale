using System;
using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>Tela de configurações, usada no menu inicial e na pausa.</summary>
    public sealed class OptionsPanel
    {
        readonly VisualElement root;
        readonly Button animations, fullscreen, music, effects, back;
        Action closed;

        public OptionsPanel(VisualElement document)
        {
            root = document.Q("options");
            animations = root.Q<Button>("option-animations");
            fullscreen = root.Q<Button>("option-fullscreen");
            back = root.Q<Button>("option-back");
            music = root.Q<Button>("option-music");
            effects = root.Q<Button>("option-effects");
            music.clicked += () => { GameSettings.MusicVolume = Next(GameSettings.MusicVolume); Refresh(); };
            effects.clicked += () => { GameSettings.EffectsVolume = Next(GameSettings.EffectsVolume); Refresh(); };
            animations.clicked += () => { GameSettings.ActionAnimations = !GameSettings.ActionAnimations; Refresh(); };
            fullscreen.clicked += () =>
            {
                bool next = !GameSettings.Fullscreen;
                GameSettings.Fullscreen = next;
                ShowFullscreen(next);   // a troca só termina no quadro seguinte
            };
            back.clicked += Close;
            root.style.display = DisplayStyle.None;
        }

        public bool IsOpen => root.style.display == DisplayStyle.Flex;

        public void Open(Action onClosed)
        {
            closed = onClosed;
            root.style.display = DisplayStyle.Flex;
            Refresh();
            animations.Focus();
        }

        public void Close()
        {
            root.style.display = DisplayStyle.None;
            closed?.Invoke();
        }

        void Refresh()
        {
            animations.text = "Animar plantar e regar: " + (GameSettings.ActionAnimations ? "sim" : "não");
            music.text = "Música: " + Percent(GameSettings.MusicVolume);
            effects.text = "Efeitos: " + Percent(GameSettings.EffectsVolume);
            ShowFullscreen(GameSettings.Fullscreen);
        }

        /// <summary>Cada clique sobe 10%; depois do máximo, volta ao mudo.</summary>
        static float Next(float volume) => volume >= 0.99f ? 0f : Mathf.Round(volume * 10f + 1f) / 10f;
        static string Percent(float volume) => volume <= 0f ? "mudo" : $"{Mathf.RoundToInt(volume * 100f)}%";

        void ShowFullscreen(bool on) => fullscreen.text = "Tela cheia: " + (on ? "sim" : "não");
    }
}
