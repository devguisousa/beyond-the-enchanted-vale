using System.Collections.Generic;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// O que foi quebrado ou vencido, e quando, pelo relógio do jogo. Vale com a região descarregada e vai para o jogo salvo.
    /// Dormir conta: o relógio pula até de manhã.
    /// </summary>
    public static class Comeback
    {
        /// <summary>Horas do jogo até voltar. Uma hora são 40 segundos: cerca de 5 minutos para criaturas e 13 para minérios.</summary>
        public const double CreatureHours = 8, ResourceHours = 20;

        static readonly Dictionary<string, double> gone = new();
        public static IReadOnlyDictionary<string, double> Gone => gone;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        public static void Clear() => gone.Clear();

        public static void Load(IEnumerable<(string id, double minutes)> entries)
        {
            gone.Clear();
            foreach (var (id, minutes) in entries) if (!string.IsNullOrEmpty(id)) gone[id] = minutes;
        }

        public static void Leave(string id, double now) => gone[id] = now;
        public static void Return(string id) => gone.Remove(id);

        /// <summary>Ainda não deu o tempo dele.</summary>
        public static bool IsAway(string id, double now, double hours) => gone.TryGetValue(id, out double since) && now >= since && now - since < hours * 60;
    }
}
