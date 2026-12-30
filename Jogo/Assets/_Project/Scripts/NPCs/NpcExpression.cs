using EnchantedVale.Characters;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using EnchantedVale.World;
using UnityEngine;

namespace EnchantedVale.NPCs
{
    /// <summary>
    /// O jeito de cada morador: gesto de trabalho, reação ao ver o herói e balões de emoção.
    /// Não decide para onde ele vai; só observa o NpcController.
    /// </summary>
    [RequireComponent(typeof(NpcController))]
    public sealed class NpcExpression : MonoBehaviour
    {
        const float WorkFps = 13f, ReactionFps = 17f, BubbleSeconds = 1.7f;
        const int ReactionFrames = 16;
        static readonly float[] NoticeDistances = { 1.6f, 1.9f, 2.7f, 3.6f };
        const float GreetAgain = 25f, BumpDistance = 0.62f, BumpSeconds = 0.8f;

        [SerializeField] CharacterView view;
        [SerializeField] PlayerController player;
        [SerializeField] GameTime time;
        [SerializeField] SpriteRenderer bubble;
        [SerializeField] Sprite[] work;
        [Tooltip("Oito quadros para cada nível de relação, do desconhecido ao mais próximo.")]
        [SerializeField] Sprite[] reactions;
        [Header("Balões")]
        [Tooltip("Um para cada nível de relação.")]
        [SerializeField] Sprite[] greetings;
        [SerializeField] Sprite lateGreeting;
        [SerializeField] Sprite bumped;
        [SerializeField] Sprite gotCloser;
        [SerializeField] Sprite[] thoughts;

        NpcController npc;
        PlayerInteractor interactor;
        Vector3 bubblePlace;
        float reactionStart = -1f, bubbleUntil, bubbleStart, nextGreeting, nextThought, touching, workPhase;
        bool wasNear, gesturing;
        RelationLevel level;

        public NpcController Npc => npc;
        public bool IsReacting => reactionStart >= 0f;
        public bool IsShowingBubble => bubble.enabled;
        public Sprite Emotion => bubble.sprite;
        public RelationLevel Level => level;

        void Awake()
        {
            npc = GetComponent<NpcController>();
            bubblePlace = bubble.transform.localPosition;
            bubble.enabled = false;
            nextThought = Time.time + Random.Range(4f, 14f);
            workPhase = Random.value * 16f;
            npc.Talker.GotCloser += CelebrateSoon;
            if (TryGetComponent(out GiftReceiver gifts)) gifts.Received += ShowTaste;
            if (TryGetComponent(out GestureReceiver gestures)) gestures.Received += ShowFeeling;
            if (TryGetComponent(out Companionship company)) company.Kept += gained => Say(gained ? gotCloser : greetings[(int)RelationLevel.Friend]);
        }

        void OnDestroy() => npc.Talker.GotCloser -= CelebrateSoon;

        void Start()
        {
            interactor = player.GetComponent<PlayerInteractor>();
            player.Relations.Ensure(npc.Talker.Dialogue.Id, npc.Talker.Dialogue.StartingRelation);
        }

        /// <summary>A tecla de uma porta ou de um objeto ao lado fica legível: o balão espera.</summary>
        bool CoversKey()
        {
            if (interactor.TargetPosition is not { } target || (target - npc.Talker.Position).sqrMagnitude < 0.01f) return false;
            Vector2 offset = (Vector2)transform.position + (Vector2)bubblePlace - target;
            return Mathf.Abs(offset.x) < 1.1f && offset.y is > 0.3f and < 3f;
        }

        void CelebrateSoon() => Say(gotCloser);

        void ShowFeeling(Relations.Gesture gesture, bool welcome)
        {
            Say(!welcome ? bumped : gesture == Relations.Gesture.Hug ? gotCloser : greetings[(int)RelationLevel.Friend]);
            if (!welcome || reactions.Length == 0) return;
            // um abraço aceito é devolvido de braços abertos
            if (gesture == Relations.Gesture.Hug) level = RelationLevel.Close;
            reactionStart = Time.time;
        }

