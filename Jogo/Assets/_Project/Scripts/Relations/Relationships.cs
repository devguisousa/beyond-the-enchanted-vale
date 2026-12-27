using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Relations
{
    public enum RelationLevel { Stranger, Acquaintance, Friend, Close }

    [Serializable]
    public struct RelationRecord
    {
        public string person;
        public int points;
        public int lastTalkDay;
    }

    /// <summary>Quanto cada pessoa conhece o herói. Cresce com uma conversa por dia.</summary>
    public sealed class Relationships
    {
        public const int TalkPoints = 10;
        static readonly int[] Needed = { 0, 10, 60, 150 };

        readonly Dictionary<string, RelationRecord> people = new();

        public RelationLevel LevelOf(string person)
        {
            int points = people.TryGetValue(person, out var record) ? record.points : 0;
            for (int i = Needed.Length - 1; i > 0; i--) if (points >= Needed[i]) return (RelationLevel)i;
            return RelationLevel.Stranger;
        }

        /// <param name="limit">Até onde a relação pode ir neste ponto da história.</param>
        /// <returns>Se a relação subiu de nível.</returns>
        public bool Talk(string person, int day, RelationLevel limit = RelationLevel.Close)
        {
            people.TryGetValue(person, out var record);
            if (record.lastTalkDay == day) return false;
            var before = LevelOf(person);
            int ceiling = limit == RelationLevel.Close ? int.MaxValue : Needed[(int)limit + 1] - 1;
            people[person] = new RelationRecord { person = person, lastTalkDay = day, points = Math.Max(record.points, Math.Min(ceiling, record.points + TalkPoints)) };
            return LevelOf(person) > before;
        }

        /// <summary>Garante um nível mínimo, como o da família.</summary>
        public void Ensure(string person, RelationLevel level)
        {
            if (LevelOf(person) >= level) return;
            people.TryGetValue(person, out var record);
            record.person = person;
            record.points = Needed[(int)level];
            people[person] = record;
        }

        public RelationRecord[] ToArray() => people.Values.OrderBy(r => r.person, StringComparer.Ordinal).ToArray();

        public void Load(IEnumerable<RelationRecord> records)
        {
            people.Clear();
            foreach (var record in records) people[record.person] = record;
        }
    }
}
