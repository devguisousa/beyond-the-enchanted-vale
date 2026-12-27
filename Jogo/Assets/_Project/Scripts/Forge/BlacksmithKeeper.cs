using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.Forge
{
    /// <summary>Abre a ferraria quando a conversa termina, desde que o ferreiro esteja perto da bigorna e não seja noite.</summary>
    [RequireComponent(typeof(DialogueTrigger))]
    public sealed class BlacksmithKeeper : MonoBehaviour
    {
        const float NearAnvil = 7f;

        [SerializeField] ForgeData forge;
        [SerializeField] ForgeWindow window;
        [SerializeField] Vector2 anvil;

        void OnEnable() => GetComponent<DialogueTrigger>().Finished += OpenForge;
        void OnDisable() => GetComponent<DialogueTrigger>().Finished -= OpenForge;

        void OpenForge(PlayerController player, bool isMeeting)
        {
            if (isMeeting && Vector2.Distance(transform.position, anvil) < NearAnvil) window.Open(forge, player);
        }
    }
}
