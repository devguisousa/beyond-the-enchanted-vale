using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.Shop
{
    /// <summary>Abre a banca quando a conversa termina. À noite, a conversa não conta e a banca fica fechada.</summary>
    [RequireComponent(typeof(DialogueTrigger))]
    public sealed class ShopKeeper : MonoBehaviour
    {
        [SerializeField] ShopData shop;
        [SerializeField] ShopWindow window;

        void OnEnable() => GetComponent<DialogueTrigger>().Finished += OpenShop;
        void OnDisable() => GetComponent<DialogueTrigger>().Finished -= OpenShop;

        void OpenShop(PlayerController player, bool isMeeting)
        {
            if (isMeeting) window.Open(shop, player);
        }
    }
}
