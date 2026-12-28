using System;
using UnityEngine;

namespace EnchantedVale.UI
{
    /// <summary>Os desenhos da colcha, pelo nome usado em Colcha.txt.</summary>
    public sealed class QuiltArt : ScriptableObject
    {
        [Serializable]
        public struct Piece { public string name; public Sprite sprite; }

        [SerializeField] TextAsset script;
        [SerializeField] Piece[] pieces;

        public string Script => script.text;

        /// <param name="name">retalho_dalva, costura_firme, bordado_pao...</param>
        public Sprite Find(string name) => Array.Find(pieces, p => p.name == name).sprite;
    }
}
