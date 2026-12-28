using EnchantedVale.Player;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>Pausa com Esc: continuar, configurações e voltar ao menu inicial.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class PauseMenu : MonoBehaviour
    {
        const string MenuScene = "MainMenu";

        [SerializeField] PlayerController player;

        VisualElement root, panel;
        OptionsPanel options;

        public bool IsOpen { get; private set; }

        void Start()
        {
            root = GetComponent<UIDocument>().rootVisualElement.Q("pause");
            panel = root.Q("pause-panel");
            options = new OptionsPanel(root);
            root.Q<Button>("pause-continue").clicked += () => SetOpen(false);
            root.Q<Button>("pause-settings").clicked += () => { ShowPanel(false); options.Open(() => ShowPanel(true)); };
            root.Q<Button>("pause-quit").clicked += () => { Time.timeScale = 1f; SceneManager.LoadScene(MenuScene); };
            root.style.display = DisplayStyle.None;
        }

        void OnDestroy() => Time.timeScale = 1f;

        void Update()
        {
            if (Keyboard.current == null || !Keyboard.current.escapeKey.wasPressedThisFrame) return;
            if (!IsOpen)
            {
                if (player.CanAct) SetOpen(true);
            }
            else if (options.IsListening) return;
            else if (options.IsOpen) options.Close();
            else SetOpen(false);
        }

        void SetOpen(bool open)
        {
            IsOpen = open;
            Time.timeScale = open ? 0f : 1f;
            root.style.display = open ? DisplayStyle.Flex : DisplayStyle.None;
            if (open)
            {
                player.Lock();
                ShowPanel(true);
            }
            else player.Unlock();
        }

        void ShowPanel(bool show)
        {
            panel.style.display = show ? DisplayStyle.Flex : DisplayStyle.None;
            if (show) root.Q<Button>("pause-continue").Focus();
        }
    }
}
