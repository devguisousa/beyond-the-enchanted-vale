using EnchantedVale.Player;
using EnchantedVale.Saving;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>Peça que só existe na história, até uma marca aparecer: um brinquedo que alguém leva, por exemplo.</summary>
    public sealed class StoryProp : MonoBehaviour
    {
        [SerializeField] PlayerController player;
        [SerializeField] string until;

        void Start()
        {
            if (!GameSession.IsStory)
            {
                gameObject.SetActive(false);
                return;
            }
            player.Story.Changed += Refresh;
            Refresh();
        }

        void OnDestroy()
        {
            if (player != null) player.Story.Changed -= Refresh;
        }

        void Refresh()
        {
            if (player.Story.Has(until)) gameObject.SetActive(false);
        }
    }
}
