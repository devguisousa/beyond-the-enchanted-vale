using UnityEngine;

namespace EnchantedVale.Settings
{
    /// <summary>Preferências do jogador. Valem para todos os jogos salvos, por isso ficam fora deles.</summary>
    public static class GameSettings
    {
        const string ActionAnimationsKey = "settings.actionAnimations", MusicKey = "settings.music", EffectsKey = "settings.effects";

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

        /// <summary>De 0 a 1.</summary>
        public static float MusicVolume
        {
            get => PlayerPrefs.GetFloat(MusicKey, 0.7f);
            set => Save(MusicKey, value);
        }

        /// <summary>Efeitos e sons do ambiente, de 0 a 1.</summary>
        public static float EffectsVolume
        {
            get => PlayerPrefs.GetFloat(EffectsKey, 0.8f);
            set => Save(EffectsKey, value);
        }

        static void Save(string key, float value)
        {
            PlayerPrefs.SetFloat(key, Mathf.Clamp01(value));
            PlayerPrefs.Save();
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
