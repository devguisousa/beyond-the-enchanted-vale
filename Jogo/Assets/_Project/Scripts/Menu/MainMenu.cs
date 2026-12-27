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

        VisualElement home, naming;
        Button resume, start;
        TextField heroName;
        Label warning;
        OptionsPanel options;
        SaveData saved;

        void Start()
        {
            Time.timeScale = 1f;
            var root = GetComponent<UIDocument>().rootVisualElement;
            home = root.Q("home");
            naming = root.Q("naming");
            resume = root.Q<Button>("continue");
            start = root.Q<Button>("start");
            heroName = root.Q<TextField>("hero-name");
            warning = root.Q<Label>("overwrite-warning");
            options = new OptionsPanel(root);

            saved = SaveFile.Read();
            resume.SetEnabled(saved != null);
            resume.text = saved == null ? "Continuar" : $"Continuar: {GameSession.CleanName(saved.heroName)}, dia {saved.day}";
            resume.clicked += () => { GameSession.Continue(saved); SceneManager.LoadScene(GameScene); };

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
            GameSession.StartNew(heroName.value);
            SceneManager.LoadScene(GameScene);
        }

        void Show(VisualElement panel)
        {
            home.style.display = panel == home ? DisplayStyle.Flex : DisplayStyle.None;
            naming.style.display = panel == naming ? DisplayStyle.Flex : DisplayStyle.None;
            if (panel == home) (saved != null ? resume : home.Q<Button>("new-game")).Focus();
        }
    }
}
