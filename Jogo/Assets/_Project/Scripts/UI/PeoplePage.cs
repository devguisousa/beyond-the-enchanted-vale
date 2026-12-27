using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Página do caderno com as pessoas conhecidas: corações, conversa, companhia e presente.</summary>
    public sealed class PeoplePage
    {
        readonly ScrollView list;
        readonly IReadOnlyList<DialogueData> people;

        public PeoplePage(ScrollView list, IReadOnlyList<DialogueData> people)
        {
            this.list = list;
            this.people = people;
        }

        public void Refresh(PlayerController player, int day)
        {
            list.Clear();
            var known = people.Where(p => player.Relations.Knows(p.Id)).OrderByDescending(p => player.Relations.Hearts(p.Id)).ToArray();
            foreach (var person in known) list.Add(Entry(person, player.Relations, day));
            int unknown = people.Count - known.Length;
            if (unknown > 0)
            {
                var note = new Label(unknown == 1 ? "Falta conhecer uma pessoa." : "Ainda há gente para conhecer.");
                note.AddToClassList("people-note");
                list.Add(note);
            }
        }

        static VisualElement Entry(DialogueData person, Relationships relations, int day)
        {
            var entry = new VisualElement { name = "person-" + person.Id };
            entry.AddToClassList("person");
            var face = new VisualElement();
            face.AddToClassList("person-face");
            face.style.backgroundImage = new StyleBackground(person.Portrait);
            entry.Add(face);

            var text = new VisualElement();
            text.AddToClassList("person-text");
            var name = new Label(person.SpeakerName);
            name.AddToClassList("person-name");
            text.Add(name);
            var hearts = new HeartRow();
            hearts.Show(relations.Hearts(person.Id));
            text.Add(hearts);
            entry.Add(text);

            var marks = new VisualElement();
            marks.AddToClassList("person-marks");
            marks.Add(Mark("talk", relations.TalkedOn(person.Id, day)));
            marks.Add(Mark("company", relations.KeptCompanyOn(person.Id, day)));
            marks.Add(Mark("gift", !relations.CanGift(person.Id, day)));
            entry.Add(marks);
            return entry;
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
