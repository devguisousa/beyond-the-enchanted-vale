using System.Collections.Generic;
using EnchantedVale.Player;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Interaction
{
    /// <summary>Acha o alvo mais próximo, destaca e interage quando o botão é apertado.</summary>
    [RequireComponent(typeof(PlayerController))]
    public sealed class PlayerInteractor : MonoBehaviour
    {
        [SerializeField] InputActionReference interactAction;
        [SerializeField] float reach = 1.25f;

        readonly List<Collider2D> hits = new();
        PlayerController player;
        IInteractable target;

        void Awake() => player = GetComponent<PlayerController>();
        void OnEnable() => interactAction.action.Enable();
        void OnDisable() => interactAction.action.Disable();

        void Update()
        {
            ChangeTarget(player.CanAct ? FindNearest() : null);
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
            IInteractable nearest = null;
            float best = float.MaxValue;
            foreach (var hit in hits)
            {
                if (!hit.TryGetComponent(out IInteractable candidate)) continue;
                float distance = (candidate.Position - origin).sqrMagnitude;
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
