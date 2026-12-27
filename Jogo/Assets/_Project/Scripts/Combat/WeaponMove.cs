using System;
using EnchantedVale.Items;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Um movimento de arma: em que quadros acerta, com que força e em que ritmo.
    /// Os quadros seguem a folha desenhada em Arte/pixellab/golpes.py.
    /// </summary>
    public sealed class WeaponMove
    {
        public const int Frames = 8;
        static readonly float[] Even = { 0.8f, 1f, 1.2f, 0.5f, 0.5f, 0.9f, 1f, 1f };

        public float Power = 1f, Lunge = 3f, Arc = 80f, ExtraReach;
        /// <summary>Quadros em que o golpe acerta. O efeito começa um antes do primeiro.</summary>
        public int[] Hits = { 4 };
        /// <summary>Peso de cada quadro no tempo total: os maiores demoram mais.</summary>
        public float[] Rhythm = Even;
        public bool Heavy;
        public Func<EffectLibrary, EffectClip> Clip;

        public float SecondsOf(int frame, float total)
        {
            float sum = 0f;
            foreach (float w in Rhythm) sum += w;
            return total * Rhythm[frame] / sum;
        }

        static readonly float[] Quick = { 0.4f, 0.7f, 0.5f, 0.6f, 0.8f, 0.7f, 0.6f, 0.6f }, Slow = { 0.8f, 1.2f, 1.2f, 1.6f, 0.4f, 0.4f, 1.8f, 1.2f };
        static readonly float[] Jump = { 1f, 1.4f, 0.8f, 0.9f, 0.6f, 0.6f, 1.8f, 1f };

        static readonly WeaponMove[] Sword =
        {
            new() { Clip = e => e.slash },
            new() { Power = 1.1f, Clip = e => e.backSlash },
            new() { Power = 1.8f, Lunge = 6f, ExtraReach = 0.5f, Hits = new[] { 5 }, Rhythm = Jump, Heavy = true, Clip = e => e.finisher },
        };
        static readonly WeaponMove[] Daggers =
        {
            new() { Power = 1f, Lunge = 5f, Arc = 60f, Hits = new[] { 3 }, Rhythm = Quick, Clip = e => e.dagger },
            new() { Power = 0.7f, Lunge = 4f, Hits = new[] { 3, 4 }, Rhythm = Quick, Clip = e => e.dagger },
            new() { Power = 0.9f, Lunge = 7f, Arc = 180f, ExtraReach = 0.3f, Hits = new[] { 3, 5 }, Clip = e => e.dagger },
        };
        static readonly WeaponMove[] Spear =
        {
            new() { Lunge = 4f, Arc = 26f, Clip = e => e.thrust },
            new() { Power = 0.9f, Lunge = 2f, Arc = 105f, ExtraReach = -0.2f, Clip = e => e.sweep },
            new() { Power = 2f, Lunge = 9f, Arc = 32f, ExtraReach = 0.4f, Hits = new[] { 5 }, Rhythm = Jump, Heavy = true, Clip = e => e.thrust },
        };
        static readonly WeaponMove[] Hammer =
        {
            new() { Lunge = 3f, Hits = new[] { 5 }, Rhythm = Slow, Heavy = true, Clip = e => e.smash },
            new() { Power = 1.7f, Lunge = 5f, Arc = 180f, ExtraReach = 0.5f, Hits = new[] { 5 }, Rhythm = Slow, Heavy = true, Clip = e => e.smash },
        };
        // armas de longe: o "acerto" é o quadro em que o projétil sai
        static readonly WeaponMove[] Bow = { new() { Lunge = -1f, Hits = new[] { 5 }, Rhythm = new[] { 0.5f, 0.7f, 0.8f, 1f, 1.2f, 0.7f, 0.6f, 0.5f }, Clip = e => e.shot } };
        static readonly WeaponMove[] Crossbow = { new() { Lunge = -3f, Hits = new[] { 3 }, Rhythm = new[] { 0.4f, 0.5f, 0.8f, 0.6f, 0.7f, 1.6f, 1.6f, 0.6f }, Heavy = true, Clip = e => e.shot } };
        static readonly WeaponMove[] Knives = { new() { Lunge = 2f, Rhythm = Quick, Clip = e => e.shot } };

        public static bool IsRanged(WeaponStyle style) => style is WeaponStyle.Bow or WeaponStyle.Crossbow or WeaponStyle.Knives;

        /// <summary>A sequência de golpes de uma arma, na ordem em que saem.</summary>
        public static WeaponMove[] Of(WeaponStyle style) => style switch
        {
            WeaponStyle.Daggers => Daggers, WeaponStyle.Spear => Spear, WeaponStyle.Hammer => Hammer,
            WeaponStyle.Bow => Bow, WeaponStyle.Crossbow => Crossbow, WeaponStyle.Knives => Knives, _ => Sword,
        };
    }
}
