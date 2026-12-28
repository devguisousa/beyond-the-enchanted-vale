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
        const float ArriveDistance = 0.05f, Acceleration = 5f;
        const double JumpMinutes = 30; // dormir, carregar ou adiantar a hora

        [SerializeField] CharacterView view;
        [SerializeField] DialogueTrigger talker;
        [SerializeField] PlayerController player;
        [SerializeField] PatrolStop[] stops;
        [SerializeField] float speed = 1.06f;
        [SerializeField] float noticeDistance = 1.8f;
        [SerializeField] float stepCloser = 1.2f;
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
        Vector2 post, meetingPoint;
        bool approaching, returning;

        public bool IsInside { get; private set; }
        /// <summary>De quão longe percebe o herói; quem gosta dele nota antes.</summary>
        public float NoticeDistance { get => noticeDistance; set => noticeDistance = value; }
        public DialogueTrigger Talker => talker;
        /// <summary>O lugar de quem não tem rotina, como a Lina em casa. Nulo para quem tem.</summary>
        public Vector2? Post => day == null && stops.Length > 0 ? stops[0].position : null;
        public bool IsTravelling => path.Count > 0;
        public bool IsTalking => talker.IsOpen;
        /// <summary>Em uma cena: o roteiro manda no corpo, e a rotina espera.</summary>
        public bool IsPuppet { get; set; }
        /// <summary>Com quem está de prosa: fica parado, de frente para ele.</summary>
        public NpcController Partner { get; set; }
        /// <summary>Na rua ou em uma sala, sem o herói por perto e sem ir a lugar nenhum.</summary>
        public bool IsFreeToTalk => day != null && !IsInside && !IsTravelling && !approaching && !returning && !NoticesPlayer;
        public bool IsPaused => IsFreeToTalk && route.WaitingAt >= 0;
        /// <summary>Parado no lugar de trabalho, sem ninguém por perto.</summary>
        public bool IsWorking => day != null && !IsInside && !IsTravelling && routine[block].works && Partner == null && route.WaitingAt == 0 && !NoticesPlayer && !returning;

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
            if (IsPuppet) return;
            if (day != null) FollowRoutine();
            if (!IsInside) view.Tick(body.linearVelocity, NoticesPlayer && !approaching ? ToPlayer : Partner != null ? Partner.transform.position - transform.position : body.linearVelocity, Time.deltaTime);
        }

        void FixedUpdate()
        {
            if (IsPuppet) return;
            Vector2 wanted;
            if (IsInside || talker.IsOpen || Partner != null) wanted = Vector2.zero;
            else if (approaching) wanted = StepTo(meetingPoint, ref approaching);
            else if (NoticesPlayer) wanted = Vector2.zero;
            else if (returning) wanted = StepTo(post, ref returning);
            else if (IsTravelling) wanted = Travel();
            else wanted = route.NextVelocity(body.position, Time.fixedDeltaTime);
            // arranca aos poucos; para frear, a rota já reduz a velocidade perto do destino
            bool speedingUp = wanted.sqrMagnitude > body.linearVelocity.sqrMagnitude;
            body.linearVelocity = speedingUp ? Vector2.MoveTowards(body.linearVelocity, wanted, Acceleration * Time.fixedDeltaTime) : wanted;
        }

        /// <summary>Dá uns passos na direção do herói, se o caminho estiver livre. Depois volta para onde estava.</summary>
        public void Approach()
        {
            if (IsTravelling || IsInside || approaching || returning) return;
            float distance = ToPlayer.magnitude;
            float walk = Mathf.Min(stepCloser, distance - 1.1f);
            if (walk < 0.3f) return;
            var direction = ToPlayer / distance;
            foreach (var hit in Physics2D.CircleCastAll(body.position, 0.2f, direction, walk))
                if (!hit.collider.isTrigger && hit.rigidbody != body && hit.transform != player.transform) return;
            post = body.position;
            meetingPoint = post + direction * walk;
            approaching = returning = true;
        }

        Vector2 StepTo(Vector2 point, ref bool walking)
        {
            var offset = point - body.position;
            float distance = offset.magnitude;
            if (distance > ArriveDistance) return offset / distance * Mathf.Min(speed, distance / Time.fixedDeltaTime);
            walking = false;
            return Vector2.zero;
        }

        void FollowRoutine()
        {
            double minutes = time.Clock.ElapsedMinutes;
            bool jumped = block < 0 || System.Math.Abs(minutes - lastMinutes) > JumpMinutes;
            lastMinutes = minutes;
            if (talker.IsOpen) return;

            int now = day.IndexAt(time.Clock.Hour);
            if (now == block && !jumped) return;
            int before = block;
            block = now;
            var current = routine[block];
            route = new PatrolRoute(current.stops, speed);
            path.Clear();
            approaching = returning = false;
            var destination = current.stops[0].position;
            if (jumped)
            {
                MoveTo(destination);
                SetInside(current.indoors);
                if (current.throughDoor) FaceRoom();
                return;
            }
            SetInside(false);
            if (routine[before].throughDoor) MoveTo(routine[before].door);
            foreach (var point in roads.Graph.FindPath(body.position, current.StreetEnd)) path.Enqueue(point);
        }

        /// <summary>Entrou em uma cena: se estava dentro de casa, aparece.</summary>
        public void StepOut()
        {
            if (IsInside) SetInside(false);
            path.Clear();
            approaching = returning = false;
        }

        /// <summary>A cena acabou: volta a pé para onde a rotina manda. Falso para quem não tem rotina.</summary>
        public bool Resume()
        {
            if (day == null) return false;
            block = day.IndexAt(time.Clock.Hour);
            lastMinutes = time.Clock.ElapsedMinutes;
            route = new PatrolRoute(routine[block].stops, speed);
            path.Clear();
            foreach (var point in roads.Graph.FindPath(body.position, routine[block].StreetEnd)) path.Enqueue(point);
            return true;
        }

        Vector2 Travel()
        {
            var offset = path.Peek() - body.position;
            float distance = offset.magnitude;
            if (distance > ArriveDistance) return offset / distance * Mathf.Min(speed, distance / Time.fixedDeltaTime);
            path.Dequeue();
            if (path.Count > 0) return Vector2.zero;
            if (routine[block].indoors) SetInside(true);
            if (routine[block].throughDoor)
            {
                MoveTo(routine[block].stops[0].position);
                FaceRoom();
            }
            return Vector2.zero;
        }

        /// <summary>Dentro de uma sala, começa de frente para ela, e não para a parede.</summary>
        void FaceRoom() => view.Tick(Vector2.zero, Vector2.down, 0f);

        void MoveTo(Vector2 point)
        {
            body.position = point;
            transform.position = point;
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
