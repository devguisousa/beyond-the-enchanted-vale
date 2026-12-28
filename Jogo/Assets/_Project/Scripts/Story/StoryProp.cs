using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>
    /// Alguém ou alguma coisa que só está ali durante um trecho da história, entre duas marcas: um brinquedo até ser levado,
    /// por exemplo. Ao contrário, esconde durante o trecho: um menino de cama, criaturas que ainda não acordaram.
    /// </summary>
    public sealed class StoryProp : MonoBehaviour
    {
        [Tooltip("A marca que abre o trecho. Vazia: desde o começo.")]
        [SerializeField] string from;
        [Tooltip("A marca que fecha o trecho. Vazia: para sempre.")]
        [SerializeField] string until;
        [SerializeField] bool hides;
        [SerializeField] bool alsoInTest;

        PlayerController player;

        void Start()
        {
            if (!GameSession.IsStory)
            {
                gameObject.SetActive(alsoInTest);
                return;
            }
            player = WorldAnchor.Hero;
            player.Story.Changed += Refresh;
            Refresh();
        }

        void OnDestroy()
        {
            if (player != null) player.Story.Changed -= Refresh;
        }

        void Refresh()
        {
            bool during = (from.Length == 0 || player.Story.Has(from)) && (until.Length == 0 || !player.Story.Has(until));
            gameObject.SetActive(during != hides);
        }
    }
}
