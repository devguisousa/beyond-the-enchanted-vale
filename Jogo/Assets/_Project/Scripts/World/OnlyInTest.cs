using EnchantedVale.Saving;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Existe só no modo de teste: some quando a história está sendo jogada.</summary>
    public sealed class OnlyInTest : MonoBehaviour
    {
        void Awake()
        {
            if (GameSession.IsStory) gameObject.SetActive(false);
        }
    }
}
