using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace EnchantedVale.Settings
{
    public enum GraphicsLevel { Low, Medium, High, Custom }

    /// <summary>
    /// Preferências do jogador. Valem para todos os jogos salvos, por isso ficam fora deles.
    /// Tudo vira número em PlayerPrefs, com uma cópia na memória para poder ser lido a cada quadro.
    /// </summary>
    public static class GameSettings
    {
        const float DefaultDialogueSpeed = 1f;
        static readonly float[] DialogueSpeeds = { 0.6f, 1f, 2f, 1000f };
        static readonly Vector2Int[] WindowSizes = { new(1280, 720), new(1600, 900), new(1920, 1080), new(2560, 1440), new(3840, 2160) };
        public static readonly int[] FrameLimits = { 0, 30, 60, 120, 144 };

        static readonly Dictionary<string, float> known = new();

        // o editor entra no modo de jogo sem recarregar o código, então limpa à mão
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear()
        {
            known.Clear();
            IsDetached = false;
        }

        /// <summary>Só na memória: os testes mexem à vontade sem tocar nas preferências de quem está testando.</summary>
        public static bool IsDetached { get; private set; }

        public static void Detach(bool detached)
        {
            IsDetached = detached;
            Forget();
        }

        /// <summary>Esquece a cópia da memória: a próxima leitura vem do disco.</summary>
        public static void Forget()
        {
            known.Clear();
            KeyMap.Forget();
        }

        static float Read(string key, float standard)
        {
            if (!known.TryGetValue(key, out float value)) known[key] = value = IsDetached ? standard : PlayerPrefs.GetFloat("settings." + key, standard);
            return value;
        }

        static void Write(string key, float value)
        {
            known[key] = value;
            if (IsDetached) return;
            PlayerPrefs.SetFloat("settings." + key, value);
            PlayerPrefs.Save();
        }

        static bool IsOn(string key, bool standard = true) => Read(key, standard ? 1f : 0f) > 0.5f;
        static void Turn(string key, bool on) => Write(key, on ? 1f : 0f);

        // ---------------------------------------------------------------- áudio, de 0 a 1
        public static float MasterVolume { get => Read("master", 1f); set => Write("master", Mathf.Clamp01(value)); }
        public static float MusicVolume { get => Read("music", 0.7f); set => Write("music", Mathf.Clamp01(value)); }
        public static float EffectsVolume { get => Read("effects", 0.8f); set => Write("effects", Mathf.Clamp01(value)); }
        /// <summary>Vento, rio, grilos e o que se ouve sem explicação.</summary>
        public static float AmbienceVolume { get => Read("ambience", 0.8f); set => Write("ambience", Mathf.Clamp01(value)); }
        /// <summary>A voz que acompanha as letras nas conversas.</summary>
        public static float DialogueVolume { get => Read("dialogue", 0.6f); set => Write("dialogue", Mathf.Clamp01(value)); }

        // ---------------------------------------------------------------- vídeo
        public static bool Fullscreen
        {
            get => Screen.fullScreen;
            set
            {
                if (value) Screen.SetResolution(Display.main.systemWidth, Display.main.systemHeight, FullScreenMode.FullScreenWindow);
                else ApplyWindow();
            }
        }

        /// <summary>Tamanhos de janela que cabem neste monitor.</summary>
        public static IReadOnlyList<Vector2Int> Windows
        {
            get
            {
                var fits = WindowSizes.Where(s => s.x <= Display.main.systemWidth && s.y <= Display.main.systemHeight).ToArray();
                return fits.Length > 0 ? fits : new[] { WindowSizes[0] };
            }
        }

        public static int WindowIndex
        {
            get => Mathf.Clamp((int)Read("window", 0f), 0, Windows.Count - 1);
            set
            {
                Write("window", value);
                if (!Fullscreen) ApplyWindow();
            }
        }

        static void ApplyWindow() => Screen.SetResolution(Windows[WindowIndex].x, Windows[WindowIndex].y, FullScreenMode.Windowed);

        public static bool VSync
        {
            get => IsOn("vsync");
            set
            {
                Turn("vsync", value);
                ApplyPace();
            }
        }

        /// <summary>Quadros por segundo. Zero: sem limite. Com VSync ligado, quem manda é o monitor.</summary>
        public static int FrameLimit
        {
            get => (int)Read("frameLimit", 0f);
            set
            {
                Write("frameLimit", value);
                ApplyPace();
            }
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void ApplyPace()
        {
            QualitySettings.vSyncCount = VSync ? 1 : 0;
            Application.targetFrameRate = FrameLimit > 0 ? FrameLimit : -1;
        }

        // ---------------------------------------------------------------- gráficos
        /// <summary>Luz que os golpes e feitiços jogam em volta.</summary>
        public static bool EffectLights { get => IsOn("effectLights"); set => Turn("effectLights", value); }
        /// <summary>Brasas, gotas e pó que os feitiços largam no caminho.</summary>
        public static bool SpellTrails { get => IsOn("spellTrails"); set => Turn("spellTrails", value); }
        /// <summary>Marcas no chão depois do golpe.</summary>
        public static bool GroundMarks { get => IsOn("groundMarks"); set => Turn("groundMarks", value); }

        /// <summary>Sombra que segue o sol, sombra de nuvem e a das colunas nas grutas.</summary>
        public static bool SunShadows { get => IsOn("sunShadows"); set => Turn("sunShadows", value); }
        /// <summary>Borboletas, folhas e vaga-lumes no ar.</summary>
        public static bool AmbientLife { get => IsOn("ambientLife"); set => Turn("ambientLife", value); }

        /// <summary>O nível que corresponde às opções de agora. Personalizado: nenhum deles.</summary>
        public static GraphicsLevel Graphics
        {
            get => (EffectLights, SpellTrails, GroundMarks, SunShadows, AmbientLife) switch
            {
                (false, false, false, false, false) => GraphicsLevel.Low,
                (true, false, true, false, true) => GraphicsLevel.Medium,
                (true, true, true, true, true) => GraphicsLevel.High,
                _ => GraphicsLevel.Custom,
            };
            set
            {
                if (value == GraphicsLevel.Custom) return;
                EffectLights = GroundMarks = AmbientLife = value != GraphicsLevel.Low;
                SpellTrails = SunShadows = value == GraphicsLevel.High;
            }
        }

        // ---------------------------------------------------------------- interface
        public static bool LargeText { get => IsOn("largeText", false); set => Turn("largeText", value); }
        public static bool ShowClock { get => IsOn("showClock"); set => Turn("showClock", value); }
        public static bool ShowHints { get => IsOn("showHints"); set => Turn("showHints", value); }
        /// <summary>De 0 a 3: devagar, normal, depressa e de uma vez.</summary>
        public static int DialogueSpeed { get => (int)Read("dialogueSpeed", DefaultDialogueSpeed); set => Write("dialogueSpeed", Mathf.Clamp(value, 0, DialogueSpeeds.Length - 1)); }
        public static float DialogueSpeedFactor => DialogueSpeeds[DialogueSpeed];

        // ---------------------------------------------------------------- jogabilidade
        public static bool CameraShake { get => IsOn("cameraShake"); set => Turn("cameraShake", value); }
        /// <summary>A abertura e a primeira chegada a cada região.</summary>
        public static bool Scenes { get => IsOn("scenes"); set => Turn("scenes", value); }
        /// <summary>Animações de plantar e regar. Desligadas, a ação é imediata.</summary>
        public static bool ActionAnimations { get => IsOn("animateActions"); set => Turn("animateActions", value); }
    }
}
