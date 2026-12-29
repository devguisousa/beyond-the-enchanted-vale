using System;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// As cinco portas do corredor das casas de cura, com seis quartos atrás. O das camas vazias anda: cada vez que alguém entra nele,
    /// ele troca de porta. Na terceira, a saída dá no jardim.
    /// </summary>
    public sealed class CureRooms : MonoBehaviour
    {
        public const string Moving = "vazias", Garden = "jardim", MarkPrefix = "Casas:quarto";
        const int Moves = 3;

        // o que há atrás de cada porta, a cada mudança
        static readonly string[][] Orders =
        {
            new[] { "enfermaria", "botica", Moving, "banho", "criancas" },
            new[] { Moving, "botica", "enfermaria", "banho", "criancas" },
            new[] { "enfermaria", "botica", "banho", "criancas", Moving },
            new[] { "enfermaria", "botica", "banho", Garden, "criancas" },
        };

        [Serializable] struct Room { public string name; public Transform arrival; }

        [SerializeField] Room[] rooms;
        [Tooltip("Em frente a cada porta, do lado do corredor.")]
        [SerializeField] Transform[] fronts;
        [Tooltip("A folha que a luz mostra em cima da porta certa.")]
        [SerializeField] Transform leaf;
        [SerializeField] float leafHeight = 3.1f;

        int cameFrom = -1;

        PlayerController Hero => WorldAnchor.Hero;
        public int Found
        {
            get
            {
                int found = 0;
                while (found < Moves && Hero.Story.Has(MarkPrefix + (found + 1))) found++;
                return found;
            }
        }
        /// <summary>Qual porta dá no quarto que anda ou, no fim, no jardim.</summary>
        public int RightDoor => Array.IndexOf(Orders[Found], Found < Moves ? Moving : Garden);
        public string Behind(int door) => Orders[Found][door];

        void Start() => PlaceLeaf();

        void PlaceLeaf() => leaf.position = fronts[RightDoor].position + Vector3.up * leafHeight;

        public void Enter(int door)
        {
            string room = Behind(door);
            cameFrom = door;
            Go(ArrivalOf(room), Vector2.up, () =>
            {
                if (room == Moving) Hero.Story.Add(MarkPrefix + (Found + 1));
                PlaceLeaf();
            });
        }

        public void Leave(string room)
        {
            if (room == Moving && Found == Moves)
            {
                Go(ArrivalOf(Garden), Vector2.up, null);
                return;
            }
            // jogo carregado já dentro de um quarto: vale a porta em que ele está agora
            int door = cameFrom >= 0 ? cameFrom : Mathf.Max(0, Array.IndexOf(Orders[Found], room));
            Go(fronts[door], Vector2.down, null);
        }

        Transform ArrivalOf(string room) => Array.Find(rooms, r => r.name == room).arrival;

        void Go(Transform place, Vector2 look, Action then)
        {
            Hero.Lock();
            SoundPlayer.Play(Sfx.FarCreak, 0.7f);
            WorldAnchor.Fader.FadeThrough(() =>
            {
                Hero.Teleport(place.position, look);
                then?.Invoke();
                return string.Empty;
            }, Hero.Unlock, quick: true);
        }
    }
}
