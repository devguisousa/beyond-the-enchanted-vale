using System;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Barulho que as criaturas podem ouvir: uma janela que bate, uma roda que range.</summary>
    public static class Noise
    {
        /// <summary>Onde foi, e até que distância se ouve, em tiles.</summary>
        public static event Action<Vector2, float> Made;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => Made = null;

        public static void Make(Vector2 place, float reach) => Made?.Invoke(place, reach);
    }
}
