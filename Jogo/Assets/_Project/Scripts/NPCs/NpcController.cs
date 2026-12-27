using EnchantedVale.Characters;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>Passeia pela rota; quando o jogador chega perto ou conversa, para e olha para ele.</summary>
    [RequireComponent(typeof(Rigidbody2D))]
    public sealed class NpcController : MonoBehaviour
    {
        [SerializeField] CharacterView view;
        [SerializeField] DialogueTrigger talker;
        [SerializeField] PlayerController player;
        [SerializeField] PatrolStop[] stops;
        [SerializeField] float speed = 1.06f;
        [SerializeField] float noticeDistance = 1.8f;

        Rigidbody2D body;
        PatrolRoute route;

        void Awake()
        {
            body = GetComponent<Rigidbody2D>();
            route = new PatrolRoute(stops, speed);
        }

        bool NoticesPlayer => talker.IsOpen || ToPlayer.sqrMagnitude < noticeDistance * noticeDistance;
        Vector2 ToPlayer => player.transform.position - transform.position;

        void Update() =>
            view.Tick(body.linearVelocity, NoticesPlayer ? ToPlayer : body.linearVelocity, Time.deltaTime);

        void FixedUpdate() =>
            body.linearVelocity = NoticesPlayer ? Vector2.zero : route.NextVelocity(body.position, Time.fixedDeltaTime);
    }
}
