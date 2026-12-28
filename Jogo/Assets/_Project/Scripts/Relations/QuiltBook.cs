using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Relations
{
    /// <summary>Lê Colcha.txt: o retalho de cada pessoa e as lembranças que viram bordado quando uma marca da história existe.</summary>
    public sealed class QuiltBook
    {
        public sealed class Memory
        {
            public string Mark, Icon, Text;
        }

        public sealed class Patch
        {
            public string Cloth, Person;
            public readonly List<Memory> Memories = new();

            public IEnumerable<Memory> Lived(Func<string, bool> has) => Memories.Where(m => has(m.Mark));
        }

        public readonly List<Patch> Patches = new();

        public int CountLived(Func<string, bool> has) => Patches.Sum(p => p.Lived(has).Count());

        public static QuiltBook Parse(string text)
        {
            var book = new QuiltBook();
            int number = 0;
            foreach (var raw in text.Split('\n'))
            {
                number++;
                var line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                if (line[0] == '[')
                {
                    int close = line.IndexOf(']');
                    if (close < 0 || line.Length <= close + 2) throw Wrong(number, "um retalho é [tecido] Pessoa");
                    book.Patches.Add(new Patch { Cloth = line[1..close], Person = line[(close + 1)..].Trim() });
                    continue;
                }
                var parts = line.Split('|', 3); // {o|a} no texto também usa a barra
                if (parts.Length != 3 || book.Patches.Count == 0) throw Wrong(number, "uma lembrança é marca | bordado | texto, embaixo de um retalho");
                book.Patches[^1].Memories.Add(new Memory { Mark = parts[0].Trim(), Icon = parts[1].Trim(), Text = parts[2].Trim() });
            }
            return book;
        }

        static FormatException Wrong(int line, string why) => new($"Colcha.txt, linha {line}: {why}");
    }
}
