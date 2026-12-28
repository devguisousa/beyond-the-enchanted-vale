using System;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Movimentos que uma criatura pode ter. Os nomes em português são os da folha, em Arte/pixellab/criaturas.py.</summary>
    public enum Motion { Disguise, Wake, Idle, Walk, Vanish, Warn, Strike, Tired, Dazed, Death, Pain, Warn2, Strike2, Warn3, Strike3 }

    /// <summary>Onde cada movimento começa na folha e quantos quadros tem. Sem quadros: a criatura não faz isso.</summary>
    [Serializable]
    public struct MotionRange
    {
        public int first, count;

        /// <summary>Quadro de um movimento que se repete.</summary>
        public int Loop(float seconds, float fps) => first + (int)(seconds * fps) % Mathf.Max(1, count);

        /// <summary>Quadro de um movimento que acontece uma vez, de 0 a 1.</summary>
        public int At(float progress) => first + Mathf.Clamp((int)(progress * count), 0, Mathf.Max(0, count - 1));
    }
}
