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

        public static void StartNew(string heroName, string appearanceId = null)
        {
            AppearanceId = appearanceId;
            Loaded = null;
            HeroName = CleanName(heroName);
        }

        public static void Continue(SaveData data)
        {
            Loaded = data;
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
        }
    }
}
