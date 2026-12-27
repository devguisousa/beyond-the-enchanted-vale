using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Saving
{
    /// <summary>O que já aconteceu na história: conversas tidas, textos lidos.</summary>
    public sealed class StoryFlags
    {
        readonly HashSet<string> flags = new();

        public bool Has(string id) => flags.Contains(id);
        public void Add(string id) => flags.Add(id);
        public string[] ToArray() => flags.OrderBy(f => f, System.StringComparer.Ordinal).ToArray();

        public void Load(IEnumerable<string> ids)
        {
            flags.Clear();
            foreach (var id in ids) flags.Add(id);
        }
    }
}
