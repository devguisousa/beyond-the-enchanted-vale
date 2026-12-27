using UnityEngine;

namespace EnchantedVale.Settings
{
    /// <summary>Preferências do jogador. Valem para todos os jogos salvos, por isso ficam fora deles.</summary>
    public static class GameSettings
    {
        const string ActionAnimationsKey = "settings.actionAnimations";

        /// <summary>Animações de plantar e regar. Desligadas, a ação é imediata.</summary>
        public static bool ActionAnimations
        {
            get => PlayerPrefs.GetInt(ActionAnimationsKey, 1) == 1;
            set
            {
                PlayerPrefs.SetInt(ActionAnimationsKey, value ? 1 : 0);
                PlayerPrefs.Save();
            }
        }

        public static bool Fullscreen
        {
            get => Screen.fullScreen;
            set
            {
                if (value) Screen.SetResolution(Display.main.systemWidth, Display.main.systemHeight, FullScreenMode.FullScreenWindow);
                else Screen.SetResolution(1280, 720, FullScreenMode.Windowed);
            }
        }
    }
}
