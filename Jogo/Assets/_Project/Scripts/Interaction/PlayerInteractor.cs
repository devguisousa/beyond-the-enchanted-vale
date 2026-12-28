using EnchantedVale.Dialogue;
using System.Collections.Generic;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Interaction
{
    /// <summary>Acha o alvo mais próximo à frente, destaca e interage quando o botão é apertado.</summary>
    [RequireComponent(typeof(PlayerController))]
    public sealed class PlayerInteractor : MonoBehaviour
    {
        [SerializeField] InputActionReference interactAction;
        [SerializeField] float reach = 1.25f;
        [Tooltip("O alvo é medido a partir de um ponto à frente do herói.")]
        [SerializeField] float lookAhead = 0.5f;

        const float Awaited = 100f;
        readonly List<Collider2D> hits = new();
        PlayerController player;
        IInteractable target;

        /// <summary>Onde está o que o botão usaria agora, ou nulo.</summary>
        public Vector2? TargetPosition => target?.Position;
        /// <summary>Texto da ação disponível, ou nulo.</summary>
        public string Hint { get; private set; }
        /// <summary>Texto para presentear quem está à frente com o item da mão, ou nulo.</summary>
        public string GiftHint { get; private set; }
        /// <summary>Texto para acenar, elogiar ou abraçar quem está à frente, ou nulo.</summary>
        public string GestureHint { get; private set; }

        void Awake() => player = GetComponent<PlayerController>();
        void OnEnable() => interactAction.action.Enable();
        void OnDisable() => interactAction.action.Disable();

        void Update()
        {
            ChangeTarget(player.CanAct ? FindNearest() : null);
            Hint = target?.HintFor(player);
            var receiver = target is Component person ? person.GetComponent<GiftReceiver>() : null;
            GiftHint = receiver != null ? receiver.HintFor(player) : null;
            if (GiftHint != null && KeyMap.Pressed(Command.Gift))
            {
                ChangeTarget(null);
                receiver.Give(player);
                return;
            }
            var friend = target is Component someone ? someone.GetComponent<GestureReceiver>() : null;
            GestureHint = friend != null ? friend.HintFor(player) : null;
            if (GestureHint != null && KeyMap.Pressed(Command.Gesture))
            {
                ChangeTarget(null);
                friend.Ask(player);
                return;
            }
            if (target != null && interactAction.action.WasPressedThisFrame())
            {
                var chosen = target;
                ChangeTarget(null);
                chosen.Interact(player);
            }
        }

        IInteractable FindNearest()
        {
            Vector2 origin = transform.position;
            Physics2D.OverlapCircle(origin, reach, ContactFilter2D.noFilter, hits);
            Vector2 focus = origin + player.LookDirection * lookAhead;
            IInteractable nearest = null;
            float best = float.MaxValue;
            foreach (var hit in hits)
            {
                if (!hit.TryGetComponent(out IInteractable candidate) || candidate.HintFor(player) == null) continue;
                float distance = (candidate.Position - focus).sqrMagnitude;
                // um morador ao lado da porta não pode esconder a porta que a missão pede
                if (candidate is DialogueTrigger talk && DialogueTrigger.Awaited?.Invoke(talk) == true) distance -= Awaited;
                if (distance >= best) continue;
                best = distance;
                nearest = candidate;
            }
            return nearest;
        }

        void ChangeTarget(IInteractable next)
        {
            if (ReferenceEquals(next, target)) return;
            target?.SetHighlighted(false);
            target = next;
            target?.SetHighlighted(true);
        }
    }
}
