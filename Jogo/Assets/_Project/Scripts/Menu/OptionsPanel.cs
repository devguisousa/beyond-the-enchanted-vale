using System;
using System.Linq;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>
    /// Tela de configurações, usada no menu inicial e na pausa. Cada placa abre uma categoria.
    /// Só há opção para o que o jogo já faz, e toda mudança vale na hora.
    /// </summary>
    public sealed class OptionsPanel
    {
        static readonly string[] LevelNames = { "Baixo", "Médio", "Alto", "Personalizado" };
        static readonly string[] SpeedNames = { "devagar", "normal", "depressa", "de uma vez" };
        static readonly (Command command, string name, string mouse)[] Commands =
        {
            (Command.Strike, "Golpear", "botão esquerdo"), (Command.Guard, "Defender", "botão direito"), (Command.Spell, "Feitiço de chão", null), (Command.Light, "Luz que revela", null), (Command.Special, "Especial", null),
            (Command.Dodge, "Esquivar", null), (Command.Eat, "Comer", null), (Command.Gift, "Presentear", null), (Command.Gesture, "Fazer um gesto", null), (Command.Bag, "Mochila", null), (Command.Map, "Mapa", null),
        };

        readonly VisualElement root, page, tabs;
        readonly Label note;
        Action closed, refresh;
        Command? waiting;
        Button waitingButton;
        int listenFrom;

        public OptionsPanel(VisualElement document)
        {
            root = document.Q("options");
            tabs = root.Q("option-tabs");
            page = root.Q("option-page");
            note = root.Q<Label>("option-note");
            root.Q<Button>("option-back").clicked += Close;
            AddTab("audio", "Áudio", ShowAudio);
            AddTab("video", "Vídeo", ShowVideo);
            AddTab("graphics", "Gráficos", ShowGraphics);
            AddTab("interface", "Interface", ShowInterface);
            AddTab("play", "Jogo", ShowPlay);
            AddTab("keys", "Controles", ShowKeys);
            root.schedule.Execute(Listen).Every(0);
            root.style.display = DisplayStyle.None;
        }

        public bool IsOpen => root.style.display == DisplayStyle.Flex;
        /// <summary>Esperando a tecla nova de um comando: Esc só desiste da troca.</summary>
        public bool IsListening => waiting != null || Time.frameCount <= listenFrom;

        public void Open(Action onClosed)
        {
            closed = onClosed;
            root.style.display = DisplayStyle.Flex;
            root.AddToClassList("arriving");
            root.schedule.Execute(() => root.RemoveFromClassList("arriving")).StartingIn(20);
            Turn("audio", ShowAudio);
            tabs.Q<Button>("tab-audio").Focus();
        }

        public void Close()
        {
            StopListening();
            root.style.display = DisplayStyle.None;
            closed?.Invoke();
        }

        // ---------------------------------------------------------------- categorias
        void AddTab(string id, string name, Action show)
        {
            var tab = new Button { name = "tab-" + id, text = name };
            tab.AddToClassList("wood-button");
            tab.AddToClassList("option-tab");
            tab.clicked += () => Turn(id, show);
            tabs.Add(tab);
        }

        void Turn(string id, Action show)
        {
            StopListening();
            refresh = null;
            page.Clear();
            note.text = string.Empty;
            foreach (var tab in tabs.Children()) tab.EnableInClassList("active", tab.name == "tab-" + id);
            show();
            refresh?.Invoke();
        }

        void ShowAudio()
        {
            Slide("master", "Volume geral", () => GameSettings.MasterVolume, v => GameSettings.MasterVolume = v);
            Slide("music", "Música", () => GameSettings.MusicVolume, v => GameSettings.MusicVolume = v);
            Slide("effects", "Efeitos", () => GameSettings.EffectsVolume, v => GameSettings.EffectsVolume = v, Sfx.Pick);
            Slide("ambience", "Ambiente", () => GameSettings.AmbienceVolume, v => GameSettings.AmbienceVolume = v, Sfx.FarCreak);
            Slide("dialogue", "Conversas", () => GameSettings.DialogueVolume, v => GameSettings.DialogueVolume = v, Sfx.Talk);
        }

        void ShowVideo()
        {
            Switch("fullscreen", "Tela cheia", () => GameSettings.Fullscreen, v => GameSettings.Fullscreen = v);
            Choose("window", "Tamanho da janela", () => GameSettings.Windows.Count, () => GameSettings.WindowIndex, v => GameSettings.WindowIndex = v, i => $"{GameSettings.Windows[i].x} x {GameSettings.Windows[i].y}");
            Switch("vsync", "Sincronia vertical", () => GameSettings.VSync, v => GameSettings.VSync = v);
            Choose("frames", "Limite de quadros", () => GameSettings.FrameLimits.Length, () => Mathf.Max(0, Array.IndexOf(GameSettings.FrameLimits, GameSettings.FrameLimit)), v => GameSettings.FrameLimit = GameSettings.FrameLimits[v], i => i == 0 ? "sem limite" : GameSettings.FrameLimits[i] + " por segundo");
            note.text = "O tamanho vale fora da tela cheia. Com a sincronia ligada, o monitor decide os quadros.";
        }

        void ShowGraphics()
        {
            Choose("level", "Qualidade", () => 3, () => (int)GameSettings.Graphics, v => GameSettings.Graphics = (GraphicsLevel)v, i => LevelNames[i]);
            Switch("lights", "Luz dos feitiços", () => GameSettings.EffectLights, v => GameSettings.EffectLights = v);
            Switch("trails", "Rastros dos feitiços", () => GameSettings.SpellTrails, v => GameSettings.SpellTrails = v);
            Switch("marks", "Marcas no chão", () => GameSettings.GroundMarks, v => GameSettings.GroundMarks = v);
            Switch("shadows", "Sombras do sol, das nuvens e das grutas", () => GameSettings.SunShadows, v => GameSettings.SunShadows = v);
            Switch("life", "Borboletas, folhas e vaga-lumes", () => GameSettings.AmbientLife, v => GameSettings.AmbientLife = v);
            note.text = "Em computador modesto, comece pelo nível Baixo.";
        }

        void ShowInterface()
        {
            Choose("speed", "Letras nas conversas", () => SpeedNames.Length, () => GameSettings.DialogueSpeed, v => GameSettings.DialogueSpeed = v, i => SpeedNames[i]);
            Switch("large-text", "Texto maior nas conversas", () => GameSettings.LargeText, v => GameSettings.LargeText = v);
            Switch("clock", "Mostrar dia e hora", () => GameSettings.ShowClock, v => GameSettings.ShowClock = v);
            Switch("hints", "Mostrar dicas de tecla", () => GameSettings.ShowHints, v => GameSettings.ShowHints = v);
        }

        void ShowPlay()
        {
            Switch("shake", "Tremor da câmera", () => GameSettings.CameraShake, v => GameSettings.CameraShake = v);
            Switch("scenes", "Cenas de abertura e de chegada", () => GameSettings.Scenes, v => GameSettings.Scenes = v);
            Switch("animations", "Animar plantar e regar", () => GameSettings.ActionAnimations, v => GameSettings.ActionAnimations = v);
        }

        void ShowKeys()
        {
            foreach (var (command, name, mouse) in Commands)
            {
                var button = Row("key-" + command, mouse == null ? name : $"{name}, ou {mouse}", out var value);
                button.AddToClassList("tight");
                button.clicked += () => StartListening(command, button, value);
                refresh += () => value.text = waiting == command ? "aperte uma tecla" : KeyMap.NameOf(command);
            }
            var reset = new Button { name = "option-keys-reset", text = "Voltar às teclas de fábrica" };
            reset.AddToClassList("wood-button");
            reset.AddToClassList("option-reset");
            reset.clicked += () =>
            {
                KeyMap.Reset();
                refresh();
            };
            page.Add(reset);
            note.text = "Fixas: W A S D anda, Shift corre, E interage, Esc pausa.";
        }

        // ---------------------------------------------------------------- linhas
        Button Row(string id, string label, out Label value)
        {
            var row = new Button { name = "option-" + id };
            row.AddToClassList("option-row");
            row.Add(new Label(label) { pickingMode = PickingMode.Ignore });
            value = new Label { name = "value", pickingMode = PickingMode.Ignore };
            value.AddToClassList("option-value");
            row.Add(value);
            page.Add(row);
            return row;
        }

        void Switch(string id, string label, Func<bool> read, Action<bool> write)
        {
            var row = Row(id, label, out var value);
            row.clicked += () =>
            {
                bool next = !read();
                write(next);
                refresh();
                Show(next); // a troca de tela cheia só termina no quadro seguinte
            };
            refresh += () => Show(read());

            void Show(bool on)
            {
                value.text = on ? "sim" : "não";
                value.EnableInClassList("off", !on);
            }
        }

        /// <summary>Uma lista que dá a volta. Clicar avança; as setas do teclado vão para os dois lados.</summary>
        void Choose(string id, string label, Func<int> count, Func<int> read, Action<int> write, Func<int, string> name)
        {
            var row = Row(id, label, out var value);
            void Step(int way)
            {
                // fora da lista, como em "Personalizado", recomeça do primeiro
                int now = read();
                write(now >= count() ? 0 : (now + way + count()) % count());
                refresh();
            }
            row.clicked += () => Step(1);
            row.RegisterCallback<NavigationMoveEvent>(e =>
            {
                if (e.direction is not (NavigationMoveEvent.Direction.Left or NavigationMoveEvent.Direction.Right)) return;
                Step(e.direction == NavigationMoveEvent.Direction.Left ? -1 : 1);
                e.StopPropagation();
                row.focusController.IgnoreEvent(e);
            });
            refresh += () => value.text = $"< {name(read())} >";
        }

        /// <param name="sample">O que tocar para o jogador ouvir o volume novo.</param>
        void Slide(string id, string label, Func<float> read, Action<float> write, Sfx sample = Sfx.None)
        {
            var row = new VisualElement();
            row.AddToClassList("option-slide");
            row.Add(new Label(label));
            var slider = new SliderInt(0, 100) { name = "option-" + id, value = Mathf.RoundToInt(read() * 100f), pageSize = 0 };
            var value = new Label { name = "value" };
            value.AddToClassList("option-value");
            row.Add(slider);
            row.Add(value);
            page.Add(row);
            float lastSample = 0f;
            slider.RegisterValueChangedCallback(e =>
            {
                write(e.newValue / 100f);
                value.text = Percent(e.newValue);
                if (sample == Sfx.None || Time.unscaledTime - lastSample < 0.18f) return;
                lastSample = Time.unscaledTime;
                SoundPlayer.Play(sample);
            });
            value.text = Percent(slider.value);
        }

        static string Percent(int value) => value == 0 ? "mudo" : value + "%";

        // ---------------------------------------------------------------- troca de tecla
        void StartListening(Command command, Button button, Label value)
        {
            StopListening();
            waiting = command;
            waitingButton = button;
            listenFrom = Time.frameCount;
            button.AddToClassList("listening");
            refresh();
        }

        void StopListening()
        {
            if (waiting == null) return;
            waiting = null;
            waitingButton?.RemoveFromClassList("listening");
            // o Esc que desistiu da troca não pode fechar a tela no mesmo quadro
            listenFrom = Time.frameCount;
        }

        void Listen()
        {
            // o Enter ou clique que abriu a troca não conta como a tecla nova
            if (waiting == null || Time.frameCount <= listenFrom + 1 || Keyboard.current == null) return;
            var pressed = Keyboard.current.allKeys.FirstOrDefault(k => k != null && k.wasPressedThisFrame);
            if (pressed == null) return;
            var command = waiting.Value;
            StopListening();
            if (pressed.keyCode != Key.Escape && !KeyMap.Assign(command, pressed.keyCode)) note.text = "Essa tecla já tem um uso fixo. Escolha outra.";
            refresh();
        }
    }
}