        void ShowTaste(GiftTaste taste)
        {
            Say(taste == GiftTaste.Disliked ? bumped : taste == GiftTaste.Loved ? gotCloser : greetings[(int)RelationLevel.Friend]);
            if (taste != GiftTaste.Loved || reactions.Length == 0) return;
            level = RelationLevel.Close; // quem adorou reage como quem é próximo
            reactionStart = Time.time;
        }

        void LateUpdate()
        {
            if (npc.IsInside || npc.IsPuppet || npc.IsExtra)
            {
                bubble.enabled = false;
                StopGesture();
                return;
            }
            Notice();
            ShowBubble();
            Gesture();
        }

        void Notice()
        {
            if (!IsReacting) level = player.Relations.LevelOf(npc.Talker.Dialogue.Id);
            // magoado, finge que não viu
            npc.NoticeDistance = player.Relations.IsHurt(npc.Talker.Dialogue.Id) ? 0f : NoticeDistances[(int)level];
            bool near = npc.NoticesPlayer && !npc.IsTravelling;
            if (near && !wasNear && !npc.IsTalking && Time.time > nextGreeting)
            {
                nextGreeting = Time.time + GreetAgain;
                // à noite, só quem já é amigo se alegra ao ver o herói
                bool late = time.Clock.Hour is >= 17f or < 6f;
                Say(late && level < RelationLevel.Friend ? lateGreeting : greetings[(int)level]);
                if (reactions.Length > 0) reactionStart = Time.time;
                if (level == RelationLevel.Close) npc.Approach();
            }
            wasNear = near;

            // encostar e continuar encostado incomoda
            bool close = !npc.IsTalking && ((Vector2)(player.transform.position - transform.position)).sqrMagnitude < BumpDistance * BumpDistance;
            touching = close ? touching + Time.deltaTime : 0f;
            if (touching > BumpSeconds)
            {
                touching = -6f;
                Say(bumped);
            }
            if (npc.IsWorking && thoughts.Length > 0 && Time.time > nextThought)
            {
                nextThought = Time.time + Random.Range(9f, 22f);
                Say(thoughts[Random.Range(0, thoughts.Length)]);
            }
        }

        /// <summary>A vez dele em uma prosa entre vizinhos.</summary>
        public void Chat()
        {
            int pick = Random.Range(0, thoughts.Length + 2);
            Say(pick < thoughts.Length ? thoughts[pick] : greetings[(int)RelationLevel.Acquaintance + pick - thoughts.Length]);
        }

        void Say(Sprite emotion)
        {
            bubble.sprite = emotion;
            bubbleStart = Time.time;
            bubbleUntil = Time.time + BubbleSeconds;
        }

        void ShowBubble()
        {
            bubble.enabled = Time.time < bubbleUntil && !npc.IsTalking && !CoversKey();
            if (!bubble.enabled) return;
            // sobe dois pixels ao aparecer
            float rise = Mathf.Min(1f, (Time.time - bubbleStart) / 0.15f);
            bubble.transform.localPosition = bubblePlace + Vector3.down * (Mathf.Round((1f - rise) * 3f) / 32f);
        }

        void Gesture()
        {
            if (IsReacting)
            {
                int frame = (int)((Time.time - reactionStart) * ReactionFps);
                if (frame < ReactionFrames && !npc.IsTalking)
                {
                    Play(reactions[(int)level * ReactionFrames + frame]);
                    return;
                }
                reactionStart = -1f;
            }
            if (npc.IsWorking && work.Length > 0) Play(work[(int)(Time.time * WorkFps + workPhase) % work.Length]);
            else StopGesture();
        }

        void Play(Sprite frame)
        {
            gesturing = true;
            view.Override(frame, mirrored: false);
        }

        void StopGesture()
        {
            if (!gesturing) return;
            gesturing = false;
            view.ClearOverride();
        }
    }
}
