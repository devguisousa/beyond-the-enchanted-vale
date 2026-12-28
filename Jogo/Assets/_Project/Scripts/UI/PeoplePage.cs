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
    /// A colcha de memórias: cada pessoa é um retalho, e o que foi vivido com ela vira bordado. A costura diz como anda a
    /// relação, sem número nem barra. Quem ainda não foi conhecido é só um risco de giz no pano.
    /// </summary>
    public sealed class PeoplePage
    {
        const int BadgesShown = 3;

        readonly VisualElement cloth, card;
        readonly IReadOnlyList<DialogueData> people;
        readonly QuiltArt art;
        readonly QuiltBook book;
        string chosen;

        public PeoplePage(VisualElement cloth, VisualElement card, IReadOnlyList<DialogueData> people, QuiltArt art)
        {
            this.cloth = cloth;
            this.card = card;
            this.people = people;
            this.art = art;
            book = QuiltBook.Parse(art.Script);
        }

        /// <summary>Quantos bordados a colcha tem agora.</summary>
        public int CountOf(PlayerController player) => book.CountLived(player.Story.Has);

        public void Refresh(PlayerController player, int day)
        {
            cloth.Clear();
            foreach (var patch in book.Patches) cloth.Add(PatchOf(patch, player, day));
            var shown = book.Patches.FirstOrDefault(p => p.Person == chosen);
            if (shown == null) Welcome();
            else Show(shown, player, day);
        }

        VisualElement PatchOf(QuiltBook.Patch patch, PlayerController player, int day)
        {
            bool known = player.Relations.Knows(patch.Person);
            var button = new Button(() =>
            {
                if (!known) return;
                chosen = patch.Person;
                SoundPlayer.Play(Sfx.Bag);
                Refresh(player, day);
            }) { name = "person-" + patch.Person, focusable = known };
            button.AddToClassList("patch");
            button.EnableInClassList("chosen", known && patch.Person == chosen);
            if (known) button.style.backgroundImage = new StyleBackground(art.Find("retalho_" + patch.Cloth));
            button.Add(Picture("patch-seam", "costura_" + SeamOf(known ? player.Relations.LevelOf(patch.Person) : RelationLevel.Stranger)));
            if (!known) return button;
            var badges = new VisualElement { pickingMode = PickingMode.Ignore };
            badges.AddToClassList("patch-badges");
            // os mais recentes, sem repetir desenho
            foreach (var icon in patch.Lived(player.Story.Has).Select(m => m.Icon).Reverse().Distinct().Take(BadgesShown)) badges.Add(Picture("badge", "bordado_" + icon));
            button.Add(badges);
            return button;
        }

        static string SeamOf(RelationLevel level) => level switch
        {
            RelationLevel.Stranger => "vazio",
            RelationLevel.Acquaintance => "alinhavo",
            RelationLevel.Friend => "firme",
            _ => "dourada"
        };

        static string WordsFor(RelationLevel level) => level switch
        {
            RelationLevel.Acquaintance => "Só alinhavado, por enquanto.",
            RelationLevel.Friend => "Costura firme. Não solta fácil.",
            _ => "Costurado com linha dourada."
        };

        void Welcome()
        {
            card.Clear();
            Write("quilt-title", "Colcha de memórias");
            Write("quilt-note", "Cada pessoa é um retalho. O que vocês viverem juntos vira bordado.");
        }

        void Show(QuiltBook.Patch patch, PlayerController player, int day)
        {
            card.Clear();
            var person = people.First(p => p.Id == patch.Person);
            var head = new VisualElement();
            head.AddToClassList("quilt-head");
            var face = new VisualElement();
            face.AddToClassList("person-face");
            face.style.backgroundImage = new StyleBackground(person.Portrait);
            head.Add(face);
            var title = new Label(person.SpeakerName);
            title.AddToClassList("quilt-title");
            head.Add(title);
            var marks = new VisualElement();
            marks.AddToClassList("person-marks");
            marks.Add(Mark("talk", player.Relations.TalkedOn(person.Id, day)));
            marks.Add(Mark("company", player.Relations.KeptCompanyOn(person.Id, day)));
            marks.Add(Mark("gift", !player.Relations.CanGift(person.Id, day)));
            head.Add(marks);
            card.Add(head);
            Write("quilt-seam", WordsFor(player.Relations.LevelOf(person.Id)));

            var memories = new ScrollView { name = "quilt-memories", horizontalScrollerVisibility = ScrollerVisibility.Hidden };
            foreach (var memory in patch.Lived(player.Story.Has).Reverse())
            {
                var line = new VisualElement();
                line.AddToClassList("memory");
                line.Add(Picture("badge", "bordado_" + memory.Icon));
                var text = new Label(TextTokens.Fill(memory.Text, player.HeroName, player.Appearance.Feminine));
                text.AddToClassList("memory-text");
                line.Add(text);
                memories.Add(line);
            }
            if (memories.childCount == 0)
            {
                var empty = new Label("Nenhum bordado ainda.");
                empty.AddToClassList("quilt-note");
                memories.Add(empty);
            }
            card.Add(memories);
        }

        VisualElement Picture(string style, string piece)
        {
            var picture = new VisualElement { pickingMode = PickingMode.Ignore };
            picture.AddToClassList(style);
            picture.style.backgroundImage = new StyleBackground(art.Find(piece));
            return picture;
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
