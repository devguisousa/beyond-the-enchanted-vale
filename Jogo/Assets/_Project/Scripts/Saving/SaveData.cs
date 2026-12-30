using System;
using EnchantedVale.Player;
using EnchantedVale.Items;
using EnchantedVale.Inner;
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
        /// <summary>A jornada de quem jogava quando só havia um jogo salvo.</summary>
        public const string FirstJourney = "primeira";

        [Serializable] public struct Slot { public string item; public int count, wear, level; }
        /// <summary>O que o herói soltou, e onde.</summary>
        [Serializable] public struct Left { public Slot slot; public Vector2 place; }
        /// <summary>Um baú colocado pelo herói, com o que há dentro.</summary>
        [Serializable] public struct Box { public Vector2 place; public Slot[] slots; }
        [Serializable] public struct Plot { public string crop; public int grownDays; public bool watered; }

        /// <summary>Minério ou criatura fora do lugar. brokenDay só existe em jogos salvos antigos.</summary>
        [Serializable] public struct Node { public string id; public int brokenDay; public double minutes; }

        public int version = CurrentVersion;
        /// <summary>Muda a cada jogo novo: diz se dois arquivos são da mesma história.</summary>
        public string journey;
        /// <summary>Falso no modo de teste, e em tudo o que foi salvo antes de a história existir.</summary>
        public bool isStory;
        /// <summary>Quando foi gravado, em UTC, e quanto tempo de jogo havia.</summary>
        public long savedAt;
        public double playedSeconds;
        /// <summary>Id do lugar, só para mostrar na lista.</summary>
        public string place;
        public string heroName;
        public string appearance;
        /// <summary>Tudo zero em jogos salvos antes da personalização: a aparência original.</summary>
        public HeroLook look;
        public double elapsedMinutes;
        public int day;
        public Vector2 heroPosition;
        public int selectedSlot;
        /// <summary>Zero em jogos salvos antes dos níveis: começa do primeiro.</summary>
        public int level, experience;
        /// <summary>Negativo em jogos salvos ao dormir, quando tudo voltava cheio.</summary>
        public float health = -1f, energy = -1f;
        public float special;
        public int[] talents = Array.Empty<int>();
        /// <summary>Jogos salvos antes da loja começam com o valor inicial.</summary>
        public int coins = Wallet.StartingCoins;
        public Slot[] inventory = Array.Empty<Slot>();
        /// <summary>O baú de casa. Vazio em jogos salvos antes dele.</summary>
        public Slot[] chest = Array.Empty<Slot>();
        public Left[] left = Array.Empty<Left>();
        public Box[] boxes = Array.Empty<Box>();
        public Plot[] garden = Array.Empty<Plot>();
        /// <summary>Veios quebrados que ainda não voltaram.</summary>
        public Node[] nodes = Array.Empty<Node>();
        /// <summary>Itens a entregar que não couberam na mochila. Entram assim que houver espaço.</summary>
        public string[] owed = Array.Empty<string>();
        public string[] story = Array.Empty<string>();
        public RelationRecord[] relations = Array.Empty<RelationRecord>();
        /// <summary>O que ele sente. Zerado em jogos salvos antes da mente: em paz.</summary>
        public MindRecord mind;
    }
}
