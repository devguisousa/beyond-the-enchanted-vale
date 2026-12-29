using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Shop;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>O baú do pai. Depois que a história o esvazia, guarda o que o herói quiser. No modo de teste, já começa livre.</summary>
    public sealed class HomeChest : MonoBehaviour, IInteractable
    {
        public const int Capacity = 32;

        [Tooltip("A cena que deixa o baú livre.")]
        [SerializeField] string mark;
        [Tooltip("O exame do baú trancado, que sai quando ele fica livre.")]
        [SerializeField] GameObject locked;
        [SerializeField] SpriteRenderer prompt;
        [SerializeField] PlayerController player;

        StorageWindow window;

        public Inventory Items { get; } = new(Capacity);
        public Vector2 Position => transform.position;
        bool IsFree => !GameSession.IsStory || player.Story.Has(mark);

        void Awake() => prompt.enabled = false;
        void Start() => window = FindFirstObjectByType<StorageWindow>();

        void Update()
        {
            // nunca no meio da cena que começou nele
            if (locked.activeSelf == IsFree && player.CanAct) locked.SetActive(!IsFree);
        }

        public string HintFor(PlayerController player) => IsFree && !locked.activeSelf ? "Guardar" : null;
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (HintFor(player) == null) return;
            SoundPlayer.Play(Sfx.Chest);
            window.Open(Items, player);
        }
    }
}
