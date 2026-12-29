using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Story;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Depois da conversa na carpintaria, o carpinteiro pergunta se é para fazer alguma coisa. Só para quem ele já atendeu.</summary>
    [RequireComponent(typeof(DialogueTrigger))]
    public sealed class CarpenterOrders : MonoBehaviour
    {
        const float NearBench = 7f;

        [SerializeField] SceneDirector director;
        [SerializeField] Vector2 bench;
        [Tooltip("O primeiro serviço dele na história.")]
        [SerializeField] string mark;
        [SerializeField] string scene;

        void OnEnable() => GetComponent<DialogueTrigger>().Finished += Offer;
        void OnDisable() => GetComponent<DialogueTrigger>().Finished -= Offer;

        void Offer(PlayerController player, bool isMeeting)
        {
            if (isMeeting && !director.IsPlaying && player.Story.Has(mark) && Vector2.Distance(transform.position, bench) < NearBench) director.Play(scene);
        }
    }
}
