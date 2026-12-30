using EnchantedVale.Characters;
using EnchantedVale.Items;
using EnchantedVale.Progress;
using EnchantedVale.Inner;
using EnchantedVale.Relations;
using EnchantedVale.Saving;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Player
{
    /// <summary>Liga os controles à regra de movimento, à física e à imagem do personagem.</summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(PlayerInventory), typeof(HeroActions))]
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
        bool locked;
        int unlockFrame = -1;
        Vector2 drive;
        float driveUntil;
        int foot;

        /// <summary>Falso durante conversas, e no quadro em que uma termina.</summary>
        public bool CanAct => !locked && !Busy && Time.frameCount > unlockFrame;
        public bool IsLocked => locked;
        /// <summary>Em uma cena, quem anima o corpo é o roteiro.</summary>
        public bool IsPuppet { get; set; }
        /// <summary>No meio de um golpe: não anda nem interage, mas o tempo do jogo continua.</summary>
        public bool Busy { get; set; }
        /// <summary>Multiplica a velocidade: com o escudo erguido, anda devagar.</summary>
        public float Pace { get; set; } = 1f;
        /// <summary>Lentidão causada por uma criatura, somada à do escudo.</summary>
        public float Chill { get; set; } = 1f;
        public Vector2 MoveInput => input;
        /// <summary>Levado por uma esquiva ou um empurrão.</summary>
        public bool IsDriven => Time.time < driveUntil;
        public Vector2 LookDirection => view.Facing.Direction;
        public PlayerInventory Inventory { get; private set; }
        public HeroActions Actions { get; private set; }
        public StoryFlags Story { get; } = new();
        public Relationships Relations { get; } = new();
        public HeroGrowth Growth { get; } = new();
        public MindState Mind { get; } = new();
        public string HeroName { get; set; } = GameSession.DefaultName;
        public HeroAppearance Appearance { get; private set; }

        void Awake()
        {
            body = GetComponent<Rigidbody2D>();
            Inventory = GetComponent<PlayerInventory>();
            Actions = GetComponent<HeroActions>();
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

        /// <summary>Trava os controles e, se informado, vira o personagem para um ponto.</summary>
        public void Lock(Vector2? lookAt = null)
        {
            locked = true;
            input = Vector2.zero;
            running = false;
            if (lookAt.HasValue) view.Tick(Vector2.zero, lookAt.Value - (Vector2)transform.position, 0f);
        }

        public void Unlock()
        {
            locked = false;
            unlockFrame = Time.frameCount;
        }

        /// <summary>Move o herói por conta própria por um instante. As paredes continuam valendo.</summary>
        public void Drive(Vector2 velocity, float seconds)
        {
            drive = velocity;
            driveUntil = Time.time + seconds;
        }

        public void SetAppearance(HeroAppearance appearance)
        {
            Appearance = appearance;
            view.SetSpriteSet(appearance.SpriteSet);
            Actions.SetFrames(appearance.ActionFrames);
        }

        /// <param name="look">Para onde olhar ao chegar; zero mantém a direção.</param>
        public void Teleport(Vector2 position, Vector2 look = default)
        {
            view.Tick(Vector2.zero, look, 0f);
            transform.position = position;
            body.position = position;
            body.linearVelocity = Vector2.zero;
        }

        void Update()
        {
            if (!locked)
            {
                input = moveAction.action.ReadValue<Vector2>();
                running = runAction.action.IsPressed();
            }
            if (Busy) input = Vector2.zero;
            if (IsPuppet) return;
            // depois da física, a velocidade já desconta o que bateu em paredes
            view.Tick(body.linearVelocity, input, Time.deltaTime);
            SoundSteps();
        }

        void SoundSteps()
        {
            if (view.Foot == foot) return;
            foot = view.Foot;
            if (view.Gait != Gait.Idle) MusicDirector.Step(transform.position, view.Gait == Gait.Run);
        }

        void FixedUpdate() =>
            body.linearVelocity = IsDriven && !locked ? drive : model.NextVelocity(body.linearVelocity, input * (Pace * Chill), running && Pace >= 1f, Time.fixedDeltaTime);
    }
}
