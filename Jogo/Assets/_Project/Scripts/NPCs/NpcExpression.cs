using EnchantedVale.Characters;
using EnchantedVale.Player;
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
        const float WorkFps = 7f, ReactionFps = 9f, BubbleSeconds = 1.7f;
        const float GreetAgain = 25f, BumpDistance = 0.62f, BumpSeconds = 0.8f;

        [SerializeField] CharacterView view;
        [SerializeField] PlayerController player;
        [SerializeField] GameTime time;
        [SerializeField] SpriteRenderer bubble;
        [SerializeField] Sprite[] work;
        [SerializeField] Sprite[] reaction;
        [Header("Balões")]
        [SerializeField] Sprite greeting;
        [SerializeField] Sprite lateGreeting;
        [SerializeField] Sprite bumped;
        [SerializeField] Sprite[] thoughts;

        NpcController npc;
        Vector3 bubblePlace;
        float reactionStart = -1f, bubbleUntil, bubbleStart, nextGreeting, nextThought, touching, workPhase;
        bool wasNear, gesturing;

        public bool IsReacting => reactionStart >= 0f;
        public bool IsShowingBubble => bubble.enabled;

        void Awake()
        {
            npc = GetComponent<NpcController>();
            bubblePlace = bubble.transform.localPosition;
            bubble.enabled = false;
            nextThought = Time.time + Random.Range(4f, 14f);
            workPhase = Random.value * 8f;
        }

        void LateUpdate()
        {
            if (npc.IsInside)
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
            bool near = npc.NoticesPlayer && !npc.IsTravelling;
            if (near && !wasNear && !npc.IsTalking && Time.time > nextGreeting)
            {
                nextGreeting = Time.time + GreetAgain;
                Say(time.Clock.Hour is >= 17f or < 6f ? lateGreeting : greeting);
                if (reaction.Length > 0) reactionStart = Time.time;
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

        void Say(Sprite emotion)
        {
            bubble.sprite = emotion;
            bubbleStart = Time.time;
            bubbleUntil = Time.time + BubbleSeconds;
        }

        void ShowBubble()
        {
            bubble.enabled = Time.time < bubbleUntil && !npc.IsTalking;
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
                if (frame < reaction.Length && !npc.IsTalking)
                {
                    Play(reaction[frame]);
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
