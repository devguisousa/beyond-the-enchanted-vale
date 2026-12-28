using System.Collections.Generic;

namespace EnchantedVale.Spells
{
    /// <summary>Os feitiços da roda. O número vai para o jogo salvo: novos entram no fim.</summary>
    public enum Spell { None, BrokenRune, FlameWall, Whirlpool, StoneSpikes, BarkSkin, MistStep, WarmSap, SageCircle, BorrowedSleep }

    public enum SpellKind { Attack, Defense, Healing }

    /// <summary>O que se sabe de um feitiço antes de lançar: nome, custo e descanso. O efeito fica em HeroSpells.</summary>
    public sealed class SpellInfo
    {
        public Spell Id { get; private set; }
        public string Name { get; private set; }
        public SpellKind Kind { get; private set; }
        public float Energy { get; private set; }
        /// <summary>Segundos até poder lançar de novo. Os de ataque dependem só da energia.</summary>
        public float Rest { get; private set; }
        /// <summary>Uma vez por dia, e nenhuma a mais.</summary>
        public bool OncePerDay { get; private set; }
        public string Text { get; private set; }

        public string KindName => Kind switch { SpellKind.Attack => "Ataque", SpellKind.Defense => "Defesa", _ => "Cura" };
        public string CostText => OncePerDay ? "Uma vez por dia" : Rest > 0f ? $"Energia {Energy:0}   Descanso {Rest:0} s" : $"Energia {Energy:0}";

        /// <summary>Na ordem de Spell, sem None.</summary>
        public static readonly IReadOnlyList<SpellInfo> All = new[]
        {
            Of(Spell.BrokenRune, "Runa partida", SpellKind.Attack, 36f, 0f, "Um círculo no chão que explode três vezes."),
            Of(Spell.FlameWall, "Muralha de chamas", SpellKind.Attack, 36f, 0f, "Fogo que fica no chão e queima quem passa."),
            Of(Spell.Whirlpool, "Redemoinho", SpellKind.Attack, 36f, 0f, "Puxa as criaturas para o centro."),
            Of(Spell.StoneSpikes, "Espinhos de pedra", SpellKind.Attack, 30f, 0f, "Pedras sobem em fileira e param quem vem correndo."),
            Of(Spell.BarkSkin, "Casca de árvore", SpellKind.Defense, 24f, 15f, "Aguenta três pancadas antes de quebrar."),
            Of(Spell.MistStep, "Passo de névoa", SpellKind.Defense, 18f, 4f, "Some e reaparece a quatro passos dali."),
            Of(Spell.WarmSap, "Seiva morna", SpellKind.Healing, 30f, 20f, "Cura aos poucos, por quatro segundos. Apanhar interrompe."),
            Of(Spell.SageCircle, "Roda de sálvia", SpellKind.Healing, 36f, 25f, "Um círculo que cura enquanto você fica dentro dele."),
            Of(Spell.BorrowedSleep, "Sono emprestado", SpellKind.Healing, 0f, 0f, "Vida cheia, agora. De noite, não se sabe onde você acorda.", oncePerDay: true),
        };

        public static SpellInfo Of(Spell spell) => spell == Spell.None ? null : All[(int)spell - 1];
        public static bool Exists(int id) => id > 0 && id <= All.Count;

        static SpellInfo Of(Spell id, string name, SpellKind kind, float energy, float rest, string text, bool oncePerDay = false) =>
            new() { Id = id, Name = name, Kind = kind, Energy = energy, Rest = rest, Text = text, OncePerDay = oncePerDay };
    }
}
