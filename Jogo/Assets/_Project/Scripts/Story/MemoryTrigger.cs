using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.Settings;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>Um objeto que guarda uma lembrança: na primeira vez em que alguém o olha, ela aparece.</summary>
    [RequireComponent(typeof(DialogueTrigger))]
    public sealed class MemoryTrigger : MonoBehaviour
    {
        const string Seen = "Cena:";

        [SerializeField] SceneDirector director;
        [SerializeField] string scene;

        void Awake() => GetComponent<DialogueTrigger>().Finished += Remember;
        void OnDestroy() => GetComponent<DialogueTrigger>().Finished -= Remember;

        void Remember(PlayerController player, bool isMeeting)
        {
            if (!GameSettings.Scenes || player.Story.Has(Seen + scene)) return;
            player.Story.Add(Seen + scene);
            director.Play(scene);
        }
    }
}
