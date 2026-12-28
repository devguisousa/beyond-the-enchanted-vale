using System;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>Pausa com Esc: continuar, salvar, configurações e voltar ao menu inicial.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class PauseMenu : MonoBehaviour
    {
        const string MenuScene = "MainMenu";

        [SerializeField] PlayerController player;
        [SerializeField] SaveManager saves;
        [SerializeField] GameCatalog catalog;

        VisualElement root, panel;
        OptionsPanel options;
        SavesPanel spaces;
        Label status;

        public bool IsOpen { get; private set; }

        void Start()
        {
            root = GetComponent<UIDocument>().rootVisualElement.Q("pause");
            panel = root.Q("pause-panel");
            options = new OptionsPanel(root);
            spaces = new SavesPanel(root, catalog);
            status = root.Q<Label>("pause-warning");
            root.Q<Button>("pause-save").clicked += () => { ShowPanel(false); spaces.OpenToSave(SaveIn, () => ShowPanel(true)); };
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
            else if (spaces.IsOpen) spaces.StepBack();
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
            if (!show) return;
            bool danger = saves.IsInDanger;
            root.Q<Button>("pause-save").SetEnabled(!danger && GameSession.IsSaved);
            status.text = !GameSession.IsSaved ? "O modo de teste não é salvo." : (danger ? "Há perigo por perto: não dá para salvar agora.\n" : string.Empty) + LastSavedText(saves.LastSaved, DateTime.Now);
            root.Q<Button>("pause-continue").Focus();
        }

        void SaveIn(int space)
        {
            if (!saves.SaveIn(space))
            {
                spaces.Warn("Não foi possível salvar.");
                return;
            }
            spaces.Close();
            status.text = $"Jogo salvo no espaço {space}.";
        }

        /// <summary>Quem vai sair precisa saber o que perde.</summary>
        public static string LastSavedText(DateTime? saved, DateTime now)
        {
            if (saved == null) return "Este jogo ainda não foi salvo.";
            int minutes = (int)(now - saved.Value).TotalMinutes;
            return minutes < 1 ? "Salvo agora há pouco." : minutes < 60 ? $"Salvo há {minutes} min." : minutes < 24 * 60 ? $"Salvo há {minutes / 60}h{minutes % 60:00}." : "Salvo há mais de um dia.";
        }
    }
}
