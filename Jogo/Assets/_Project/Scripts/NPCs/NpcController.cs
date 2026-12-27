using System.Collections.Generic;
using EnchantedVale.Characters;
using EnchantedVale.Dialogue;
using EnchantedVale.Player;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>
    /// Passeia por uma rota; com rotina, muda de lugar conforme a hora e entra em casa.
    /// Quando o jogador chega perto ou conversa, para e olha para ele.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D))]
    public sealed class NpcController : MonoBehaviour
    {
        const float ArriveDistance = 0.05f;
        const double JumpMinutes = 30; // dormir, carregar ou adiantar a hora

        [SerializeField] CharacterView view;
        [SerializeField] DialogueTrigger talker;
        [SerializeField] PlayerController player;
        [SerializeField] PatrolStop[] stops;
        [SerializeField] float speed = 1.06f;
        [SerializeField] float noticeDistance = 1.8f;
        [Header("Rotina, opcional")]
        [SerializeField] RoutineBlock[] routine;
        [SerializeField] RoadMap roads;
        [SerializeField] GameTime time;

        readonly Queue<Vector2> path = new();
        Rigidbody2D body;
        PatrolRoute route;
        DailyRoutine day;
        int block = -1;
        double lastMinutes;

        public bool IsInside { get; private set; }
        public bool IsTravelling => path.Count > 0;
        public bool IsTalking => talker.IsOpen;
        /// <summary>Parado no lugar de trabalho, sem ninguém por perto.</summary>
        public bool IsWorking => day != null && !IsInside && !IsTravelling && routine[block].works && route.WaitingAt == 0 && !NoticesPlayer;

        void Awake()
        {
            body = GetComponent<Rigidbody2D>();
            route = new PatrolRoute(stops, speed);
            if (routine.Length > 0) day = new DailyRoutine(routine);
        }

        Vector2 ToPlayer => player.transform.position - transform.position;

        /// <summary>A caminho de algum lugar, só para se o jogador estiver bem na frente.</summary>
        public bool NoticesPlayer
        {
            get
            {
                float distance = IsTravelling ? 0.7f : noticeDistance;
                return talker.IsOpen || ToPlayer.sqrMagnitude < distance * distance;
            }
        }

        void Update()
        {
            if (day != null) FollowRoutine();
            if (!IsInside) view.Tick(body.linearVelocity, NoticesPlayer ? ToPlayer : body.linearVelocity, Time.deltaTime);
        }

        void FixedUpdate()
        {
            if (IsInside || NoticesPlayer) body.linearVelocity = Vector2.zero;
            else if (IsTravelling) body.linearVelocity = Travel();
            else body.linearVelocity = route.NextVelocity(body.position, Time.fixedDeltaTime);
        }

        void FollowRoutine()
        {
            double minutes = time.Clock.ElapsedMinutes;
            bool jumped = block < 0 || System.Math.Abs(minutes - lastMinutes) > JumpMinutes;
            lastMinutes = minutes;
            if (talker.IsOpen) return;

            int now = day.IndexAt(time.Clock.Hour);
            if (now == block && !jumped) return;
            block = now;
            var current = routine[block];
            route = new PatrolRoute(current.stops, speed);
            path.Clear();
            var destination = current.stops[0].position;
            if (jumped)
            {
                body.position = destination;
                transform.position = destination;
                SetInside(current.indoors);
                return;
            }
            SetInside(false);
            foreach (var point in roads.Graph.FindPath(body.position, destination)) path.Enqueue(point);
        }

        Vector2 Travel()
        {
            var offset = path.Peek() - body.position;
            float distance = offset.magnitude;
            if (distance > ArriveDistance) return offset / distance * Mathf.Min(speed, distance / Time.fixedDeltaTime);
            path.Dequeue();
            if (path.Count == 0 && routine[block].indoors) SetInside(true);
            return Vector2.zero;
        }

        void SetInside(bool inside)
        {
            IsInside = inside;
            GetComponent<SpriteRenderer>().enabled = !inside;
            GetComponent<Collider2D>().enabled = !inside;
            transform.Find("Shadow").gameObject.SetActive(!inside);
        }
    }
}
