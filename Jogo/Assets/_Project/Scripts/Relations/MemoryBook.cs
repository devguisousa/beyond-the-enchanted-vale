using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Relations
{
    /// <summary>Lê Lembrancas.txt: o que se viveu com cada pessoa. Uma lembrança aparece quando a marca dela existe na história.</summary>
    public sealed class MemoryBook
    {
        public sealed class Memory
        {
            public string Mark, Icon, Text;
        }

        public sealed class Person
        {
            public string Id;
            public readonly List<Memory> Memories = new();

            public IEnumerable<Memory> Lived(Func<string, bool> has) => Memories.Where(m => has(m.Mark));
        }

        public readonly List<Person> People = new();

        public int CountLived(Func<string, bool> has) => People.Sum(p => p.Lived(has).Count());

        public static MemoryBook Parse(string text)
        {
            var book = new MemoryBook();
            int number = 0;
            foreach (var raw in text.Split('\n'))
            {
                number++;
                var line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                if (line[0] == '[')
                {
                    int close = line.IndexOf(']');
                    if (close < 0 || line.Length <= close + 2) throw Wrong(number, "uma pessoa é [apelido] NomeDoArquivo");
                    book.People.Add(new Person { Id = line[(close + 1)..].Trim() });
                    continue;
                }
                var parts = line.Split('|', 3); // {o|a} no texto também usa a barra
                if (parts.Length != 3 || book.People.Count == 0) throw Wrong(number, "uma lembrança é marca | desenho | texto, embaixo de uma pessoa");
                book.People[^1].Memories.Add(new Memory { Mark = parts[0].Trim(), Icon = parts[1].Trim(), Text = parts[2].Trim() });
            }
            return book;
        }

        static FormatException Wrong(int line, string why) => new($"Lembrancas.txt, linha {line}: {why}");
    }
}
