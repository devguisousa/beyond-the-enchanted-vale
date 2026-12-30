using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using EnchantedVale.Sound;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>
    /// Quem o herói conhece, com uma palavra para a relação. A ficha de cada pessoa conta do que ela gosta e o que já
    /// viveram juntos. Sem número nem barra.
    /// </summary>
    public sealed class PeoplePage
    {
        readonly ScrollView list;
        readonly VisualElement card;
        readonly IReadOnlyList<DialogueData> people;
        readonly MemoryArt art;
        readonly MemoryBook book;
        string chosen;

        public PeoplePage(ScrollView list, VisualElement card, IReadOnlyList<DialogueData> people, MemoryArt art)
        {
            this.list = list;
            this.card = card;
            this.people = people;
            this.art = art;
            book = MemoryBook.Parse(art.Script);
        }

        /// <summary>Quantas lembranças já existem.</summary>
        public int CountOf(PlayerController player) => book.CountLived(player.Story.Has);

        public void Refresh(PlayerController player, int day)
        {
            var known = book.People.Where(p => player.Relations.Knows(p.Id)).ToList();
            // a primeira ficha já vem aberta: a página nunca começa vazia
            var shown = known.FirstOrDefault(p => p.Id == chosen) ?? known.FirstOrDefault();
            chosen = shown?.Id;
            var place = list.scrollOffset;
            list.Clear();
            foreach (var person in known) list.Add(RowOf(person.Id, player, day));
            list.scrollOffset = place;
            card.Clear();
            if (shown == null) Write("person-card-note", "Quem você conhecer aparece aqui.");
            else Show(shown, player, day);
        }

        VisualElement RowOf(string id, PlayerController player, int day)
        {
            var data = people.First(p => p.Id == id);
            var level = player.Relations.LevelOf(id);
            var row = new Button(() =>
            {
                chosen = id;
                SoundPlayer.Play(Sfx.Bag);
                Refresh(player, day);
            }) { name = "person-" + id };
            row.AddToClassList("person");
            row.EnableInClassList("chosen", id == chosen);
            row.Add(FaceOf(data));
            var name = new Label(data.SpeakerName) { pickingMode = PickingMode.Ignore };
            name.AddToClassList("person-name");
            row.Add(name);
            bool hurt = player.Relations.IsHurt(id);
            var word = new Label(hurt ? "Distante" : WordFor(level)) { pickingMode = PickingMode.Ignore };
            word.AddToClassList("person-level");
            word.EnableInClassList("hurt", hurt);
            word.EnableInClassList("friend", level == RelationLevel.Friend);
            word.EnableInClassList("close", level == RelationLevel.Close);
            row.Add(word);
            return row;
        }

        static VisualElement FaceOf(DialogueData data)
        {
            var face = new VisualElement { pickingMode = PickingMode.Ignore };
            face.AddToClassList("person-face");
            face.style.backgroundImage = new StyleBackground(data.Portrait);
            return face;
        }

        static string WordFor(RelationLevel level) => level switch
        {
            RelationLevel.Friend => "Amizade",
            RelationLevel.Close => "Muito próximos",
            _ => "Conhecidos"
        };

        void Show(MemoryBook.Person person, PlayerController player, int day)
        {
            var data = people.First(p => p.Id == person.Id);
            var head = new VisualElement();
            head.AddToClassList("person-card-head");
            head.Add(FaceOf(data));
            var title = new Label(data.SpeakerName);
            title.AddToClassList("person-card-title");
            head.Add(title);
            var marks = new VisualElement();
            marks.AddToClassList("person-marks");
            marks.Add(Mark("talk", player.Relations.TalkedOn(person.Id, day)));
            marks.Add(Mark("company", player.Relations.KeptCompanyOn(person.Id, day)));
            marks.Add(Mark("gift", !player.Relations.CanGift(person.Id, day)));
            head.Add(marks);
            card.Add(head);
            if (player.Relations.IsHurt(person.Id)) Write("person-card-hurt", "Eu magoei. Conversa não vai resolver. Ficar por perto, talvez, ou lembrar de uma coisa de que gosta.");
            var tastes = GiftReceiver.KnownTastes(player.Story, person.Id);
            Write("person-card-seam", tastes.Length > 0 ? "Gosta de " + string.Join(", ", tastes) + "." : "Ainda não sei do que gosta.");

            var memories = new ScrollView { name = "person-memories", horizontalScrollerVisibility = ScrollerVisibility.Hidden };
            foreach (var memory in person.Lived(player.Story.Has).Reverse())
            {
                var line = new VisualElement();
                line.AddToClassList("memory");
                var picture = new VisualElement();
                picture.AddToClassList("badge");
                picture.style.backgroundImage = new StyleBackground(art.Find("bordado_" + memory.Icon));
                line.Add(picture);
                var text = new Label(TextTokens.Fill(memory.Text, player.HeroName, player.Appearance.Feminine));
                text.AddToClassList("memory-text");
                line.Add(text);
                memories.Add(line);
            }
            if (memories.childCount == 0)
            {
                var empty = new Label("Ainda não vivemos nada de marcante.");
                empty.AddToClassList("person-card-note");
                memories.Add(empty);
            }
            card.Add(memories);
        }

        void Write(string style, string text)
        {
            var label = new Label(text);
            label.AddToClassList(style);
            card.Add(label);
        }

        static VisualElement Mark(string kind, bool done)
        {
            var mark = new VisualElement();
            mark.AddToClassList("mark");
            mark.AddToClassList(kind);
            mark.EnableInClassList("done", done);
            return mark;
        }
    }
}
