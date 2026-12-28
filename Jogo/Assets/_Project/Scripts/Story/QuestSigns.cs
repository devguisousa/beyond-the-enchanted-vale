using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Dialogue;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using UnityEngine;

namespace EnchantedVale.Story
{
    /// <summary>
    /// O sinal sobre quem tem algo da missão para o herói: dourado para a história, azul para as secundárias.
    /// Some durante as cenas, dentro de casa e quando outro balão da mesma pessoa está à mostra.
    /// </summary>
    public sealed class QuestSigns : MonoBehaviour
    {
        const float LookEvery = 0.35f, Bob = 1f / 32f, BobSpeed = 3.2f, FarAway = 14f;

        [SerializeField] QuestLog log;
        [SerializeField] SceneDirector director;
        [SerializeField] PlayerController player;
        [SerializeField] SpriteRenderer pattern;
        [SerializeField] Sprite story, side;
        [Tooltip("Altura sobre adultos, crianças, e portas e objetos.")]
        [SerializeField] float overAdult = 2.05f, overChild = 1.75f, overThing = 2.6f;

        sealed class Sign
        {
            public DialogueTrigger Trigger;
            public NpcController Npc;
            public NpcExpression Mood;
            public SpriteRenderer Image;
            public float Height;
            public Calling Now;
        }

        readonly List<Sign> signs = new();
        float next;

        /// <summary>O sinal à mostra sobre alguém agora.</summary>
        public Calling Over(string dialogue) => signs.FirstOrDefault(s => s.Trigger != null && s.Trigger.Dialogue.Id == dialogue && s.Image.enabled)?.Now ?? Calling.None;

        void Start()
        {
            enabled = GameSession.IsStory;
            pattern.enabled = false;
            if (!enabled) return;
            foreach (var trigger in FindObjectsByType<DialogueTrigger>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            {
                if (trigger.Dialogue == null || !log.CanWait(trigger.Dialogue.Id)) continue;
                var npc = trigger.GetComponent<NpcController>();
                var image = Instantiate(pattern, transform);
                image.name = "Sign " + trigger.name;
                signs.Add(new Sign { Trigger = trigger, Npc = npc, Mood = trigger.GetComponent<NpcExpression>(), Image = image, Height = npc == null ? overThing : trigger.Dialogue.Voice > 1.4f ? overChild : overAdult });
            }
        }

        void LateUpdate()
        {
            bool look = Time.time >= next;
            if (look) next = Time.time + LookEvery;
            float bob = Mathf.Round(Mathf.Sin(Time.time * BobSpeed)) * Bob;
            foreach (var sign in signs)
            {
                if (sign.Trigger == null) { sign.Image.enabled = false; continue; } // a região dela foi embora
                Vector2 place = sign.Trigger.transform.position;
                bool near = Vector2.Distance(place, player.transform.position) < FarAway;
                if (look) sign.Now = near ? log.WaitsAt(sign.Trigger.Dialogue.Id) : Calling.None;
                bool shows = near && sign.Now != Calling.None && !director.IsPlaying && !sign.Trigger.IsOpen && sign.Trigger.isActiveAndEnabled && (sign.Npc == null || !sign.Npc.IsInside) && (sign.Mood == null || !sign.Mood.IsShowingBubble);
                sign.Image.enabled = shows;
                if (!shows) continue;
                sign.Image.sprite = sign.Now == Calling.Story ? story : side;
                sign.Image.transform.position = new Vector3(place.x, place.y + sign.Height + bob);
            }
        }
    }
}
