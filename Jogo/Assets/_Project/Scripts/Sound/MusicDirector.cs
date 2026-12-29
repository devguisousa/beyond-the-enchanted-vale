using System;
using EnchantedVale.Combat;
using EnchantedVale.Settings;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Sound
{
    [Serializable]
    public struct Track
    {
        public AudioClip clip;
        [Range(0f, 1f)] public float volume;
    }

    /// <summary>Um lugar do mapa e o que se ouve nele.</summary>
    [Serializable]
    public struct SoundZone
    {
        public string name;
        public Rect area;
        public Track day, night;
        [Tooltip("Noite alta: no lugar da música, só um grave que não assenta.")] public Track lateNight;
        public Track ambienceByDay, ambienceByNight;
        [Tooltip("O que pode ser ouvido aqui sem explicação.")] public Sfx[] oddities;
        [Tooltip("Piso duro: os passos soam em pedra.")] public bool hardFloor;
    }

    /// <summary>
    /// Escolhe a música pelo lugar, pela hora e pelo combate, e troca uma pela outra aos poucos.
    /// Uma música interrompida pelo combate continua de onde parou.
    /// </summary>
    public sealed class MusicDirector : MonoBehaviour
    {
        const float NightAbove = 0.6f, FadeSeconds = 2.2f, FightFadeSeconds = 0.6f, FightRange = 10f, CalmSeconds = 6f, StepVolume = 1f;
        const float LateFrom = 22f, LateUntil = 5f;

        static MusicDirector current;

        [Tooltip("Do menor para o maior: vale o primeiro que contém o herói.")]
        [SerializeField] SoundZone[] zones;
        [SerializeField] Track fight;
        [Tooltip("Usada quando não há lugar, como no menu.")]
        [SerializeField] Track fallback;
        [Tooltip("O ambiente do menu.")] [SerializeField] Track fallbackAmbience;
        [SerializeField] HeroCombat hero;
        [SerializeField] GameTime time;

        /// <summary>Uma fonte por música que já tocou, para poder retomar.</summary>
        sealed class Voice { public AudioSource Source; public Track Track; public float Level; }

        readonly System.Collections.Generic.List<Voice> voices = new();
        AudioClip music, ambience;
        bool fighting;
        float hushUntil;

        /// <summary>O vilarejo já escureceu: de dia, toca a música da noite, e não há pássaro nem gente ao longe.</summary>
        public bool Muffled { get; set; }

        /// <summary>O nome da música que deveria estar tocando.</summary>
        public string NowPlaying => music == null ? string.Empty : music.name;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => current = null;

        void Awake() => current = this;

        void OnDestroy()
        {
            if (current == this) current = null;
        }

        /// <summary>Há luta por perto.</summary>
        public bool IsFightOn => fighting;
        /// <summary>Os grilos e o resto do ambiente se calam por um tempo.</summary>
        public void Hush(float seconds) => hushUntil = Time.time + seconds;
        /// <summary>O que se pode ouvir sem explicação onde o herói está. Fora das grutas, só no escuro.</summary>
        public Sfx[] OdditiesHere() =>
            TryFind(hero.transform.position, out var zone) && (zone.night.clip == null || IsLate) ? zone.oddities : Array.Empty<Sfx>();

        /// <summary>O id do lugar onde fica um ponto. Vazio fora do mapa.</summary>
        public string PlaceAt(Vector2 point) => TryFind(point, out var zone) ? zone.name : string.Empty;

        bool IsLate => time.Clock.Hour is >= LateFrom or < LateUntil;

        /// <summary>Um passo do herói, no som do chão em que ele pisa.</summary>
        public static void Step(Vector2 place, bool running)
        {
            bool hard = current != null && current.TryFind(place, out var zone) && zone.hardFloor;
            SoundPlayer.Play(hard ? Sfx.StepStone : Sfx.StepGrass, running ? StepVolume : StepVolume * 0.6f);
        }

        bool TryFind(Vector2 place, out SoundZone found)
        {
            foreach (var zone in zones)
                if (zone.area.Contains(place))
                {
                    found = zone;
                    return true;
                }
            found = default;
            return false;
        }

        void Update()
        {
            Track wanted = fallback, around = hero == null ? fallbackAmbience : default;
            fighting = hero != null && IsFighting();
            if (hero != null && TryFind(hero.transform.position, out var zone))
            {
                bool night = DayLighting.DarknessAt(time.Clock.Hour) > NightAbove;
                wanted = night && IsLate && zone.lateNight.clip != null ? zone.lateNight : night && zone.night.clip != null ? zone.night : zone.day;
                around = night && zone.ambienceByNight.clip != null ? zone.ambienceByNight : zone.ambienceByDay;
                if (Muffled && !night && zone.night.clip != null) (wanted, around) = (zone.night, default);
            }
            if (fighting) wanted = fight;
            music = wanted.clip;
            ambience = Time.time < hushUntil ? null : around.clip;
            Ensure(wanted);
            Ensure(around);
            foreach (var voice in voices) Fade(voice);
        }

        bool IsFighting()
        {
            if (hero.Vitals.IsDown || Time.time - hero.LastFight > CalmSeconds) return false;
            foreach (var enemy in Enemy.Alive)
                if (Vector2.Distance(enemy.transform.position, hero.transform.position) < FightRange) return true;
            return false;
        }

        void Ensure(Track track)
        {
            if (track.clip == null || voices.Exists(v => v.Track.clip == track.clip)) return;
            var source = gameObject.AddComponent<AudioSource>();
            source.clip = track.clip;
            source.loop = true;
            source.playOnAwake = false;
            source.volume = 0f;
            voices.Add(new Voice { Source = source, Track = track });
        }

        void Fade(Voice voice)
        {
            bool isMusic = voice.Track.clip == music, plays = isMusic || voice.Track.clip == ambience;
            // o combate entra depressa e sai devagar
            float seconds = fighting ? FightFadeSeconds : FadeSeconds;
            voice.Level = Mathf.MoveTowards(voice.Level, plays ? 1f : 0f, Time.unscaledDeltaTime / seconds);
            voice.Source.volume = voice.Level * voice.Track.volume * (isMusic ? GameSettings.MasterVolume * GameSettings.MusicVolume : plays || voice.Level > 0f ? VolumeOf(voice) : 0f);
            if (voice.Level <= 0f)
            {
                if (voice.Source.isPlaying) voice.Source.Pause();
            }
            else if (!voice.Source.isPlaying)
            {
                if (voice.Source.time > 0f) voice.Source.UnPause();
                if (!voice.Source.isPlaying) voice.Source.Play();
            }
        }

        // quem está saindo pode ter sido música ou ambiente
        float VolumeOf(Voice voice) => voice.Track.clip == fallbackAmbience.clip || Array.Exists(zones, z => z.ambienceByDay.clip == voice.Track.clip || z.ambienceByNight.clip == voice.Track.clip) ? GameSettings.MasterVolume * GameSettings.AmbienceVolume : GameSettings.MasterVolume * GameSettings.MusicVolume;
    }
}
