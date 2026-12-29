using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.Sound
{
    /// <summary>
    /// Toca os efeitos. Sons do mundo ficam mais baixos com a distância e pendem para o lado de onde vêm.
    /// Sem um tocador na cena, os pedidos são ignorados.
    /// </summary>
    public sealed class SoundPlayer : MonoBehaviour
    {
        const int Voices = 16;
        const float HearingRange = 13f, PanWidth = 14f, PitchVariation = 0.07f, TalkVariation = 0.018f, SameSoundGap = 0.04f;

        static SoundPlayer current;

        [SerializeField] SoundLibrary library;
        [Tooltip("Quem ouve. No menu, fica vazio.")]
        [SerializeField] Transform listener;

        readonly AudioSource[] voices = new AudioSource[Voices];
        readonly float[] lastPlayed = new float[System.Enum.GetValues(typeof(Sfx)).Length];
        readonly int[] lastClip = new int[System.Enum.GetValues(typeof(Sfx)).Length];
        AudioSource loop;
        int next;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => current = null;

        void Awake()
        {
            current = this;
            // os testes rodam sem janela, mas a placa de som é a do computador de quem está trabalhando
            if (Application.isBatchMode) AudioListener.volume = 0f;
            for (int i = 0; i < Voices; i++) voices[i] = NewSource(false);
            loop = NewSource(true);
            for (int i = 0; i < lastPlayed.Length; i++) lastPlayed[i] = -1f;
        }

        void OnDestroy()
        {
            if (current == this) current = null;
        }

        void Start()
        {
            // todo botão do jogo faz o mesmo clique, sem cada janela precisar pedir
            foreach (var document in FindObjectsByType<UIDocument>(FindObjectsSortMode.None))
                document.rootVisualElement?.RegisterCallback<ClickEvent>(e =>
                {
                    if (e.target is Button) Play(Sfx.Click);
                });
        }

        AudioSource NewSource(bool loops)
        {
            var source = gameObject.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.loop = loops;
            source.spatialBlend = 0f;
            return source;
        }

        /// <summary>Nada soa: nem o passo, nem o golpe. Quem liga é o silêncio do arquivo.</summary>
        public static bool Muted { get; set; }

        /// <summary>Som de interface ou do próprio herói: sempre no volume cheio.</summary>
        public static void Play(Sfx id, float volume = 1f, float pitch = 1f)
        {
            if (current != null) current.PlayHere(id, volume, 0f, pitch);
        }

        /// <summary>Cada som obedece ao próprio controle, e todos ao volume geral.</summary>
        static float VolumeOf(Sfx id) => GameSettings.MasterVolume * id switch
        {
            Sfx.Talk => GameSettings.DialogueVolume,
            Sfx.Whisper or Sfx.MusicBox or Sfx.FarBell or Sfx.FarCreak or Sfx.FarCry or Sfx.Breath or Sfx.StepsBehind => GameSettings.AmbienceVolume,
            _ => GameSettings.EffectsVolume,
        };

        /// <summary>Som de algo no mundo.</summary>
        public static void PlayAt(Sfx id, Vector2 place, float volume = 1f)
        {
            if (current == null) return;
            Vector2 offset = current.listener == null ? Vector2.zero : place - (Vector2)current.listener.position;
            float near = Mathf.Clamp01(1f - offset.magnitude / HearingRange);
            if (near > 0f) current.PlayHere(id, volume * near, Mathf.Clamp(offset.x / PanWidth, -0.8f, 0.8f));
        }

        /// <summary>Som contínuo, um por vez, até StopLoop.</summary>
        public static void StartLoop(Sfx id, float volume = 1f)
        {
            if (current == null) return;
            var clips = current.library.Of(id);
            if (clips.Length == 0 || current.loop.isPlaying && current.loop.clip == clips[0]) return;
            current.loop.clip = clips[0];
            current.loop.volume = volume * VolumeOf(id);
            current.loop.pitch = 1f;
            current.loop.Play();
        }

        public static void LoopPitch(float pitch)
        {
            if (current != null) current.loop.pitch = pitch;
        }

        public static void StopLoop()
        {
            if (current != null) current.loop.Stop();
        }

        void PlayHere(Sfx id, float volume, float pan, float pitch = 1f)
        {
            if (Muted) return;
            var clips = library.Of(id);
            float now = Time.unscaledTime;
            // vários acertos no mesmo instante viram um só
            if (clips.Length == 0 || now - lastPlayed[(int)id] < SameSoundGap) return;
            lastPlayed[(int)id] = now;
            int pick = Random.Range(0, clips.Length);
            if (clips.Length > 1 && pick == lastClip[(int)id]) pick = (pick + 1) % clips.Length;
            lastClip[(int)id] = pick;
            var voice = voices[next];
            next = (next + 1) % Voices;
            voice.clip = clips[pick];
            voice.volume = volume * VolumeOf(id);
            voice.panStereo = pan;
            // a voz de cada pessoa é sempre a mesma: varia só um fio
            float variation = id == Sfx.Talk ? TalkVariation : PitchVariation;
            voice.pitch = pitch * (1f + Random.Range(-variation, variation));
            voice.Play();
        }
    }
}
