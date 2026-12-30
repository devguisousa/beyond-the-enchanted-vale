using System.Collections;
using EnchantedVale.Combat;
using EnchantedVale.Inner;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.Sound
{
    /// <summary>
    /// O lado inquieto do vale. De vez em quando, à noite ou debaixo da terra, tudo se cala e algo é ouvido
    /// ao longe, sem explicação. É raro e baixo: assusta pela dúvida, não pelo volume. Na história, quem decide é a mente dele.
    /// Com pouca vida, o herói ouve o próprio coração.
    /// </summary>
    [RequireComponent(typeof(MusicDirector))]
    public sealed class Unease : MonoBehaviour
    {
        const float FirstWait = 25f, ShortestWait = 45f, LongestWait = 120f;
        const float SilenceBefore = 2.6f, SilenceAfter = 3.5f, Nearest = 4f, Farthest = 7f;
        const float WeakBelow = 0.25f, SlowBeat = 1.15f, FastBeat = 0.7f;

        [SerializeField] HeroCombat hero;

        MusicDirector director;
        PlayerController player;
        float next, nextBeat;
        Sfx last;

        void Awake()
        {
            director = GetComponent<MusicDirector>();
            player = hero.GetComponent<PlayerController>();
            next = Time.time + FirstWait;
        }

        void Update()
        {
            Beat();
            if (Time.time < next) return;
            next = Time.time + Random.Range(ShortestWait, LongestWait);
            if (!director.IsFightOn && !player.IsLocked && player.Mind.AllowsSound && TryHaunt()) player.Mind.Unsettle();
        }

        /// <summary>Faz algo ser ouvido agora, se o lugar e a hora permitirem.</summary>
        public bool TryHaunt()
        {
            var oddities = director.OdditiesHere();
            if (oddities.Length == 0) return false;
            // na história, ele ouve o que combina com o que sente; se nada do lugar combina, ouve o que houver
            if (player.Mind.IsAwake && player.Mind.Strongest is { } feeling && System.Array.FindAll(oddities, o => System.Array.IndexOf(VoicesOf(feeling), o) >= 0) is { Length: > 0 } fitting) oddities = fitting;
            var sound = oddities[Random.Range(0, oddities.Length)];
            // a mesma coisa duas vezes seguidas viraria truque
            if (sound == last) sound = oddities[(System.Array.IndexOf(oddities, sound) + 1) % oddities.Length];
            last = sound;
            StartCoroutine(Haunt(sound));
            return true;
        }

        static Sfx[] VoicesOf(Feeling feeling) => feeling switch
        {
            Feeling.Fear => new[] { Sfx.StepsBehind, Sfx.Breath, Sfx.FarCreak },
            Feeling.Guilt => new[] { Sfx.Whisper, Sfx.FarBell },
            _ => new[] { Sfx.MusicBox, Sfx.FarCry }
        };

        IEnumerator Haunt(Sfx sound)
        {
            director.Hush(SilenceBefore + SilenceAfter);
            yield return new WaitForSeconds(SilenceBefore);
            // vem de trás, ou de lado: nunca de onde ele está olhando
            float turn = Random.Range(100f, 260f);
            Vector2 way = Quaternion.Euler(0f, 0f, turn) * player.LookDirection.normalized;
            SoundPlayer.PlayAt(sound, (Vector2)player.transform.position + way * Random.Range(Nearest, Farthest), 1.6f);
        }

        void Beat()
        {
            float left = hero.Vitals.Health / hero.Vitals.MaxHealth;
            if (left >= WeakBelow || hero.Vitals.IsDown || player.IsLocked || Time.time < nextBeat) return;
            nextBeat = Time.time + Mathf.Lerp(FastBeat, SlowBeat, left / WeakBelow);
            SoundPlayer.Play(Sfx.Heartbeat);
        }
    }
}
