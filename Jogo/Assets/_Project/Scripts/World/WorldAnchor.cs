using EnchantedVale.Player;
using EnchantedVale.UI;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// O que as cenas das regiões precisam da cena principal: herói, relógio e a tela que escurece.
    /// Uma cena não guarda referência a outra, então quem vive em uma região pede aqui ao acordar.
    /// </summary>
    [DefaultExecutionOrder(-300)]
    public sealed class WorldAnchor : MonoBehaviour
    {
        [SerializeField] PlayerController hero;
        [SerializeField] GameTime time;
        [SerializeField] ScreenFader fader;

        static WorldAnchor current;

        public static PlayerController Hero => current.hero;
        public static GameTime Time => current.time;
        public static ScreenFader Fader => current.fader;

        void Awake() => current = this;
    }
}
