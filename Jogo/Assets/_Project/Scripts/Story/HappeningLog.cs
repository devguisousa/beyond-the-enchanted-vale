using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Shop;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>
    /// Leva os acontecimentos do vilarejo adiante e espalha o efeito deles: preço das bancas e assunto das pessoas.
    /// Bichos, objetos e moradores reagem sozinhos, pelas marcas (`StoryProp` e `NpcController`). Só existe na história.
    /// </summary>
    public sealed class HappeningLog : MonoBehaviour
    {
        [SerializeField] TextAsset script;
        [SerializeField] PlayerController player;
        [SerializeField] GameTime time;

        // cada pessoa toca no assunto uma vez por dia. Depois, volta a falar da vida
        readonly HashSet<string> told = new();
        List<Happening> all;

        void Awake()
        {
            all = HappeningBook.Parse(script.text);
            enabled = GameSession.IsStory;
        }

        void Start()
        {
            time.DayStarted += Dawn;
            DialogueTrigger.News = NewsOf;
            ShopWindow.Rate = RateOf;
            ShopWindow.Greeting = GreetingOf;
        }

        void OnDestroy()
        {
            time.DayStarted -= Dawn;
            if (DialogueTrigger.News == NewsOf) DialogueTrigger.News = null;
            if (ShopWindow.Rate == RateOf) ShopWindow.Rate = null;
            if (ShopWindow.Greeting == GreetingOf) ShopWindow.Greeting = null;
        }

        void Dawn(int day)
        {
            told.Clear();
            foreach (var happening in all) happening.Dawn(day, player.Story);
        }

        IEnumerable<HappeningPhase> Now => all.Select(h => h.Now(player.Story.Has)).Where(p => p != null);

        int RateOf(ItemData item) => Now.Sum(p => p.Prices.TryGetValue(item.Id, out int percent) ? percent : 0);

        string GreetingOf(ShopData shop) => Now.Select(p => p.Greetings.TryGetValue(shop.name, out var text) ? text : null).FirstOrDefault(t => t != null);

        IReadOnlyList<string> NewsOf(string person)
        {
            var lines = told.Contains(person) ? null : Now.Select(p => p.Lines.TryGetValue(person, out var said) ? said : null).FirstOrDefault(l => l != null);
            if (lines != null) told.Add(person);
            return lines;
        }
    }
}
