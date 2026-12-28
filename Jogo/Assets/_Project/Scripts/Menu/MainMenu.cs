using System.Collections;
using System.Linq;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.UI;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>Menu inicial: continuar, carregar, jogo novo com nome, configurações, créditos e sair.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class MainMenu : MonoBehaviour
    {
        const string GameScene = "ValleyRoad";
        const float LeaveSeconds = 0.4f, ArriveEvery = 0.07f;

        [SerializeField] GameCatalog catalog;
        [SerializeField] TextAsset creditsText;

        VisualElement home, naming, title, veil;
        Button resume, load, start;
        TextField heroName;
        Label warning;
        OptionsPanel options;
        SavesPanel spaces;
        CreditsPanel credits;
        SavedGame saved;
        int space;
        HeroAppearance chosen;
        bool leaving, story;

        void Start()
        {
            Time.timeScale = 1f;
            var root = GetComponent<UIDocument>().rootVisualElement;
            home = root.Q("home");
            naming = root.Q("naming");
            title = root.Q("title");
            veil = root.Q("veil");
            resume = root.Q<Button>("continue");
            start = root.Q<Button>("start");
            heroName = root.Q<TextField>("hero-name");
            warning = root.Q<Label>("overwrite-warning");
            options = new OptionsPanel(root);

            spaces = new SavesPanel(root, catalog);
            credits = new CreditsPanel(root, creditsText);
            root.Q<Button>("open-credits").clicked += () => { Show(null); credits.Open(() => Show(home)); };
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
            root.Q<Button>("new-game").clicked += () => OpenNaming(story: true);
            root.Q<Button>("test-game").clicked += () => OpenNaming(story: false);
            start.clicked += StartNew;
            heroName.RegisterCallback<KeyDownEvent>(e =>
            {
                if (e.keyCode is KeyCode.Return or KeyCode.KeypadEnter) StartNew();
            }, TrickleDown.TrickleDown);
            root.Q<Button>("naming-back").clicked += () => Show(home);
            root.Q<Button>("settings").clicked += () => { Show(null); options.Open(() => Show(home)); };
            root.Q<Button>("quit").clicked += Application.Quit;
            Show(home);
            StartCoroutine(Arrive());
        }

        /// <summary>A noite se abre, e os botões aparecem um depois do outro. Eles já funcionam desde o começo.</summary>
        IEnumerator Arrive()
        {
            var buttons = home.Query<Button>().ToList();
            foreach (var button in buttons) button.style.opacity = 0f;
            yield return null;
            yield return null;
            if (!leaving) veil.RemoveFromClassList("closed");
            foreach (var button in buttons)
            {
                yield return new WaitForSecondsRealtime(ArriveEvery);
                button.style.opacity = StyleKeyword.Null;
            }
        }

        /// <summary>Escurece e entra no jogo.</summary>
        IEnumerator Leave()
        {
            leaving = true;
            veil.pickingMode = PickingMode.Position;
            veil.AddToClassList("leaving");
            veil.AddToClassList("closed");
            yield return new WaitForSecondsRealtime(LeaveSeconds);
            ScreenFader.OpenFromDark = true;
            SceneManager.LoadScene(GameScene);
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
            if (leaving) return;
            GameSession.StartNew(heroName.value, chosen.Id, chosenSpace, story);
            // no teste, direto ao ponto: sem abertura
            GameSession.IsBrandNew = story;
            StartCoroutine(Leave());
        }

        void OpenNaming(bool story)
        {
            this.story = story;
            naming.Q<Label>(className: "panel-title").text = story ? "Quem é você?" : "Modo de teste";
            space = SaveFile.FirstFree();
            warning.text = (story ? string.Empty : "Todas as armas e a ruína, para experimentar.\n") + (space > 0 ? $"Este jogo vai ficar no espaço {space}." : "Todos os espaços estão ocupados. No próximo passo, você escolhe qual dá lugar a este.");
            Show(naming);
            heroName.Focus();
        }

        void Resume(SavedGame game)
        {
            if (leaving) return;
            GameSession.Continue(game.Data, game.Space);
            StartCoroutine(Leave());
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
