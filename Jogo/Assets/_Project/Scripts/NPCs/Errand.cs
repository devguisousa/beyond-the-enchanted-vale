using System;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>Um motivo para sair do lugar: ir ao poço, ler o quadro, entrar na loja, buscar algo em casa.</summary>
    [Serializable]
    public struct Errand
    {
        public Vector2 position;
        [Tooltip("Para onde olha enquanto está lá.")] public Vector2 look;
        [Tooltip("Segundos que fica.")] public float stay;
        [Tooltip("É uma porta: entra, e sai quando terminar.")] public bool enters;
    }
}
