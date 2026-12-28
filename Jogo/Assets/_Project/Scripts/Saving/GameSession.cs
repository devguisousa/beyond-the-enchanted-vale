using System;
using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>O que o menu passa para a cena do jogo: um jogo salvo, ou só o nome de um jogo novo.</summary>
    public static class GameSession
    {
        public const string DefaultName = "Viajante";
        public const int MaxNameLength = 12;

        public static SaveData Loaded { get; private set; }
        public static string HeroName { get; private set; } = DefaultName;

        public static string AppearanceId { get; private set; }
        /// <summary>O espaço em que esta jornada é gravada.</summary>
        public static int Space { get; set; } = 1;
        public static string Journey { get; private set; }
        /// <summary>Jogo da história. Falso: o modo de teste, com todas as armas e a ruína aberta.</summary>
        public static bool IsStory { get; private set; }
        /// <summary>Acabou de ser criado no menu: a cena abre com a abertura, uma vez.</summary>
        public static bool IsBrandNew { get; set; }

        public static void StartNew(string heroName, string appearanceId = null, int space = 1, bool story = false)
        {
            Space = space;
            Journey = Guid.NewGuid().ToString("N");
            AppearanceId = appearanceId;
            Loaded = null;
            IsStory = story;
            HeroName = CleanName(heroName);
        }

        public static void Continue(SaveData data, int space = 1)
        {
            Space = space;
            Journey = data.journey;
            Loaded = data;
            IsStory = data.isStory;
            AppearanceId = data.appearance;
            HeroName = CleanName(data.heroName);
        }

        public static string CleanName(string name)
        {
            // sem marcação de texto: o nome aparece dentro dos diálogos
            name = (name ?? string.Empty).Replace("<", "").Replace(">", "").Replace("{", "").Replace("}", "").Trim();
            if (name.Length > MaxNameLength) name = name[..MaxNameLength].Trim();
            return name.Length == 0 ? DefaultName : name;
        }

        // o editor entra no modo de jogo sem recarregar o código, então limpa à mão
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            Loaded = null;
            HeroName = DefaultName;
            AppearanceId = null;
            Space = 1;
            IsBrandNew = IsStory = false;
            Journey = Guid.NewGuid().ToString("N");
        }
    }
}
