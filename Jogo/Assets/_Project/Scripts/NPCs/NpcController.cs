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
        const float ArriveDistance = 0.05f, Acceleration = 5f, MakeRoomSpeed = 2.2f, LongestErrand = 32f;
        // forçando a passagem por este tempo, o herói atravessa, e só volta a esbarrar depois de se afastar
        const float PushSeconds = 0.3f, PushAngle = 65f, PastDistance = 0.9f, WithHero = 2.6f;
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

        [Tooltip("Opcional: a rotina só vale entre estas duas marcas da história. Fora disso, fica no lugar de sempre, como a Lina em casa.")]
        [SerializeField] string routineFrom, routineUntil;
        [Tooltip("Um acontecimento do vilarejo prende a pessoa em casa, desta marca até qualquer uma das outras.")]
        [SerializeField] string keptInFrom = "";
        [SerializeField] string[] keptInUntil = System.Array.Empty<string>();
        [Tooltip("O que sai para fazer no meio do dia, antes de voltar ao lugar dele.")]
        [SerializeField] Errand[] errands;

        /// <summary>Para os testes: ninguém sai do lugar da rotina.</summary>
        public static bool StaysPut { get; set; }

        readonly Queue<Vector2> path = new();
        Errand? errand;
        int lastErrand = -1;
        float errandEnd, nextErrand, nextGlance;
        Vector2 glance;
        Rigidbody2D body;
        float pushed;
        bool letsThrough;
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
        public Vector2? Post => !HasDay && stops.Length > 0 ? stops[0].position : null;
        /// <summary>Mora com o herói: a rotina depende da história, e ela nunca some nem aparece à vista dele.</summary>
        public bool IsFamily => !string.IsNullOrEmpty(routineFrom);
        bool HasDay => day != null && (!IsFamily || Saving.GameSession.IsStory && player.Story.Has(routineFrom) && !player.Story.Has(routineUntil));
        public bool IsTravelling => path.Count > 0;
        public bool IsTalking => talker.IsOpen;
        /// <summary>Em uma cena: o roteiro manda no corpo, e a rotina espera.</summary>
        public bool IsPuppet
        {
            get => isPuppet;
            set
            {
                isPuppet = value;
                // sem isto, o último passo que ele deu continuaria para sempre, e ele escorregaria para longe
                if (value && body != null) body.linearVelocity = Vector2.zero;
            }
        }
        bool isPuppet;
        /// <summary>Há uma cena, e ele não é dela: não passeia, e só anda para abrir espaço.</summary>
        public bool IsExtra { get; set; }
        bool isAway;
        /// <summary>Com quem está de prosa: fica parado, de frente para ele.</summary>
        public NpcController Partner { get; set; }
        /// <summary>Na rua ou em uma sala, sem o herói por perto e sem ir a lugar nenhum.</summary>
        public bool IsFreeToTalk => HasDay && block >= 0 && !IsInside && !IsTravelling && !approaching && !returning && !NoticesPlayer;
        public bool IsPaused => IsFreeToTalk && (errand != null || route.WaitingAt >= 0);
        /// <summary>Saiu para resolver alguma coisa e ainda não voltou.</summary>
        public bool IsOnErrand => errand != null;
        /// <summary>Parado no lugar de trabalho, sem ninguém por perto.</summary>
        public bool IsWorking => HasDay && block >= 0 && !IsInside && !IsTravelling && routine[block].works && errand == null && Partner == null && route.WaitingAt == 0 && !NoticesPlayer && !returning;

        void Awake()
        {
            body = GetComponent<Rigidbody2D>();
            route = new PatrolRoute(stops, speed);
            if (routine.Length > 0) day = new DailyRoutine(routine);
            nextErrand = Time.time + Random.Range(8f, 70f);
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
            if (HasDay) FollowRoutine();
            else if (block >= 0) StayHome();
            if (!IsExtra && !talker.IsOpen) MindErrands();
            if (!IsInside) view.Tick(body.linearVelocity, NoticesPlayer && !approaching ? ToPlayer : Partner != null ? Partner.transform.position - transform.position : LookAround(), Time.deltaTime);
        }

        /// <summary>Andando, olha para onde vai. Parado, de vez em quando repara em outra coisa.</summary>
        Vector2 LookAround()
        {
            if (body.linearVelocity.sqrMagnitude > 0.01f)
            {
                glance = Vector2.zero;
                nextGlance = Time.time + Random.Range(2.5f, 6f);
                return body.linearVelocity;
            }
            if (errand is { } here && !IsTravelling) return here.look;
            if (!HasDay || Time.time < nextGlance) return glance;
            nextGlance = Time.time + Random.Range(3f, 8f);
            // quase sempre de frente ou de lado; de costas para a rua, só andando
            return glance = Random.value < 0.45f ? Vector2.down : Random.value < 0.5f ? Vector2.left : Vector2.right;
        }

        void MindErrands()
        {
            if (!HasDay || block < 0) return;
            if (errand != null)
            {
                if (IsTravelling || returning || Time.time < errandEnd || Partner != null) return;
                // terminou: volta pelas ruas ao lugar dele
                SetInside(false);
                errand = null;
                nextErrand = Time.time + Random.Range(35f, 95f);
                route = Wander(routine[block].stops);
                foreach (var point in roads.Graph.FindPath(body.position, routine[block].StreetEnd)) path.Enqueue(point);
                return;
            }
            if (StaysPut || errands.Length == 0 || Time.time < nextErrand || routine[block].indoors || routine[block].throughDoor || !IsPaused || route.WaitingAt != 0) return;
            nextErrand = Time.time + Random.Range(20f, 45f);
            int pick = Random.Range(0, errands.Length);
            if (pick == lastErrand) pick = (pick + 1) % errands.Length;
            var going = roads.Graph.FindPath(body.position, errands[pick].position);
            if (!HasTimeFor(going, errands[pick].stay)) return;
            lastErrand = pick;
            errand = errands[pick];
            foreach (var point in going) path.Enqueue(point);
        }

        /// <summary>Dá para ir e voltar antes do próximo compromisso?</summary>
        bool HasTimeFor(List<Vector2> way, float stay)
        {
            float length = Vector2.Distance(body.position, way[0]);
            for (int i = 1; i < way.Count; i++) length += Vector2.Distance(way[i - 1], way[i]);
            float until = routine[(block + 1) % routine.Length].fromHour - time.Clock.Hour;
            if (until < 0f) until += 24f;
            return length <= LongestErrand && (2f * length / speed + stay) * 1.2f < until * time.SecondsPerHour;
        }

        /// <summary>Fica bastante no lugar principal e só às vezes dá uma volta por perto. Nunca o mesmo tempo duas vezes.</summary>
        PatrolRoute Wander(PatrolStop[] places) => new(places, speed, i => places[i].wait * (i == 0 ? Random.Range(3f, 6f) : Random.Range(1.2f, 2.6f)));

        /// <summary>Ninguém prende o herói em uma porta ou rua estreita.</summary>
        void OnCollisionStay2D(Collision2D touch)
        {
            if (touch.transform != player.transform) return;
            bool pushing = player.MoveInput.sqrMagnitude > 0.1f && Vector2.Angle(player.MoveInput, -ToPlayer) < PushAngle;
            pushed = pushing ? pushed + Time.fixedDeltaTime : 0f;
            if (pushed >= PushSeconds) LetThrough(true);
        }

        void LetThrough(bool open)
        {
            pushed = 0f;
            letsThrough = open;
            Physics2D.IgnoreCollision(GetComponent<Collider2D>(), player.GetComponent<Collider2D>(), open);
        }

        void FixedUpdate()
        {
            if (letsThrough && ToPlayer.sqrMagnitude > PastDistance * PastDistance) LetThrough(false);
            if (IsPuppet) return;
            Vector2 wanted;
            if (IsInside || talker.IsOpen || Partner != null) wanted = Vector2.zero;
            else if (approaching) wanted = StepTo(meetingPoint, ref approaching, IsExtra ? MakeRoomSpeed : speed);
            // o herói está parado com ele: conversa, gesto, loja ou ferraria. Ninguém vai embora no meio
            else if (IsExtra || player.IsLocked && ToPlayer.sqrMagnitude < WithHero * WithHero) wanted = Vector2.zero;
            else if (NoticesPlayer) wanted = Vector2.zero;
            else if (returning) wanted = StepTo(post, ref returning, speed);
            else if (IsTravelling) wanted = Travel();
            else if (errand != null) wanted = Vector2.zero;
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
            if (!IsClear(direction, walk)) return;
            post = body.position;
            meetingPoint = post + direction * walk;
            approaching = returning = true;
        }

        bool IsClear(Vector2 direction, float walk)
        {
            foreach (var hit in Physics2D.CircleCastAll(body.position, 0.2f, direction, walk))
                if (!hit.collider.isTrigger && hit.rigidbody != body && hit.transform != player.transform) return false;
            return true;
        }

        /// <summary>Está no meio de uma cena: vai a pé ao lugar livre mais perto. Volta quando ela acabar.</summary>
        public void MakeRoom(System.Predicate<Vector2> crowds)
        {
            if (IsInside || approaching || !crowds(body.position)) return;
            for (float walk = 0.8f; walk <= 4f; walk += 0.4f)
                for (int turn = 0; turn < 12; turn++)
                {
                    float angle = turn * Mathf.PI / 6f;
                    var direction = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle));
                    if (crowds(body.position + direction * walk) || !IsClear(direction, walk)) continue;
                    if (!returning) post = body.position;
                    meetingPoint = body.position + direction * walk;
                    approaching = returning = true;
                    return;
                }
        }

        Vector2 StepTo(Vector2 point, ref bool walking, float speed)
        {
            var offset = point - body.position;
            float distance = offset.magnitude;
            if (distance > ArriveDistance) return offset / distance * Mathf.Min(speed, distance / Time.fixedDeltaTime);
            walking = false;
            return Vector2.zero;
        }

        bool IsKeptIn => keptInFrom.Length > 0 && player.Story.Has(keptInFrom) && !System.Array.Exists(keptInUntil, player.Story.Has);
        int BlockNow() => IsKeptIn ? System.Array.FindLastIndex(routine, b => b.indoors) : day.IndexAt(time.Clock.Hour);

        void FollowRoutine()
        {
            double minutes = time.Clock.ElapsedMinutes;
            bool jumped = block < 0 || System.Math.Abs(minutes - lastMinutes) > JumpMinutes;
            lastMinutes = minutes;
            if (talker.IsOpen) return;

            int now = BlockNow();
            if (now == block && (!jumped || IsFamily)) return;
            if (IsFamily && (InSight(body.position) || block < 0 && InSight(routine[now].stops[0].position))) return;
            int before = block;
            block = now;
            var current = routine[block];
            route = Wander(current.stops);
            errand = null;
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

        const float SightDistance = 13f, SameMap = 30f;
        bool InSight(Vector2 place) => Vector2.Distance(place, player.transform.position) < SightDistance;

        /// <summary>A história fechou a rotina: volta para casa, fora da vista.</summary>
        void StayHome()
        {
            if (InSight(body.position) && Vector2.Distance(body.position, stops[0].position) > SameMap) return;
            block = -1;
            path.Clear();
            route = new PatrolRoute(stops, speed);
            if (Vector2.Distance(body.position, stops[0].position) > SameMap) MoveTo(stops[0].position);
        }

        /// <summary>Depois de uma cena, fica no mapa em que a cena a deixou. A rotina a leva embora quando o herói se afastar.</summary>
        void StayAround()
        {
            errand = null;
            path.Clear();
            approaching = returning = false;
            lastMinutes = time.Clock.ElapsedMinutes;
            int here = -1;
            for (int i = 0; i < routine.Length; i++)
                if (Vector2.Distance(body.position, routine[i].stops[0].position) < SameMap && (here < 0 || i == day.IndexAt(time.Clock.Hour))) here = i;
            block = here;
            if (here < 0) return; // em um mapa que não é da rotina: espera o herói sair de perto
            route = Wander(routine[here].stops);
            if (routine[here].throughDoor) return;
            WalkBack(routine[here].StreetEnd);
        }

        /// <summary>A cena pode ter deixado a pessoa fora da rua: até a primeira esquina, dá a volta no que houver no meio.</summary>
        void WalkBack(Vector2 to)
        {
            var streets = roads.Graph.FindPath(body.position, to);
            foreach (var point in Story.WayFinder.Route(body.position, streets[0])) path.Enqueue(point);
            for (int i = 1; i < streets.Count; i++) path.Enqueue(streets[i]);
        }

        /// <summary>Entrou em uma cena: se estava dentro de casa, aparece.</summary>
        public void StepOut()
        {
            SetAway(false);
            if (IsInside) SetInside(false);
            errand = null;
            path.Clear();
            approaching = returning = false;
        }

        /// <summary>A cena acabou: volta a pé para onde a rotina manda. Falso para quem não tem rotina.</summary>
        public bool Resume()
        {
            if (!HasDay) return false;
            if (IsFamily)
            {
                StayAround();
                return true;
            }
            block = BlockNow();
            lastMinutes = time.Clock.ElapsedMinutes;
            route = Wander(routine[block].stops);
            errand = null;
            path.Clear();
            WalkBack(routine[block].StreetEnd);
            return true;
        }

        Vector2 Travel()
        {
            var offset = path.Peek() - body.position;
            float distance = offset.magnitude;
            if (distance > ArriveDistance) return offset / distance * Mathf.Min(speed, distance / Time.fixedDeltaTime);
            path.Dequeue();
            if (path.Count > 0) return Vector2.zero;
            if (errand is { } reached)
            {
                errandEnd = Time.time + reached.stay * Random.Range(0.8f, 1.5f);
                if (reached.enters) SetInside(true);
                return Vector2.zero;
            }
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
            Show();
        }

        /// <summary>Não está em lugar nenhum enquanto a cena quiser um vilarejo vazio. A rotina espera.</summary>
        public void SetAway(bool value)
        {
            if (isAway == value) return;
            isAway = value;
            Show();
        }

        void Show()
        {
            bool visible = !IsInside && !isAway;
            GetComponent<SpriteRenderer>().enabled = visible;
            GetComponent<Collider2D>().enabled = visible;
            transform.Find("Shadow").gameObject.SetActive(visible);
        }
    }
}
