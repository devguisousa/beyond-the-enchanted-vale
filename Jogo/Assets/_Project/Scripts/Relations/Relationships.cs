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
        /// <summary>Confiança acumulada.</summary>
        public int points;
        public int lastTalkDay;
        public int lastCompanyDay;
        public int lastGiftDay;
        public int lastGestureDay;
        public string lastGift;
        /// <summary>Gostou de um presente e ainda vai retribuir.</summary>
        public bool owes;
        /// <summary>Algo que o protagonista disse ou fez feriu a pessoa.</summary>
        public bool hurt;
        /// <summary>Quanto cuidado ela já recebeu desde então.</summary>
        public int mending;
    }

    /// <summary>
    /// Confiança das pessoas do vale, em dez corações. Cresce com conversa, companhia e presentes,
    /// e cada coração pede mais que o anterior. Ninguém perde confiança só porque o herói sumiu.
    /// </summary>
    public sealed class Relationships
    {
        public const int MaxHearts = 10;
        public const int TalkTrust = 2, CompanyTrust = 3, DaysBetweenGifts = 3;
        const int FriendHearts = 4, CloseHearts = 8;
        /// <summary>Cuidado que desfaz uma mágoa: um presente que a pessoa adora, um de que gosta e um dia de companhia, ou três dias por perto.</summary>
        public const int CareToMend = 3;

        readonly Dictionary<string, RelationRecord> people = new();

        /// <summary>Confiança necessária para ter tantos corações: 10, 22, 36, 52... até 190.</summary>
        public static int TrustFor(int hearts) => hearts * hearts + 9 * hearts;

        public static int TrustFor(GiftTaste taste) => taste switch
        {
            GiftTaste.Loved => 6,
            GiftTaste.Liked => 4,
            GiftTaste.Neutral => 2,
            _ => 0
        };

        public bool Knows(string person) => people.ContainsKey(person);
        public int Hearts(string person) => people.TryGetValue(person, out var record) ? HeartsFor(record.points) : 0;
        public bool TalkedOn(string person, int day) => people.TryGetValue(person, out var record) && record.lastTalkDay == day;
        public bool KeptCompanyOn(string person, int day) => people.TryGetValue(person, out var record) && record.lastCompanyDay == day;

        public RelationLevel LevelOf(string person)
        {
            if (!Knows(person)) return RelationLevel.Stranger;
            // quem está magoado trata o herói como um conhecido, seja quem for
            if (people[person].hurt) return RelationLevel.Acquaintance;
            int hearts = Hearts(person);
            return hearts >= CloseHearts ? RelationLevel.Close : hearts >= FriendHearts ? RelationLevel.Friend : RelationLevel.Acquaintance;
        }

        public bool IsHurt(string person) => people.TryGetValue(person, out var record) && record.hurt;

        /// <summary>A pessoa se magoou. A confiança de antes não se perde, mas para de crescer e de aparecer até isso passar.</summary>
        public void Hurt(string person)
        {
            var record = RecordOf(person);
            record.hurt = true;
            record.mending = 0;
            people[person] = record;
        }

        public void Forgive(string person)
        {
            if (!IsHurt(person)) return;
            var record = people[person];
            record.hurt = false;
            people[person] = record;
        }

        /// <summary>Conversa não conserta: o que conserta é ficar por perto e lembrar do que a pessoa gosta.</summary>
        bool Mend(RelationRecord record, int care)
        {
            record.mending += care;
            record.hurt = record.mending < CareToMend;
            people[record.person] = record;
            return false;
        }

        /// <param name="limit">Até onde a relação pode ir neste ponto da história.</param>
        /// <returns>Se ganhou um coração.</returns>
        public bool Talk(string person, int day, RelationLevel limit = RelationLevel.Close)
        {
            var record = RecordOf(person);
            if (record.lastTalkDay == day) return false;
            record.lastTalkDay = day;
            return Trust(record, TalkTrust, limit);
        }

        /// <summary>Ficou um tempo por perto. Vale uma vez por dia, com quem já se conhece.</summary>
        /// <returns>Se ganhou um coração.</returns>
        public bool KeepCompany(string person, int day, RelationLevel limit = RelationLevel.Close)
        {
            if (!Knows(person) || KeptCompanyOn(person, day)) return false;
            var record = people[person];
            record.lastCompanyDay = day;
            return record.hurt ? Mend(record, 1) : Trust(record, CompanyTrust, limit);
        }

        /// <summary>Um gesto bem recebido. Vale uma vez por dia; os outros são só carinho.</summary>
        public bool Greet(string person, int day, Gesture gesture, RelationLevel limit = RelationLevel.Close)
        {
            if (!Knows(person) || people[person].lastGestureDay == day) return false;
            var record = people[person];
            record.lastGestureDay = day;
            return Trust(record, gesture switch { Gesture.Wave => 1, Gesture.Praise => 2, _ => 3 }, limit);
        }

        /// <summary>Entre um presente e outro, a pessoa precisa de uns dias para não ficar sem graça.</summary>
        public bool CanGift(string person, int day) =>
            people.TryGetValue(person, out var record) && (record.lastGiftDay == 0 || day - record.lastGiftDay >= DaysBetweenGifts);

        /// <summary>Repetir o último presente vale metade.</summary>
        /// <returns>Se ganhou um coração.</returns>
        public bool Gift(string person, int day, string item, GiftTaste taste, RelationLevel limit = RelationLevel.Close)
        {
            if (!CanGift(person, day)) return false;
            var record = people[person];
            int trust = TrustFor(taste);
            if (record.lastGift == item) trust /= 2;
            record.lastGift = item;
            record.lastGiftDay = day;
            record.owes |= taste >= GiftTaste.Liked;
            return record.hurt ? Mend(record, (int)taste) : Trust(record, trust, limit);
        }

        /// <summary>Quem gostou de um presente retribui em outro dia.</summary>
        public bool WantsToRepay(string person, int day) =>
            people.TryGetValue(person, out var record) && record.owes && record.lastGiftDay < day;

        public void Repaid(string person)
        {
            var record = people[person];
            record.owes = false;
            people[person] = record;
        }

        /// <summary>Garante um nível mínimo, como o da família.</summary>
        public void Ensure(string person, RelationLevel level)
        {
            if (LevelOf(person) >= level) return;
            var record = RecordOf(person);
            record.points = Math.Max(record.points, TrustFor(HeartsOf(level)));
            people[person] = record;
        }

        public RelationRecord[] ToArray() => people.Values.OrderBy(r => r.person, StringComparer.Ordinal).ToArray();

        public void Load(IEnumerable<RelationRecord> records)
        {
            people.Clear();
            foreach (var record in records) people[record.person] = record;
        }

        /// <summary>Converte a confiança de jogos salvos em versões antigas.</summary>
        public static int UpgradeTrust(int points, int version) => version switch
        {
            1 => TrustFor(points >= 150 ? CloseHearts : points >= 60 ? FriendHearts : 0),
            2 => TrustFor(Math.Min(MaxHearts, points / 250)),
            _ => points
        };

        static int HeartsOf(RelationLevel level) => level == RelationLevel.Close ? CloseHearts : level == RelationLevel.Friend ? FriendHearts : 0;

        static int HeartsFor(int trust)
        {
            int hearts = 0;
            while (hearts < MaxHearts && trust >= TrustFor(hearts + 1)) hearts++;
            return hearts;
        }

        RelationRecord RecordOf(string person) => people.TryGetValue(person, out var record) ? record : new RelationRecord { person = person };

        bool Trust(RelationRecord record, int amount, RelationLevel limit)
        {
            if (record.hurt) amount = 0;
            int before = HeartsFor(record.points);
            int ceiling = limit == RelationLevel.Close ? TrustFor(MaxHearts) : TrustFor(HeartsOf(limit + 1)) - 1;
            record.points = Math.Min(record.points + amount, Math.Max(record.points, ceiling));
            people[record.person] = record;
            return HeartsFor(record.points) > before;
        }
    }
}
