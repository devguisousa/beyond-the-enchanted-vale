using EnchantedVale.Player;
using EnchantedVale.Saving;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>Menu inicial: continuar, jogo novo com nome, configurações e sair.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class MainMenu : MonoBehaviour
    {
        const string GameScene = "ValleyRoad";

        [SerializeField] GameCatalog catalog;

        VisualElement home, naming, title;
        Button resume, start;
        TextField heroName;
        Label warning;
        OptionsPanel options;
        SaveData saved;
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

            saved = SaveFile.Read();
            resume.SetEnabled(saved != null);
            resume.text = saved == null ? "Continuar" : string.Empty;
            if (saved != null)
            {
                // o número vai à parte, na fonte em que o 5 não parece um S
                resume.Add(new Label($"Continuar: {GameSession.CleanName(saved.heroName)}, dia") { pickingMode = PickingMode.Ignore });
                resume.Add(new Label(saved.day.ToString()) { name = "saved-day", pickingMode = PickingMode.Ignore });
            }
            resume.clicked += () => { GameSession.Continue(saved); SceneManager.LoadScene(GameScene); };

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
            warning.style.display = saved == null ? DisplayStyle.None : DisplayStyle.Flex;
            root.Q<Button>("new-game").clicked += () => { Show(naming); heroName.Focus(); };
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
            GameSession.StartNew(heroName.value, chosen.Id);
            SceneManager.LoadScene(GameScene);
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
            // a escolha do protagonista precisa da altura toda
            title.style.display = panel == naming ? DisplayStyle.None : DisplayStyle.Flex;
            if (panel == home) (saved != null ? resume : home.Q<Button>("new-game")).Focus();
        }
    }
}
