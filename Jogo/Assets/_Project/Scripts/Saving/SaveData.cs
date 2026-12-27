using System;
using EnchantedVale.Items;
using EnchantedVale.Relations;
using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>
    /// Conteúdo de um jogo salvo. Só ids e números: nada de referências a objetos da
    /// Unity. Ao mudar o formato, aumente CurrentVersion e trate a versão antiga em SaveFile.
    /// </summary>
    [Serializable]
    public sealed class SaveData
    {
        public const int CurrentVersion = 6;

        [Serializable] public struct Slot { public string item; public int count, wear, level; }
        [Serializable] public struct Plot { public string crop; public int grownDays; public bool watered; }

        public int version = CurrentVersion;
        public string heroName;
        public string appearance;
        public double elapsedMinutes;
        public int day;
        public Vector2 heroPosition;
        public int selectedSlot;
        /// <summary>Zero em jogos salvos antes dos níveis: começa do primeiro.</summary>
        public int level, experience;
        public int[] talents = Array.Empty<int>();
        /// <summary>Jogos salvos antes da loja começam com o valor inicial.</summary>
        public int coins = Wallet.StartingCoins;
        public Slot[] inventory = Array.Empty<Slot>();
        public Plot[] garden = Array.Empty<Plot>();
        public string[] story = Array.Empty<string>();
        public RelationRecord[] relations = Array.Empty<RelationRecord>();
    }
}
