using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Story
{
    /// <summary>Algo que alguém ainda lembra de uma resposta do protagonista, e comenta dias depois, uma vez só.</summary>
    public sealed class Echo
    {
        public string Person, Id;
        /// <summary>A marca que o provoca, e as outras que precisam existir ou, com !, não existir.</summary>
        public string Cause;
        public string[] Needs = Array.Empty<string>(), Lines = Array.Empty<string>();
        /// <summary>Já passou uma noite desde a resposta: a pessoa teve tempo de pensar.</summary>
        public string RipeMark => "Lembra:" + Id;
        public string ToldMark => "Eco:" + Id;
        public bool IsReady(Func<string, bool> has) => has(RipeMark) && !has(ToldMark) && Needs.All(n => n[0] == '!' ? !has(n[1..]) : has(n));
    }

    /// <summary>Uma resposta que feriu alguém. A pessoa esfria até sentir que ainda importa, ou até a história resolver.</summary>
    public sealed class Wound
    {
        public string Person, Id, Cause;
        /// <summary>A história resolve sozinha quando esta marca existe. Vazia: só o protagonista resolve.</summary>
        public string Until = string.Empty;
        public string[] Cold = Array.Empty<string>(), Forgiving = Array.Empty<string>();
        public string FeltMark => "Magoou:" + Id;
        public string ForgivenMark => "Perdoou:" + Id;
        public bool IsOver(Func<string, bool> has) => Until.Length > 0 && has(Until);
    }

    /// <summary>Lê Ecos.txt. O formato está explicado no topo do arquivo.</summary>
    public sealed class EchoBook
    {
        const string AnswerPrefix = "Escolha:";

        public readonly List<Echo> Echoes = new();
        public readonly List<Wound> Wounds = new();

        public static EchoBook Parse(string text)
        {
            var book = new EchoBook();
            string person = null;
            Wound wound = null;
            int number = 0;
            foreach (var raw in text.Split('\n'))
            {
                number++;
                var line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                if (line[0] == '[')
                {
                    person = line[(line.IndexOf(']') + 1)..].Trim();
                    if (person.Length == 0) throw Wrong(number, "falta o nome do arquivo de falas depois do colchete");
                    wound = null;
                    continue;
                }
                if (person == null) throw Wrong(number, "falta a [pessoa] antes");
                var words = line.Split(' ', 2);
                switch (words[0])
                {
                    case "magoa":
                        var parts = words[1].Split(" ate ");
                        book.Wounds.Add(wound = new Wound { Person = person, Id = parts[0].Trim(), Cause = MarkOf(parts[0].Trim()), Until = parts.Length > 1 ? parts[1].Trim() : string.Empty });
                        break;
                    case "fria": (wound ?? throw Wrong(number, "falta a magoa antes")).Cold = Said(words[1]); break;
                    case "perdao": (wound ?? throw Wrong(number, "falta a magoa antes")).Forgiving = Said(words[1]); break;
                    default:
                        int bar = line.IndexOf('|');
                        if (bar < 0) throw Wrong(number, "um eco é: escolha=resposta | fala");
                        var head = line[..bar].Split(' ', StringSplitOptions.RemoveEmptyEntries);
                        // a mesma resposta pode ficar com duas pessoas
                        book.Echoes.Add(new Echo { Person = person, Id = $"{person}:{head[0]}", Cause = MarkOf(head[0]), Needs = head[1..], Lines = Said(line[(bar + 1)..]) });
                        break;
                }
            }
            foreach (var w in book.Wounds)
                if (w.Cold.Length == 0 || w.Forgiving.Length == 0) throw new FormatException($"Ecos.txt: a mágoa {w.Id} precisa de fria e perdao");
            if (book.Echoes.GroupBy(e => e.Id).FirstOrDefault(g => g.Count() > 1) is { } twice) throw new FormatException($"Ecos.txt: {twice.Key} aparece duas vezes");
            return book;
        }

        /// <summary>chave=resposta é uma escolha. O resto é uma marca qualquer da história.</summary>
        static string MarkOf(string cause) => cause.Contains('=') ? AnswerPrefix + cause : cause;

        static string[] Said(string text) => text.Split('|').Select(t => t.Trim()).Where(t => t.Length > 0).ToArray();
        static FormatException Wrong(int line, string why) => new($"Ecos.txt, linha {line}: {why}");
    }
}
