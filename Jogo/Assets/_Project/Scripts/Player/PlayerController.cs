using EnchantedVale.Characters;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Player
{
    /// <summary>Liga os controles à regra de movimento, à física e à imagem do personagem.</summary>
    [RequireComponent(typeof(Rigidbody2D))]
    public sealed class PlayerController : MonoBehaviour
    {
        [SerializeField] InputActionReference moveAction;
        [SerializeField] InputActionReference runAction;
        [SerializeField] CharacterView view;
        [SerializeField] MovementSettings movement = MovementSettings.Default;

        Rigidbody2D body;
        MovementModel model;
        Vector2 input;
        bool running;

        void Awake()
        {
            body = GetComponent<Rigidbody2D>();
            model = new MovementModel(movement);
        }

        void OnEnable()
        {
            moveAction.action.Enable();
            runAction.action.Enable();
        }

        void OnDisable()
        {
            moveAction.action.Disable();
            runAction.action.Disable();
        }

        void Update()
        {
            input = moveAction.action.ReadValue<Vector2>();
            running = runAction.action.IsPressed();
            // depois da física, a velocidade já desconta o que bateu em paredes
            view.Tick(body.linearVelocity, input, Time.deltaTime);
        }

        void FixedUpdate() =>
            body.linearVelocity = model.NextVelocity(body.linearVelocity, input, running, Time.fixedDeltaTime);
    }
}
