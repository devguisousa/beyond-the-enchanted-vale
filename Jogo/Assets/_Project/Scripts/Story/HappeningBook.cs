using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Saving;

namespace EnchantedVale.Story
{
    /// <summary>Um trecho de um acontecimento: quantos dias dura e o que fica diferente enquanto ele vale.</summary>
    public sealed class HappeningPhase
    {
        public string Name;
        public int Days;
        /// <summary>Quanto o preço de cada item sobe ou desce, em porcentagem.</summary>
        public readonly Dictionary<string, int> Prices = new();
        /// <summary>O que cada pessoa comenta. A chave é o nome do arquivo de falas dela.</summary>
        public readonly Dictionary<string, List<string>> Lines = new();
        /// <summary>Como cada banca recebe o freguês. A chave é o nome do arquivo da loja.</summary>
        public readonly Dictionary<string, string> Greetings = new();
    }

    /// <summary>
    /// Algo que acontece no vilarejo com ou sem o protagonista. Anda sozinho, um trecho depois do outro, a cada amanhecer.
    /// Tudo o que se sabe dele são marcas da história: por isso já vai para o jogo salvo, e cenas, missões e objetos podem usá-lo.
    /// </summary>
    public sealed class Happening
    {
        public string Id, Title;
        /// <summary>Dias entre as marcas do começo existirem e o primeiro trecho.</summary>
        public int Wait;
        public string[] Starts = Array.Empty<string>(), Ends = Array.Empty<string>();
        /// <summary>O que acontece se ninguém se mexer, e o que vem depois que alguém resolve.</summary>
        public readonly List<HappeningPhase> Phases = new(), After = new();

        string OverMark => $"Acontece:{Id}:passou";
        string DayPrefix => $"Dia:{Id}=";
        public string MarkOf(HappeningPhase phase) => $"Acontece:{Id}:{phase.Name}";

        bool CanStart(Func<string, bool> has) => Starts.All(n => n[0] == '!' ? !has(n[1..]) : has(n));
        bool HasStarted(Func<string, bool> has) => Phases.Any(p => has(MarkOf(p)));
        List<HappeningPhase> Chain(Func<string, bool> has) => Ends.Any(has) ? After : Phases;

        /// <summary>O trecho de agora, ou nulo: não começou, já passou, ou acabou de ser resolvido e o dia ainda não virou.</summary>
        public HappeningPhase Now(Func<string, bool> has) => has(OverMark) ? null : Chain(has).FindLast(p => has(MarkOf(p)));

        /// <summary>Um dia começou: espera, passa ao trecho seguinte ou termina.</summary>
        public void Dawn(int day, StoryFlags story)
        {
            if (story.Has(OverMark)) return;
            if (!HasStarted(story.Has))
            {
                if (!CanStart(story.Has)) return;
                int first = DayIn(story);
                if (first < 0) SetDay(story, first = day);
                if (day - first >= Wait) Enter(Phases[0], day, story);
                return;
            }
            var chain = Chain(story.Has);
            int now = chain.FindLastIndex(p => story.Has(MarkOf(p)));
            if (now >= 0 && day - DayIn(story) < chain[now].Days) return;
            if (now + 1 < chain.Count) Enter(chain[now + 1], day, story);
            else story.Add(OverMark);
        }

        void Enter(HappeningPhase phase, int day, StoryFlags story)
        {
            SetDay(story, day);
            story.Add(MarkOf(phase));
        }

        int DayIn(StoryFlags story) => story.ToArray().Where(f => f.StartsWith(DayPrefix, StringComparison.Ordinal)).Select(f => int.Parse(f[DayPrefix.Length..])).DefaultIfEmpty(-1).Max();

        void SetDay(StoryFlags story, int day)
        {
            foreach (var old in story.ToArray().Where(f => f.StartsWith(DayPrefix, StringComparison.Ordinal))) story.Remove(old);
            story.Add(DayPrefix + day);
        }
    }

    /// <summary>Lê Acontecimentos.txt. O formato está explicado no topo do arquivo.</summary>
    public static class HappeningBook
    {
        public static List<Happening> Parse(string text)
        {
            var all = new List<Happening>();
            Happening happening = null;
            HappeningPhase phase = null;
            int number = 0;
            foreach (var raw in text.Split('\n'))
            {
                number++;
                var line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                if (line[0] == '[')
                {
                    int close = line.IndexOf(']');
                    if (close < 0) throw Wrong(number, "falta fechar o colchete");
                    all.Add(happening = new Happening { Id = line[1..close], Title = line[(close + 1)..].Trim() });
                    phase = null;
                    continue;
                }
                if (happening == null) throw Wrong(number, "falta o [nome do acontecimento] antes");
                int space = line.IndexOf(' ');
                string word = space < 0 ? line : line[..space], rest = space < 0 ? string.Empty : line[(space + 1)..].Trim();
                switch (word)
                {
                    case "comeca": happening.Starts = List(rest); break;
                    case "espera": happening.Wait = Whole(rest, number); break;
                    case "acaba": happening.Ends = List(rest); break;
                    case "fase":
                    case "depois":
                        var words = rest.Split(' ');
                        if (words.Length != 2) throw Wrong(number, "um trecho é: fase nome dias");
                        phase = new HappeningPhase { Name = words[0], Days = Whole(words[1], number) };
                        if (happening.Phases.Concat(happening.After).Any(p => p.Name == phase.Name)) throw Wrong(number, phase.Name + " aparece duas vezes");
                        (word == "fase" ? happening.Phases : happening.After).Add(phase);
                        break;
                    case "preco":
                        var price = rest.Split(' ');
                        if (price.Length != 2) throw Wrong(number, "um preço é: preco item +20");
                        Phase().Prices[price[0]] = Whole(price[1], number);
                        break;
                    case "banca":
                        var (shop, greeting) = Said(rest, number);
                        Phase().Greetings[shop] = greeting;
                        break;
                    case "fala":
                        var (person, said) = Said(rest, number);
                        if (!Phase().Lines.TryGetValue(person, out var lines)) Phase().Lines[person] = lines = new List<string>();
                        lines.Add(said);
                        break;
                    default: throw Wrong(number, "não conheço " + word);
                }

                HappeningPhase Phase() => phase ?? throw Wrong(number, "falta a fase antes");
            }
            foreach (var h in all)
                if (h.Starts.Length == 0 || h.Phases.Count == 0 || h.Ends.Length == 0) throw new FormatException($"Acontecimentos.txt: [{h.Id}] precisa de comeca, acaba e pelo menos uma fase");
            return all;
        }

        static (string who, string text) Said(string rest, int number)
        {
            int colon = rest.IndexOf(':');
            return colon > 0 ? (rest[..colon].Trim(), rest[(colon + 1)..].Trim()) : throw Wrong(number, "falta dois-pontos depois do nome");
        }

        static string[] List(string text) => text.Split(',').Select(t => t.Trim()).Where(t => t.Length > 0).ToArray();
        static int Whole(string text, int line) => int.TryParse(text, System.Globalization.NumberStyles.AllowLeadingSign, System.Globalization.CultureInfo.InvariantCulture, out int value) ? value : throw Wrong(line, text + " não é número");
        static FormatException Wrong(int line, string why) => new($"Acontecimentos.txt, linha {line}: {why}");
    }
}
