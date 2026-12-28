using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Saving
{
    /// <summary>O que já aconteceu na história: conversas tidas, textos lidos.</summary>
    public sealed class StoryFlags
    {
        readonly HashSet<string> flags = new();

        public bool Has(string id) => flags.Contains(id);
        /// <summary>Algo novo aconteceu. Carregar um jogo não avisa.</summary>
        public event Action Changed;

        public void Add(string id)
        {
            if (flags.Add(id)) Changed?.Invoke();
        }
        public string[] ToArray() => flags.OrderBy(f => f, StringComparer.Ordinal).ToArray();

        public void Load(IEnumerable<string> ids)
        {
            flags.Clear();
            foreach (var id in ids) flags.Add(id);
        }
    }
}
