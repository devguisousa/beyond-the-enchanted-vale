using System;
using System.Collections.Generic;
using System.Linq;

namespace EnchantedVale.Spells
{
    /// <summary>
    /// O que o herói sabe lançar, os oito lugares da roda, o feitiço escolhido e o descanso de cada um.
    /// Regra pura, sem Unity.
    /// </summary>
    public sealed class Spellbook
    {
        public const int WheelSize = 8;

        readonly HashSet<Spell> known = new();
        readonly Spell[] wheel = new Spell[WheelSize];
        readonly float[] rest = new float[SpellInfo.All.Count + 1];
        readonly int[] usedOn = new int[SpellInfo.All.Count + 1];

        /// <summary>O que sai no Q. None: nada escolhido ainda.</summary>
        public Spell Chosen { get; private set; }
        public int Count => known.Count;
        public IEnumerable<Spell> Known => known.OrderBy(s => s);

        /// <summary>Aprendeu, trocou de lugar ou escolheu outro.</summary>
        public event Action Changed;

        public bool Knows(Spell spell) => known.Contains(spell);
        public Spell At(int place) => wheel[place];
        public int PlaceOf(Spell spell) => spell == Spell.None ? -1 : Array.IndexOf(wheel, spell);

        /// <summary>Entra no primeiro lugar livre da roda. O primeiro de todos já fica escolhido. Falso: já sabia.</summary>
        public bool Learn(Spell spell)
        {
            if (spell == Spell.None || !known.Add(spell)) return false;
            int free = Array.IndexOf(wheel, Spell.None);
            if (free >= 0) wheel[free] = spell;
            if (Chosen == Spell.None && free >= 0) Chosen = spell;
            Changed?.Invoke();
            return true;
        }

        /// <summary>Põe um feitiço em um lugar da roda. Se já estava em outro, os dois trocam entre si.</summary>
        public bool Place(int place, Spell spell)
        {
            if (place < 0 || place >= WheelSize || !Knows(spell)) return false;
            int from = PlaceOf(spell);
            var before = wheel[place];
            if (from >= 0) wheel[from] = before;
            wheel[place] = spell;
            // quem saiu da roda não pode continuar no Q
            if (PlaceOf(Chosen) < 0) Chosen = spell;
            Changed?.Invoke();
            return true;
        }

        public bool Choose(int place)
        {
            if (place < 0 || place >= WheelSize || wheel[place] == Spell.None) return false;
            Chosen = wheel[place];
            Changed?.Invoke();
            return true;
        }

        // ---------------------------------------------------------------- descanso
        public void Tick(float seconds)
        {
            for (int i = 0; i < rest.Length; i++) rest[i] = Math.Max(0f, rest[i] - seconds);
        }

        public float RestOf(Spell spell) => rest[(int)spell];
        public bool IsReady(Spell spell, int day) => Knows(spell) && rest[(int)spell] <= 0f && !(SpellInfo.Of(spell).OncePerDay && usedOn[(int)spell] == day);

        /// <summary>Começa o descanso. A casca só descansa depois de quebrar, por isso não acontece sozinho ao lançar.</summary>
        public void StartRest(Spell spell, int day)
        {
            rest[(int)spell] = SpellInfo.Of(spell).Rest;
            usedOn[(int)spell] = day;
        }

        // ---------------------------------------------------------------- salvar
        public int[] KnownIds => Known.Select(s => (int)s).ToArray();
        public int[] WheelIds => wheel.Select(s => (int)s).ToArray();
        public int DayUsed(Spell spell) => usedOn[(int)spell];

        /// <summary>Jogos salvos antes da roda chegam sem nada. O que não existe ou não se sabe fica de fora.</summary>
        public void Load(int[] knownIds, int[] wheelIds, int chosen, int borrowedOn)
        {
            known.Clear();
            Array.Clear(wheel, 0, wheel.Length);
            Array.Clear(rest, 0, rest.Length);
            Array.Clear(usedOn, 0, usedOn.Length);
            foreach (int id in knownIds ?? Array.Empty<int>()) if (SpellInfo.Exists(id)) known.Add((Spell)id);
            for (int i = 0; wheelIds != null && i < wheelIds.Length && i < WheelSize; i++)
                if (known.Contains((Spell)wheelIds[i]) && PlaceOf((Spell)wheelIds[i]) < 0) wheel[i] = (Spell)wheelIds[i];
            Chosen = PlaceOf((Spell)chosen) >= 0 ? (Spell)chosen : wheel.FirstOrDefault(s => s != Spell.None);
            usedOn[(int)Spell.BorrowedSleep] = borrowedOn;
            Changed?.Invoke();
        }
    }
}
