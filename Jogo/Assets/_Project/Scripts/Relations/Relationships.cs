using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Relations
{
    public enum RelationLevel { Stranger, Acquaintance, Friend, Close }

    /// <summary>O que a pessoa achou do presente.</summary>
    public enum GiftTaste { Disliked, Neutral, Liked, Loved }

    [Serializable]
    public struct RelationRecord
    {
        public string person;
        public int points;
        public int lastTalkDay;
        public int lastGiftDay;
        public int giftWeek;
        public int giftsThisWeek;
    }

    /// <summary>
    /// Dez corações por pessoa. Conversar todo dia soma um pouco, e presentes somam mais,
    /// conforme o gosto. Quem fica sem conversa vai esfriando devagar.
    /// </summary>
    public sealed class Relationships
    {
        public const int MaxHearts = 10, PointsPerHeart = 250;
        public const int TalkPoints = 20, DailyDecay = 2, GiftsPerWeek = 2, DaysPerWeek = 7;
        const int FriendHearts = 4, CloseHearts = 8;

        readonly Dictionary<string, RelationRecord> people = new();

        public static int PointsFor(GiftTaste taste) => taste switch
        {
            GiftTaste.Loved => 80,
            GiftTaste.Liked => 45,
            GiftTaste.Neutral => 20,
            _ => -20
        };

        public bool Knows(string person) => people.ContainsKey(person);
        public int Hearts(string person) => people.TryGetValue(person, out var record) ? record.points / PointsPerHeart : 0;
        public bool TalkedOn(string person, int day) => people.TryGetValue(person, out var record) && record.lastTalkDay == day;
        public int GiftsLeft(string person, int day) =>
            GiftsPerWeek - (people.TryGetValue(person, out var record) && record.giftWeek == WeekOf(day) ? record.giftsThisWeek : 0);

        public RelationLevel LevelOf(string person)
        {
            if (!Knows(person)) return RelationLevel.Stranger;
            int hearts = Hearts(person);
            return hearts >= CloseHearts ? RelationLevel.Close : hearts >= FriendHearts ? RelationLevel.Friend : RelationLevel.Acquaintance;
        }

        /// <param name="limit">Até onde a relação pode ir neste ponto da história.</param>
        /// <returns>Se ganhou um coração.</returns>
        public bool Talk(string person, int day, RelationLevel limit = RelationLevel.Close)
        {
            var record = RecordOf(person);
            if (record.lastTalkDay == day) return false;
            record.lastTalkDay = day;
            return Change(record, TalkPoints, limit);
        }

        /// <summary>Um presente por dia, dois por semana, e só para quem já se conhece.</summary>
        public bool CanGift(string person, int day) =>
            people.TryGetValue(person, out var record) && record.lastGiftDay != day && GiftsLeft(person, day) > 0;

        /// <returns>Se ganhou um coração.</returns>
        public bool Gift(string person, int day, GiftTaste taste, RelationLevel limit = RelationLevel.Close)
        {
            if (!CanGift(person, day)) return false;
            var record = people[person];
            record.giftsThisWeek = record.giftWeek == WeekOf(day) ? record.giftsThisWeek + 1 : 1;
            record.giftWeek = WeekOf(day);
            record.lastGiftDay = day;
            return Change(record, PointsFor(taste), limit);
        }

        /// <summary>No começo do dia, quem não conversou ontem esfria um pouco.</summary>
        public void StartDay(int day)
        {
            foreach (var person in people.Keys.ToArray())
            {
                var record = people[person];
                if (record.lastTalkDay < day - 1 && record.points > 0) Change(record, -DailyDecay, RelationLevel.Close);
            }
        }

        /// <summary>Garante um nível mínimo, como o da família.</summary>
        public void Ensure(string person, RelationLevel level)
        {
            if (LevelOf(person) >= level) return;
            var record = RecordOf(person);
            int hearts = level == RelationLevel.Close ? CloseHearts : level == RelationLevel.Friend ? FriendHearts : 0;
            record.points = Math.Max(record.points, hearts * PointsPerHeart);
            people[person] = record;
        }

        public RelationRecord[] ToArray() => people.Values.OrderBy(r => r.person, StringComparer.Ordinal).ToArray();

        public void Load(IEnumerable<RelationRecord> records)
        {
            people.Clear();
            foreach (var record in records) people[record.person] = record;
        }

        /// <summary>Converte a escala antiga, em que 60 pontos eram um amigo e 150 alguém próximo.</summary>
        public static int PointsFromThreeLevels(int old) =>
            old >= 150 ? CloseHearts * PointsPerHeart : old >= 60 ? FriendHearts * PointsPerHeart + (old - 60) * 10 : old * 10;

        static int WeekOf(int day) => (day - 1) / DaysPerWeek + 1;
        RelationRecord RecordOf(string person) => people.TryGetValue(person, out var record) ? record : new RelationRecord { person = person };

        bool Change(RelationRecord record, int amount, RelationLevel limit)
        {
            int before = record.points / PointsPerHeart;
            int ceiling = limit switch
            {
                RelationLevel.Close => MaxHearts * PointsPerHeart,
                RelationLevel.Friend => CloseHearts * PointsPerHeart - 1,
                _ => FriendHearts * PointsPerHeart - 1
            };
            record.points = Math.Clamp(record.points + amount, 0, Math.Max(record.points, ceiling));
            people[record.person] = record;
            return record.points / PointsPerHeart > before;
        }
    }
}
