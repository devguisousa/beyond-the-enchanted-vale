using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// A luz que revela, a primeira magia da Morgana. Acompanha o herói por alguns segundos, mostra o que foi escondido e ofusca
    /// as criaturas no instante em que acende. Não precisa de cajado.
    /// </summary>
    public sealed class HeroLight : MonoBehaviour
    {
        public const string Mark = "Magia:luz";
        const float Radius = 5.2f, Seconds = 9f, Energy = 12f, DazzleSeconds = 1.1f, Strength = 1.25f, FadeSpeed = 2.4f;

        static HeroLight current;

        [SerializeField] PlayerController player;
        [SerializeField] HeroCombat combat;
        [SerializeField] Light2D glow;
        [SerializeField] EffectLibrary effects;

        float until;

        public bool Knows => !GameSession.IsStory || player.Story.Has(Mark);
        public bool IsOn => Time.time < until;

        /// <summary>Se a luz do herói alcança este ponto agora.</summary>
        public static bool Reaches(Vector2 point) => current != null && current.IsOn && Vector2.Distance(point, current.transform.position) < Radius;

        void Awake()
        {
            current = this;
            glow.intensity = 0f;
        }

        void Update()
        {
            if (Knows && player.CanAct && KeyMap.Pressed(Command.Light)) Cast();
            glow.intensity = Mathf.MoveTowards(glow.intensity, IsOn ? Strength : 0f, FadeSpeed * Time.deltaTime);
        }

        public bool Cast()
        {
            if (IsOn) return false;
            if (!combat.Vitals.Spend(Energy))
            {
                player.Inventory.Warn("Falta energia.");
                return false;
            }
            until = Time.time + Seconds;
            SoundPlayer.Play(Sfx.ReadyArcane);
            Effect.Play(effects, effects.arcane.readyBurst, transform.position, 21);
            foreach (var enemy in Enemy.Alive)
                if (Vector2.Distance(enemy.transform.position, transform.position) < Radius) enemy.Hold(DazzleSeconds);
            return true;
        }
    }
}
