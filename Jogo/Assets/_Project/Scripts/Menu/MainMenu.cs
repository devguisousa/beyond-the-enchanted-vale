using System.Linq;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>Menu inicial: continuar, carregar, jogo novo com nome, configurações e sair.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class MainMenu : MonoBehaviour
    {
        const string GameScene = "ValleyRoad";

        [SerializeField] GameCatalog catalog;

        VisualElement home, naming, title;
        Button resume, load, start;
        TextField heroName;
        Label warning;
        OptionsPanel options;
        SavesPanel spaces;
        SavedGame saved;
        int space;
        HeroAppearance chosen;

        void Start()
        {
            Time.timeScale = 1f;
            var root = GetComponent<UIDocument>().rootVisualElement;
            home = root.Q("home");
            naming = root.Q("naming");
            title = root.Q("title");
            resume = root.Q<Button>("continue");
            start = root.Q<Button>("start");
            heroName = root.Q<TextField>("hero-name");
            warning = root.Q<Label>("overwrite-warning");
            options = new OptionsPanel(root);

            spaces = new SavesPanel(root, catalog);
            load = root.Q<Button>("load");
            resume.clicked += () => Resume(saved);
            load.clicked += () => { Show(null); spaces.OpenToLoad(Resume, () => Show(home)); };

            var choices = root.Q("appearance-row");
            foreach (var appearance in catalog.Appearances)
            {
                var button = new Button { name = "appearance-" + appearance.Id, text = appearance.DisplayName };
                button.AddToClassList("appearance");
                var picture = new VisualElement { pickingMode = PickingMode.Ignore };
                picture.AddToClassList("appearance-picture");
                picture.style.backgroundImage = new StyleBackground(appearance.Picture);
                button.Add(picture);
                button.clicked += () =>
                {
                    Choose(choices, button, appearance);
                    heroName.Focus(); // para digitar o nome sem precisar clicar no campo
                };
                choices.Add(button);
                if (chosen == null) Choose(choices, button, appearance);
            }

            heroName.maxLength = GameSession.MaxNameLength;
            root.Q<Button>("new-game").clicked += OpenNaming;
            start.clicked += StartNew;
            heroName.RegisterCallback<KeyDownEvent>(e =>
            {
                if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter) StartNew();
            }, TrickleDown.TrickleDown);
            root.Q<Button>("naming-back").clicked += () => Show(home);
            root.Q<Button>("settings").clicked += () => { Show(null); options.Open(() => Show(home)); };
            root.Q<Button>("quit").clicked += Application.Quit;
            Show(home);
        }

        void StartNew()
        {
            if (space > 0)
            {
                StartIn(space);
                return;
            }
            Show(null);
            spaces.OpenToReplace(StartIn, () => Show(naming));
        }

        void StartIn(int chosenSpace)
        {
            GameSession.StartNew(heroName.value, chosen.Id, chosenSpace);
            SceneManager.LoadScene(GameScene);
        }

        void OpenNaming()
        {
            space = SaveFile.FirstFree();
            warning.text = space > 0 ? $"Este jogo vai ficar no espaço {space}." : "Todos os espaços estão ocupados. No próximo passo, você escolhe qual dá lugar a este.";
            Show(naming);
            heroName.Focus();
        }

        static void Resume(SavedGame game)
        {
            GameSession.Continue(game.Data, game.Space);
            SceneManager.LoadScene(GameScene);
        }

        /// <summary>O último jogo salvo, de qualquer espaço. Muda se alguém apagar um deles.</summary>
        void RefreshSaved()
        {
            saved = SaveFile.Latest();
            resume.SetEnabled(saved != null);
            load.SetEnabled(Enumerable.Range(1, SaveFile.Spaces).Any(SaveFile.IsTaken));
            resume.text = saved == null ? "Continuar" : $"Continuar: {GameSession.CleanName(saved.Data.heroName)}, dia {saved.Data.day}";
        }

        void Choose(VisualElement row, Button button, HeroAppearance appearance)
        {
            chosen = appearance;
            foreach (var other in row.Children()) other.EnableInClassList("chosen", other == button);
        }

        void Show(VisualElement panel)
        {
            home.style.display = panel == home ? DisplayStyle.Flex : DisplayStyle.None;
            naming.style.display = panel == naming ? DisplayStyle.Flex : DisplayStyle.None;
            if (panel == home) RefreshSaved();
            // as outras telas precisam da altura toda
            title.style.display = panel == home ? DisplayStyle.Flex : DisplayStyle.None;
            if (panel == home) (saved != null ? resume : home.Q<Button>("new-game")).Focus();
        }
    }
}
