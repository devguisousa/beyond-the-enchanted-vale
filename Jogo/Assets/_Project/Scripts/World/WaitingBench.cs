using System.Collections.Generic;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Story;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Sentar e deixar o tempo passar. Nunca atravessa a noite: para isso existe a cama.</summary>
    public sealed class WaitingBench : MonoBehaviour, IInteractable
    {
        const float LastHour = 22f;

        [SerializeField] GameTime time;
        [SerializeField] ScreenFader fader;
        [SerializeField] SceneDirector director;
        [SerializeField] SpriteRenderer prompt;

        public Vector2 Position => transform.position;
        void Awake() => prompt.enabled = false;
        public string HintFor(PlayerController player) => "Sentar e esperar";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (time.IsHeld)
            {
                player.Inventory.Warn(time.Excuse);
                return;
            }
            float now = time.Clock.Hour;
            var options = new List<(string, string)>();
            if (FindFirstObjectByType<QuestLog>()?.HourToWait() is { } hour) options.Add(($"Esperar até as {hour:0} horas.", (hour - now).ToString(System.Globalization.CultureInfo.InvariantCulture)));
            if (now is >= 6f and < LastHour - 1f) options.Add(("Esperar uma hora.", "1"));
            if (now is >= 6f and < LastHour - 3f) options.Add(("Esperar três horas.", "3"));
            if (options.Count == 0)
            {
                player.Inventory.Warn("Já é tarde.\nMelhor ir para casa.");
                return;
            }
            options.Add(("Levantar.", "0"));
            director.Choose(options.ToArray(), id => Wait(player, float.Parse(id, System.Globalization.CultureInfo.InvariantCulture)));
        }

        void Wait(PlayerController player, float hours)
        {
            if (hours <= 0f) return;
            player.Lock();
            fader.FadeThrough(() =>
            {
                time.Clock.SetHour(time.Clock.Hour + hours);
                return $"{(int)time.Clock.Hour:00}:{(int)(time.Clock.Hour % 1f * 60f):00}";
            }, player.Unlock);
        }
    }
}
