using System;
using System.Linq;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.Menu
{
    /// <summary>
    /// Os espaços de jogo salvo, usados para carregar, salvar e abrir lugar para um jogo novo.
    /// Cada um mostra o retrato do lugar, e nada é apagado nem trocado sem perguntar.
    /// </summary>
    public sealed class SavesPanel
    {
        readonly VisualElement root, list, ask;
        readonly Label title, question, note;
        readonly Button yes, no, back;
        readonly GameCatalog catalog;

        Action<SavedGame> load;
        Action<int> pick;
        Action closed, confirmed;
        readonly Pager pager;
        const int PerPage = 4;
        bool isSaving;
        int asked;

        public SavesPanel(VisualElement document, GameCatalog catalog)
        {
            this.catalog = catalog;
            root = document.Q("saves");
            list = root.Q("saves-list");
            ask = root.Q("saves-ask");
            title = root.Q<Label>("saves-title");
            question = root.Q<Label>("saves-question");
            note = root.Q<Label>("saves-note");
            yes = root.Q<Button>("saves-yes");
            no = root.Q<Button>("saves-no");
            back = root.Q<Button>("saves-back");
            yes.clicked += () => confirmed?.Invoke();
            no.clicked += () => ShowList(asked);
            back.clicked += Close;
            root.Add(pager = new Pager("saves-pager", page => ShowList(page * PerPage + 1)));
            root.style.display = DisplayStyle.None;
        }

        public bool IsOpen => root.style.display == DisplayStyle.Flex;

        public void OpenToLoad(Action<SavedGame> onLoad, Action onClosed)
        {
            load = onLoad;
            pick = null;
            Open("Carregar jogo", onClosed);
        }

        /// <param name="onPick">Recebe o espaço escolhido, já confirmado.</param>
        public void OpenToSave(Action<int> onPick, Action onClosed)
        {
            isSaving = true;
            pick = onPick;
            Open("Salvar em qual espaço?", onClosed);
        }

        /// <summary>Todos os espaços estão ocupados, e um jogo novo precisa de lugar.</summary>
        public void OpenToReplace(Action<int> onPick, Action onClosed)
        {
            isSaving = false;
            pick = onPick;
            Open("Qual jogo dá lugar ao novo?", onClosed);
        }

        void Open(string heading, Action onClosed)
        {
            title.text = heading;
            closed = onClosed;
            root.style.display = DisplayStyle.Flex;
            ShowList(pick != null && isSaving ? GameSession.Space : SaveFile.Latest()?.Space ?? 1);
        }

        public void Close()
        {
            ClearPictures();
            root.style.display = DisplayStyle.None;
            closed?.Invoke();
        }

        /// <summary>Esc: desiste da pergunta ou fecha a lista.</summary>
        public void StepBack()
        {
            if (ask.style.display == DisplayStyle.Flex) ShowList(asked);
            else Close();
        }

        /// <summary>Fica aberto, com um recado no rodapé.</summary>
        public void Warn(string message)
        {
            ShowList(asked);
            note.text = message;
        }

        // ---------------------------------------------------------------- lista
        void ShowList(int focus)
        {
            confirmed = null;
            note.text = string.Empty;
            ClearPictures();
            root.RemoveFromClassList("asking");
            title.style.display = list.style.display = back.style.display = DisplayStyle.Flex;
            ask.style.display = DisplayStyle.None;
            // quatro por página: o retrato de cada jogo precisa de tamanho para ser reconhecido
            int page = (Math.Clamp(focus, 1, SaveFile.Spaces) - 1) / PerPage;
            for (int space = page * PerPage + 1; space <= Math.Min((page + 1) * PerPage, SaveFile.Spaces); space++) list.Add(BuildSpace(space));
            pager.Show(page, (SaveFile.Spaces + PerPage - 1) / PerPage);
            var target = list.Q<Button>("space-" + focus);
            (target is { enabledSelf: true } ? target : back).Focus();
        }

        void ClearPictures()
        {
            foreach (var picture in list.Query(className: "space-picture").ToList())
                if (picture.userData is Texture2D texture) UnityEngine.Object.Destroy(texture);
            list.Clear();
        }

        VisualElement BuildSpace(int space)
        {
            var box = new VisualElement();
            box.AddToClassList("space");
            var open = new Button { name = "space-" + space };
            open.AddToClassList("space-open");
            box.Add(open);

            var saved = SaveFile.In(space);
            if (saved.Count == 0)
            {
                bool broken = SaveFile.IsTaken(space);
                open.text = broken ? "Não foi possível ler este jogo" : $"Espaço {space}, vazio";
                open.SetEnabled(pick != null);
                open.clicked += () =>
                {
                    if (broken) Ask(space, "Este jogo não pôde ser lido. Usar o espaço mesmo assim?", "Usar", () => pick(space));
                    else pick(space);
                };
                if (broken) AddErase(box, space, "Apagar o jogo que não pôde ser lido?");
                return box;
            }

            var newest = saved[0];
            string who = GameSession.CleanName(newest.Data.heroName);
            box.Add(BuildPicture(newest));
            box.Add(BuildLines(newest, who));
            if (pick == null)
            {
                open.clicked += () => load(newest);
                if (saved.Count > 1) AddOlder(box, saved[1]);
            }
            else if (isSaving)
            {
                bool same = newest.Data.journey == GameSession.Journey;
                open.clicked += () => Ask(space, same ? $"Salvar por cima do dia {newest.Data.day}?" : $"Aqui está o jogo de {who}, no dia {newest.Data.day}. Ele será apagado. Salvar por cima?", "Salvar", () => pick(space));
            }
            else open.clicked += () => Ask(space, $"O jogo de {who} será apagado assim que o novo salvar pela primeira vez. Continuar?", "Continuar", () => pick(space));

            if (pick != null && isSaving && space == GameSession.Space && newest.Data.journey == GameSession.Journey) box.Add(Tag("space-here", "Este jogo"));
            if (pick == null) AddErase(box, space, $"Apagar o jogo de {who}, no dia {newest.Data.day}? Não dá para desfazer.");
            return box;
        }

        VisualElement BuildPicture(SavedGame saved)
        {
            var picture = new VisualElement { pickingMode = PickingMode.Ignore };
            picture.AddToClassList("space-picture");
            var bytes = SaveFile.ReadPicture(saved);
            var texture = new Texture2D(2, 2, TextureFormat.RGB24, false) { filterMode = FilterMode.Point };
            picture.userData = texture;
            if (bytes != null && texture.LoadImage(bytes)) picture.style.backgroundImage = new StyleBackground(texture);
            else
            {
                // salvo antes dos retratos: mostra quem é
                var face = new VisualElement { pickingMode = PickingMode.Ignore };
                face.AddToClassList("space-face");
                face.style.backgroundImage = new StyleBackground(catalog.Appearance(saved.Data.appearance).Picture);
                picture.Add(face);
            }
            return picture;
        }

        static VisualElement BuildLines(SavedGame saved, string who)
        {
            var data = saved.Data;
            var lines = new VisualElement { pickingMode = PickingMode.Ignore };
            lines.AddToClassList("space-lines");
            var name = new Label($"{who}, nível {Mathf.Max(1, data.level)}") { pickingMode = PickingMode.Ignore };
            name.AddToClassList("space-name");
            lines.Add(name);
            lines.Add(new Label(Join($"Dia {data.day}, {HourOf(data)}", Places.NameOf(data.place), PlayedText(data.playedSeconds))) { pickingMode = PickingMode.Ignore });
            lines.Add(new Label(Join(WhenText(saved.SavedAt, DateTime.Now), saved.IsAuto ? "automático" : "salvo por você", data.isStory ? string.Empty : "teste")) { pickingMode = PickingMode.Ignore });
            return lines;
        }

        void AddOlder(VisualElement box, SavedGame older)
        {
            var button = Small("space-older", $"space-{older.Space}-older", $"{(older.IsAuto ? "Automático" : "Salvo por você")}: dia {older.Data.day}, {HourOf(older.Data)}");
            button.clicked += () => load(older);
            box.Add(button);
        }

        void AddErase(VisualElement box, int space, string text)
        {
            var button = Small("space-erase", $"space-{space}-erase", "Apagar");
            button.clicked += () => Ask(space, text, "Apagar", () =>
            {
                if (SaveFile.Delete(space)) ShowList(space);
                else Warn("Não foi possível apagar.");
            });
            box.Add(button);
        }

        static Button Small(string style, string name, string text)
        {
            var button = new Button { name = name, text = text };
            button.AddToClassList("wood-button");
            button.AddToClassList("space-small");
            button.AddToClassList(style);
            return button;
        }

        static Label Tag(string style, string text)
        {
            var label = new Label(text) { pickingMode = PickingMode.Ignore };
            label.AddToClassList("wood-tag");
            label.AddToClassList(style);
            return label;
        }

        // ---------------------------------------------------------------- pergunta
        void Ask(int space, string text, string answer, Action onYes)
        {
            asked = space;
            confirmed = onYes;
            question.text = text;
            yes.text = answer;
            note.text = string.Empty;
            pager.style.display = DisplayStyle.None;
            root.AddToClassList("asking");
            title.style.display = list.style.display = back.style.display = DisplayStyle.None;
            ask.style.display = DisplayStyle.Flex;
            // apagar começa no "Não": um Enter distraído não custa um jogo
            (answer == "Apagar" ? no : yes).Focus();
        }

        // ---------------------------------------------------------------- textos
        static string Join(params string[] parts) => string.Join(" · ", parts.Where(p => !string.IsNullOrEmpty(p)));

        static string HourOf(SaveData data)
        {
            var clock = new GameClock(GameClock.MorningHour) { ElapsedMinutes = data.elapsedMinutes };
            int minutes = (int)(clock.Hour * 6f) * 10;
            return $"{minutes / 60:00}:{minutes % 60:00}";
        }

        /// <summary>Vazio em jogos de antes de o tempo ser contado.</summary>
        public static string PlayedText(double seconds)
        {
            int minutes = (int)(seconds / 60);
            return minutes < 1 ? string.Empty : minutes < 60 ? $"{minutes} min" : $"{minutes / 60}h{minutes % 60:00}";
        }

        public static string WhenText(DateTime when, DateTime now) =>
            when.Date == now.Date ? $"hoje, {when:HH:mm}" : when.Date == now.Date.AddDays(-1) ? $"ontem, {when:HH:mm}" : when.ToString(when.Year == now.Year ? "dd/MM, HH:mm" : "dd/MM/yyyy", System.Globalization.CultureInfo.InvariantCulture);
    }
}
