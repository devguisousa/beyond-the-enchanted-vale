using System;
using EnchantedVale.Settings;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>Tela de configurações, usada no menu inicial e na pausa.</summary>
    public sealed class OptionsPanel
    {
        readonly VisualElement root;
        readonly Button animations, fullscreen, back;
        Action closed;

        public OptionsPanel(VisualElement document)
        {
            root = document.Q("options");
            animations = root.Q<Button>("option-animations");
            fullscreen = root.Q<Button>("option-fullscreen");
            back = root.Q<Button>("option-back");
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
            ShowFullscreen(GameSettings.Fullscreen);
        }

        void ShowFullscreen(bool on) => fullscreen.text = "Tela cheia: " + (on ? "sim" : "não");
    }
}
