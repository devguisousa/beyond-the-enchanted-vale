using System;
using EnchantedVale.Player;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.World
{
    /// <summary>Faz o relógio andar na cena. Para durante conversas e com o inventário aberto.</summary>
    [DefaultExecutionOrder(-50)]
    public sealed class GameTime : MonoBehaviour
    {
        [SerializeField] PlayerController player;
        [Tooltip("Segundos reais por hora de jogo.")]
        [SerializeField] float secondsPerHour = 30f;
        [SerializeField] float startHour = 8f;

        public GameClock Clock { get; private set; }
        public float SecondsPerHour => secondsPerHour;
        /// <summary>Durante uma festa, o relógio só anda quando a cena manda.</summary>
        public bool IsHeld { get; set; }
        /// <summary>Por que não dá para dormir enquanto o relógio espera.</summary>
        public string Excuse { get; set; }
        public event Action<int> DayStarted;

        void Awake() => Clock = new GameClock(startHour);

        void Update()
        {
            if (player.IsLocked || IsHeld) return;
            Advance(Time.deltaTime / secondsPerHour * 60f);
            // provisório, para testar: N adianta uma hora
            if (Keyboard.current != null && Keyboard.current.nKey.wasPressedThisFrame) Advance(60f);
        }

        public void SleepUntilMorning()
        {
            Clock.SkipToMorning();
            DayStarted?.Invoke(Clock.Day);
        }

        void Advance(float minutes)
        {
            int newDays = Clock.Advance(minutes);
            for (int i = newDays - 1; i >= 0; i--) DayStarted?.Invoke(Clock.Day - i);
        }
    }
}
