using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.Story;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>
    /// Página do diário: o que o protagonista acha que precisa fazer, com as palavras dele. Em ordem: a história, o resto,
    /// o que ficou para depois e o que já acabou. Sempre responde o que fazer agora.
    /// </summary>
    public sealed class DiaryPage
    {
        readonly ScrollView list;

        public DiaryPage(ScrollView list) => this.list = list;

        public void Refresh(QuestLog log, PlayerController player)
        {
            list.Clear();
            list.scrollOffset = default;
            if (log == null || !log.enabled)
            {
                Write(list, "quest-note", "Nada escrito ainda.");
                return;
            }
            var pages = log.Pages().ToArray();
            string next = log.NextStep();
            var main = pages.Where(p => p.goal != null && !p.quest.IsSide).ToArray();
            var side = pages.Where(p => p.goal != null && p.quest.IsSide).ToArray();
            var postponed = log.Postponed.ToArray();
            var over = pages.Where(p => p.goal == null).ToArray();
            if (main.Length > 0 || next != null) Write(list, "quest-group", "Agora");
            if (next != null) Write(list, "quest-goal", next);
            foreach (var page in main) Entry(page);
            if (side.Length > 0) Write(list, "quest-group", "Quando der");
            foreach (var page in side) Entry(page);
            if (postponed.Length > 0) Write(list, "quest-group", "Deixadas para depois");
            foreach (var quest in postponed)
            {
                var entry = new VisualElement { name = "later-" + quest.Id };
                entry.AddToClassList("quest");
                Write(entry, "quest-title", quest.Title);
                Write(entry, "quest-note", quest.Asker);
                list.Add(entry);
            }
            if (over.Length > 0) Write(list, "quest-group", "Já foi");
            foreach (var page in over) Entry(page);
            if (list.childCount == 0) Write(list, "quest-note", "Nada escrito ainda.");

            void Entry((Quest quest, string goal, string[] notes) page)
            {
                var (quest, goal, notes) = page;
                var entry = new VisualElement { name = "quest-" + quest.Id };
                entry.AddToClassList("quest");
                entry.EnableInClassList("over", goal == null);
                Write(entry, "quest-title", quest.Title);
                if (goal != null) Write(entry, "quest-goal", goal);
                var asking = log.Asking(quest);
                if (asking != null) Ask(entry, log, player, asking);
                // o mais recente primeiro
                for (int i = notes.Length - 1; i >= 0; i--) Write(entry, "quest-note", TextTokens.Fill(notes[i], player.HeroName, player.Appearance.Feminine));
                list.Add(entry);
            }
        }

        /// <summary>A pergunta fica no papel até o jogador escrever a resposta.</summary>
        void Ask(VisualElement entry, QuestLog log, PlayerController player, QuestStep step)
        {
            for (int i = 0; i < step.Options.Count; i++)
            {
                var (text, id) = step.Options[i];
                var button = new Button(() =>
                {
                    log.Answer(step, id);
                    SoundPlayer.Play(Sfx.Page);
                    Refresh(log, player);
                }) { name = "believe-" + (i + 1), text = "\u2022 " + text };
                button.AddToClassList("quest-answer");
                entry.Add(button);
            }
        }

        static void Write(VisualElement parent, string style, string text)
        {
            var label = new Label(text);
            label.AddToClassList(style);
            parent.Add(label);
        }
    }
}
