using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>
    /// O que cada pessoa tem a dizer hoje, antes de falar da vida: que está magoada, que perdoou, o que aconteceu no
    /// vilarejo ou uma resposta sua que ela ainda lembra. Só existe na história.
    /// </summary>
    public sealed class TownTalk : MonoBehaviour
    {
        // enquanto a Lina não volta, ninguém puxa assunto pequeno
        const string LinaTaken = "LinaLevada", LinaBack = "LinaVolta";

        [SerializeField] TextAsset script;
        [SerializeField] PlayerController player;
        [SerializeField] GameTime time;
        [SerializeField] HappeningLog happenings;

        readonly HashSet<string> told = new();
        EchoBook book;

        StoryFlags Story => player.Story;

        void Awake()
        {
            book = EchoBook.Parse(script.text);
            enabled = GameSession.IsStory;
        }

        void Start()
        {
            time.DayStarted += Dawn;
            Story.Changed += Feel;
            DialogueTrigger.News = NewsOf;
            Feel();
        }

        void OnDestroy()
        {
            time.DayStarted -= Dawn;
            if (player != null) Story.Changed -= Feel;
            if (DialogueTrigger.News == NewsOf) DialogueTrigger.News = null;
        }

        void Dawn(int day)
        {
            told.Clear();
            foreach (var echo in book.Echoes.Where(e => Story.Has(e.Cause) && !Story.Has(e.RipeMark)).ToArray()) Story.Add(echo.RipeMark);
        }

        /// <summary>A mágoa vem na hora. O que a história já resolveu não dói mais.</summary>
        void Feel()
        {
            foreach (var wound in book.Wounds)
            {
                if (wound.IsOver(Story.Has)) player.Relations.Forgive(wound.Person);
                else if (Story.Has(wound.Cause) && !Story.Has(wound.FeltMark))
                {
                    player.Relations.Hurt(wound.Person);
                    Story.Add(wound.FeltMark);
                }
            }
        }

        IReadOnlyList<string> NewsOf(string person)
        {
            var wound = book.Wounds.FirstOrDefault(w => w.Person == person && Story.Has(w.FeltMark) && !Story.Has(w.ForgivenMark));
            if (wound != null)
            {
                if (player.Relations.IsHurt(person)) return wound.Cold;
                Story.Add(wound.ForgivenMark);
                told.Add(person);
                return wound.Forgiving;
            }
            if (happenings.NewsOf(person) is { } news) return news;
            if (told.Contains(person) || Story.Has(LinaTaken) && !Story.Has(LinaBack)) return null;
            var echo = book.Echoes.FirstOrDefault(e => e.Person == person && e.IsReady(Story.Has));
            if (echo == null) return null;
            Story.Add(echo.ToldMark);
            told.Add(person);
            return echo.Lines;
        }
    }
}
