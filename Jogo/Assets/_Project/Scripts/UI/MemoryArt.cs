using System;
using UnityEngine;

namespace EnchantedVale.UI
{
    /// <summary>As lembranças e os seus desenhos, pelo nome usado em Lembrancas.txt.</summary>
    public sealed class MemoryArt : ScriptableObject
    {
        [Serializable]
        public struct Piece { public string name; public Sprite sprite; }

        [SerializeField] TextAsset script;
        [SerializeField] Piece[] pieces;

        public string Script => script.text;

        /// <param name="name">bordado_pao, bordado_cavalo...</param>
        public Sprite Find(string name) => Array.Find(pieces, p => p.name == name).sprite;
    }
}
