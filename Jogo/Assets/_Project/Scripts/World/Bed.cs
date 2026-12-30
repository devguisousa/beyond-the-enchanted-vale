using EnchantedVale.Story;
using EnchantedVale.Settings;
using EnchantedVale.Combat;
using EnchantedVale.Inner;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Dormir leva à manhã seguinte, devolve vida e energia e salva o jogo.</summary>
    public sealed class Bed : MonoBehaviour, IInteractable
    {
        [SerializeField] GameTime time;
        [SerializeField] ScreenFader fader;
        [SerializeField] SaveManager saves;
        [SerializeField] SpriteRenderer prompt;
        [SerializeField] SceneDirector director;

        const string FirstNight = "primeira_noite", Seen = "Cena:";

        public Vector2 Position => transform.position;

        void Awake() => prompt.enabled = false;

        public string HintFor(PlayerController player) => "Dormir até amanhecer";
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (time.IsHeld)
            {
                player.Inventory.Warn(time.Excuse);
                return;
            }
            // na história, a primeira noite na casa não passa em branco
            if (GameSession.IsStory && GameSettings.Scenes && !player.Story.Has(Seen + FirstNight))
            {
                player.Story.Add(Seen + FirstNight);
                director.Play(FirstNight, () => Sleep(player));
                return;
            }
            var quests = FindFirstObjectByType<QuestLog>();
            if (quests != null && quests.TrySleep()) return;
            if (quests != null && quests.HourToWait() is { } hour)
            {
                director.Choose(new[] { ($"Descansar até as {hour:0} horas.", "espera"), ("Dormir até amanhã.", "dorme"), ("Levantar.", "nada") }, id =>
                {
                    if (id == "dorme") LieDown(player);
                    if (id == "espera") Rest(player, hour);
                });
                return;
            }
            LieDown(player);
        }

        /// <summary>Uma noite comum, a não ser que algo pese: aí vem o pesadelo antes.</summary>
        void LieDown(PlayerController player)
        {
            var mind = FindFirstObjectByType<InnerLife>();
            if (mind == null || !mind.TryDream(() => Sleep(player))) Sleep(player);
        }

        void Rest(PlayerController player, float hour)
        {
            player.Lock();
            fader.FadeThrough(() =>
            {
                time.Clock.SetHour(hour);
                return $"{hour:00}:00";
            }, player.Unlock);
        }

        void Sleep(PlayerController player)
        {
            player.Lock();
            fader.FadeThrough(() =>
            {
                player.Mind.SleptHome = true;
                time.SleepUntilMorning();
                player.GetComponent<HeroCombat>().Vitals.Restore();
                if (!GameSession.IsSaved) return $"Dia {time.Clock.Day}";
                bool saved = saves.Save();
                return $"Dia {time.Clock.Day}\n" + (saved ? "Jogo salvo" : "Não foi possível salvar");
            }, player.Unlock);
        }
    }
}
