using System.Collections.Generic;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Porta entre uma região e um lugar que se explora por dentro, cada um na própria cena. Entra-se por uma e sai-se na que
    /// tem o mesmo nome do outro lado. Um atalho só abre por fora depois de aberto por dentro.
    /// </summary>
    public sealed class PlaceDoor : MonoBehaviour, IInteractable
    {
        static readonly List<PlaceDoor> all = new();

        [SerializeField] string here, to;
        [Tooltip("O nome desta passagem, igual dos dois lados.")]
        [SerializeField] string via;
        [SerializeField] string hint = "Entrar";
        [SerializeField] Transform arrival;
        [SerializeField] Vector2 look = Vector2.up;
        [Tooltip("Sem esta marca, a passagem não aparece por este lado.")]
        [SerializeField] string needs;
        [Tooltip("Passar por este lado guarda esta marca, e abre o outro.")]
        [SerializeField] string opens;
        [SerializeField] SpriteRenderer prompt;

        public Vector2 Position => transform.position;
        public Vector2 Arrival => arrival.position;
        public Vector2 Look => look;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => all.Clear();

        void Awake() => prompt.enabled = false;
        void OnEnable() => all.Add(this);
        void OnDisable() => all.Remove(this);

        public static PlaceDoor Between(string here, string to, string via) => all.Find(d => d.here == here && d.to == to && d.via == via);

        public string HintFor(PlayerController player) => string.IsNullOrEmpty(needs) || player.Story.Has(needs) ? hint : null;
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (!string.IsNullOrEmpty(opens)) player.Story.Add(opens);
            SoundPlayer.Play(Sfx.Door);
            RegionLoader.Travel(here, to, via);
        }
    }
}
