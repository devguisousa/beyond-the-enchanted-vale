using System.Collections.Generic;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>A beira de uma região: basta andar até ela para viajar. Do outro lado, sai-se no portão que aponta para cá.</summary>
    [RequireComponent(typeof(Collider2D))]
    public sealed class RegionGate : MonoBehaviour
    {
        const float RemindEvery = 5f;

        static readonly List<RegionGate> all = new();

        [Tooltip("Em que região este portão fica.")] [SerializeField] string here;
        [Tooltip("Para qual região ele leva.")] [SerializeField] string to;
        [SerializeField] Transform arrival;
        [Tooltip("Para onde olha quem chega por ele.")] [SerializeField] Vector2 inward = Vector2.up;

        PlayerController inside;
        float nextReminder;

        public string Here => here;
        public string To => to;
        public Vector2 Arrival => arrival.position;
        public Vector2 Inward => inward;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear() => all.Clear();

        /// <summary>Voltar para casa sempre pode. Ir mais longe depende de a história ter aberto o caminho.</summary>
        bool IsOpenInStory => to is "vale" or "vila" || inside.Story.Has("Abre:" + to);

        void OnEnable() => all.Add(this);
        void OnDisable() => all.Remove(this);

        public static RegionGate Between(string here, string to) => all.Find(g => g.here == here && g.to == to);

        void OnTriggerEnter2D(Collider2D other)
        {
            if (other.TryGetComponent(out PlayerController player)) inside = player;
        }

        void OnTriggerExit2D(Collider2D other)
        {
            if (inside != null && other.gameObject == inside.gameObject) inside = null;
        }

        void Update()
        {
            if (inside == null || !inside.CanAct) return;
            // na história, as regiões se abrem com os capítulos
            if (GameSession.IsStory && !IsOpenInStory)
            {
                if (Time.time < nextReminder) return;
                nextReminder = Time.time + RemindEvery;
                inside.Inventory.Warn("Longe demais, por enquanto.\nA Lina ficaria sozinha.");
                return;
            }
            inside = null;
            RegionLoader.Travel(here, to);
        }
    }
}
