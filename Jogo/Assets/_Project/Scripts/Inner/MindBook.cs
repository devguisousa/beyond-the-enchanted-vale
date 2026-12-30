using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Inner
{
    /// <summary>Algo da história que pesa em um sentimento, desde uma marca até outra.</summary>
    public sealed class Burden
    {
        public Feeling Feeling;
        public float Weight;
        public string From, Until = string.Empty;
        public bool Weighs(Func<string, bool> has) => has(From) && (Until.Length == 0 || !has(Until));
    }

    /// <summary>Uma frase curta que passa pela cabeça dele.</summary>
    public sealed class Thought
    {
        /// <summary>Nulo: só vem quando ele está em paz.</summary>
        public Feeling? Feeling;
        /// <summary>A voz que mente. Quem a reconhece percebe: ela diz "você", e ele pensa "eu".</summary>
        public bool Lies;
        /// <summary>Vazios: em qualquer lugar, e sem conversar com ninguém.</summary>
        public string Place = string.Empty, With = string.Empty;
        public bool? AtNight;
        public string[] Needs = Array.Empty<string>();
        public string Text;
        /// <summary>Tirado do texto: a frase que muda é uma frase nova.</summary>
        public int Id;

        /// <summary>Quanto mais ela depende do que se viveu, mais ela importa.</summary>
        public int Closeness => Needs.Count(n => n[0] != '!') * 2 + (Place.Length > 0 ? 1 : 0) + (AtNight != null ? 1 : 0);

        public bool Fits(string place, string with, bool night, Func<string, bool> has) =>
            With == with && (Place.Length == 0 || Place == place) && (AtNight == null || AtNight == night) && Needs.All(n => n[0] == '!' ? !has(n[1..]) : has(n));
    }

    /// <summary>Lê Mente.txt. O formato está explicado no topo do arquivo.</summary>
    public sealed class MindBook
    {
        const string PlaceKey = "lugar:", WithKey = "com:", Lie = "mente", Calm = "calma";

        public readonly List<Burden> Burdens = new();
        public readonly List<Thought> Thoughts = new();

        public float WeightOf(Feeling feeling, Func<string, bool> has) => Burdens.Where(b => b.Feeling == feeling && b.Weighs(has)).Sum(b => b.Weight);

        /// <summary>
        /// O pensamento de agora, ou nulo. A mentira só vem quando o sentimento já é forte, e nunca duas seguidas havendo outra coisa a pensar.
        /// </summary>
        public Thought Next(MindState mind, string place, string with, bool night, bool allowLies, bool lied, Func<string, bool> has)
        {
            var strongest = mind.Strongest;
            return Thoughts.Where(t => t.Feeling == strongest && (!t.Lies || allowLies && mind.LevelOf(strongest.Value) >= MindState.Troubled) && !mind.HasThought(t.Id) && t.Fits(place, with, night, has))
                .OrderBy(t => t.Lies == lied).ThenByDescending(t => t.Closeness).FirstOrDefault();
        }

        public static MindBook Parse(string text)
        {
            var book = new MindBook();
            string part = null;
            int number = 0;
            foreach (var raw in text.Split('\n'))
            {
                number++;
                var line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                if (line[0] == '[') part = line;
                else if (part == "[pesos]") book.Burdens.Add(BurdenIn(line, number));
                else if (part == "[pensamentos]") book.Thoughts.Add(ThoughtIn(line, number));
                else throw Wrong(number, "falta [pesos] ou [pensamentos] antes");
            }
            if (book.Thoughts.GroupBy(t => t.Id).FirstOrDefault(g => g.Count() > 1) is { } twice) throw new FormatException($"Mente.txt: \"{twice.First().Text}\" aparece duas vezes");
            return book;
        }

        static Burden BurdenIn(string line, int number)
        {
            var words = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            if (words.Length is not (3 or 5) || words.Length == 5 && words[3] != "ate" || !int.TryParse(words[1], out int weight)) throw Wrong(number, "um peso é: sentimento número Marca ate Marca");
            return new Burden { Feeling = FeelingOf(words[0], number), Weight = weight, From = words[2], Until = words.Length == 5 ? words[4] : string.Empty };
        }

        static Thought ThoughtIn(string line, int number)
        {
            int bar = line.IndexOf('|');
            if (bar < 0) throw Wrong(number, "um pensamento é: sentimento condições | frase");
            var words = new Queue<string>(line[..bar].Split(' ', StringSplitOptions.RemoveEmptyEntries));
            var thought = new Thought { Text = line[(bar + 1)..].Trim() };
            if (thought.Text.Length == 0 || words.Count == 0) throw Wrong(number, "falta o sentimento ou a frase");
            if (thought.Lies = words.Peek() == Lie) words.Dequeue();
            if (words.Count == 0) throw Wrong(number, "falta o sentimento depois de mente");
            var feeling = words.Dequeue();
            if (feeling != Calm) thought.Feeling = FeelingOf(feeling, number);
            else if (thought.Lies) throw Wrong(number, "em paz, nada mente");
            var needs = new List<string>();
            foreach (var word in words)
            {
                if (word.StartsWith(PlaceKey)) thought.Place = word[PlaceKey.Length..];
                else if (word.StartsWith(WithKey)) thought.With = word[WithKey.Length..];
                else if (word is "dia" or "noite") thought.AtNight = word == "noite";
                else needs.Add(word);
            }
            thought.Needs = needs.ToArray();
            thought.Id = Fingerprint(thought.Text);
            return thought;
        }

        static Feeling FeelingOf(string word, int number) => word switch
        {
            "medo" => Feeling.Fear, "culpa" => Feeling.Guilt, "solidao" => Feeling.Loneliness, _ => throw Wrong(number, $"não conheço o sentimento {word}")
        };

        /// <summary>O mesmo número em qualquer computador: o do próprio C# muda a cada vez que o jogo abre.</summary>
        static int Fingerprint(string text)
        {
            unchecked
            {
                uint hash = 2166136261;
                foreach (char letter in text) hash = (hash ^ letter) * 16777619;
                return (int)hash;
            }
        }

        static FormatException Wrong(int line, string why) => new($"Mente.txt, linha {line}: {why}");
    }
}
