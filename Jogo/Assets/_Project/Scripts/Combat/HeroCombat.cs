using System;
using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Core;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.World;
using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// O herói em combate: estado, controles e defesa. A arma precisa estar na mão; o escudo basta estar na mochila.
    /// Golpes, especiais e cuidados ficam nos outros arquivos desta classe, e a magia, em HeroMagic.
    /// As regras ficam em Vitals, Guard, SpecialGauge e WeaponMove.
    /// </summary>
    [RequireComponent(typeof(PlayerController))]
    public sealed partial class HeroCombat : MonoBehaviour
    {
        // folhas de ação: oito quadros por vista, cinco vistas por movimento
        const int Frames = 8, Views = 5, GuardGroup = 2;
        const float DodgeEnergy = 22f, DodgeSpeed = 9f, DodgeSeconds = 0.2f, DodgeSafeSeconds = 0.3f;
        const float HurtSafeSeconds = 0.8f, CounterSeconds = 1.3f, CounterPower = 2f, GuardPace = 0.45f, ChilledPace = 0.5f;
        const float GuardRest = 0.45f;
        const int ReferenceWidth = 640, ReferenceHeight = 360;

        [SerializeField] CharacterView view;
        [SerializeField] SpriteRenderer image;
        [SerializeField] GameTime time;
        [SerializeField] ScreenFader fader;
        [SerializeField] Transform wakePlace;
        [SerializeField] EffectLibrary effects;

        PlayerController player;
        HeroMagic magic;
        float safeUntil, counterUntil, guardSince = -1f, guardLowered = -9f, hurtUntil, comboUntil, chilledUntil;
        int combo;
        bool swinging, queued;
        Coroutine eating;

        public Vitals Vitals { get; private set; }
        public SpecialGauge Special { get; } = new();
        public bool IsGuarding => guardSince >= 0f;
        public bool IsSwinging => swinging;
        public bool IsSafe => Time.time < safeUntil;
        /// <summary>O próximo golpe vale em dobro, depois de um bloqueio no momento certo.</summary>
        public bool CanCounter => Time.time < counterUntil;
        /// <summary>Quando trocou golpes pela última vez.</summary>
        public float LastFight { get; private set; } = -99f;
        public bool IsChilled => Time.time < chilledUntil;
        public ItemData Weapon => Held(ItemKind.Weapon);
        public ItemData Held(ItemKind kind) => !player.Inventory.Selected.IsEmpty && player.Inventory.Selected.Item.Kind == kind ? player.Inventory.Selected.Item : null;
        /// <summary>O dano da arma na mão, com a qualidade dela e a força do herói.</summary>
        public float Edge => player.Inventory.Selected.IsEmpty ? 0f : player.Inventory.Selected.Damage * player.Growth.DamageWith(player.Inventory.Selected.Item.Kind);
        public static int FrameIndex(int group, FacingView view, int frame) => (group * Views + (int)view) * Frames + frame;
        public event Action<GuardResult> Guarded;
        /// <summary>Caiu sem vida; e terminou de comer.</summary>
        public event Action Fell, Ate;

        public bool IsFree => player.CanAct && !swinging && !player.IsDriven;

        void Awake()
        {
            player = GetComponent<PlayerController>();
            magic = GetComponent<HeroMagic>();
            Vitals = new Vitals(player.Growth.MaxHealth, player.Growth.MaxEnergy);
            player.Growth.Changed += FollowGrowth;
            player.Growth.LeveledUp += Celebrate;
        }

        void FollowGrowth() => Vitals.Resize(player.Growth.MaxHealth, player.Growth.MaxEnergy);

        /// <summary>Subir de nível recupera tudo.</summary>
        void Celebrate(int levels)
        {
            Vitals.Restore();
            SoundPlayer.Play(Sfx.LevelUp);
            Effect.Play(effects, effects.levelUpBehind, transform.position, -1).Follow(transform);
            Effect.Play(effects, effects.levelUpFront, transform.position, 1).Follow(transform);
        }

        void Update()
        {
            if (!player.IsLocked) Vitals.Tick(Time.deltaTime);
            image.color = Time.time < hurtUntil ? new Color(1f, 0.55f, 0.5f) : IsChilled ? new Color(0.62f, 0.78f, 1f) : Color.white;
            player.Chill = IsChilled ? ChilledPace : 1f;
            var keyboard = Keyboard.current;
            if (keyboard == null) return;
            var mouse = Mouse.current;
            bool overUi = Hud.IsPointerOverUi;

            ReadGuard(KeyMap.Held(Command.Guard) || mouse != null && mouse.rightButton.isPressed && !overUi);
            bool strike = KeyMap.Pressed(Command.Strike) || mouse != null && mouse.leftButton.wasPressedThisFrame && !overUi;
            if (swinging && strike) queued = true;
            if (!IsFree) return;
            if (KeyMap.Pressed(Command.Dodge)) Dodge();
            else if (KeyMap.Pressed(Command.Special)) UseSpecial();
            else if (strike && Weapon != null) Attack(KeyMap.Pressed(Command.Strike) ? Vector2.zero : AimDirection());
            else if (KeyMap.Pressed(Command.Eat)) Eat();
        }

        // ---------------------------------------------------------------- defesa
        void ReadGuard(bool wanted)
        {
            wanted &= player.CanAct && !swinging && !player.IsDriven && Vitals.Energy > 0f && player.Inventory.FindUsable(ItemKind.Shield) >= 0;
            if (wanted) Raise();
            else if (IsGuarding) Lower();
        }

        void Raise()
        {
            if (!IsGuarding)
            {
                magic.CancelCharge();
                // erguer e baixar sem parar não conta: o bloqueio perfeito pede que se leia o golpe
                bool tooSoon = Time.time - guardLowered < GuardRest;
                guardSince = tooSoon ? Time.time - Guard.PreciseSeconds - 0.01f : Time.time;
            }
            player.Pace = GuardPace;
            view.Override(player.Appearance.ActionFrames[FrameIndex(GuardGroup, view.Facing.View, Time.time - guardSince > 0.07f ? 1 : 0)]);
        }

        void Lower()
        {
            if (IsGuarding) guardLowered = Time.time;
            guardSince = -1f;
            player.Pace = 1f;
            if (!swinging) view.ClearOverride();
        }

        public bool Dodge()
        {
            if (!IsFree || !Vitals.Spend(DodgeEnergy * player.Growth.DodgeCost)) return false;
            if (IsGuarding) Lower();
            var direction = player.MoveInput != Vector2.zero ? player.MoveInput.normalized : view.Facing.Direction;
            safeUntil = Mathf.Max(safeUntil, Time.time + DodgeSafeSeconds);
            player.Drive(direction * DodgeSpeed, DodgeSeconds);
            SoundPlayer.Play(Sfx.Dodge);
            StartCoroutine(Trail());
            return true;
        }

        /// <summary>Vultos que ficam para trás na esquiva.</summary>
        IEnumerator Trail()
        {
            for (int i = 0; i < 4; i++)
            {
                var ghost = new GameObject("Dodge Trail").AddComponent<SpriteRenderer>();
                ghost.sprite = image.sprite;
                ghost.flipX = image.flipX;
                ghost.sharedMaterial = image.sharedMaterial;
                ghost.spriteSortPoint = SpriteSortPoint.Pivot;
                ghost.color = new Color(0.75f, 0.9f, 1f, 0.42f - i * 0.05f);
                ghost.transform.position = image.transform.position + Vector3.up * 0.01f;
                Destroy(ghost.gameObject, 0.16f);
                yield return new WaitForSeconds(0.045f);
            }
        }

        /// <summary>Recebe um golpe. Devolve quanto tempo o atacante fica aberto, se foi bem defendido.</summary>
        public float TakeHit(float damage, Vector2 from, bool heavy)
        {
            if (IsSafe || player.IsLocked || Vitals.IsDown) return 0f;
            Vector2 toward = from - (Vector2)transform.position;
            bool facing = Vector2.Angle(view.Facing.Direction, toward) < 80f;
            int shield = player.Inventory.FindUsable(ItemKind.Shield), tier = shield < 0 ? 1 : player.Inventory.Items[shield].Item.Tier;
            var result = Guard.Resolve(IsGuarding, facing, Time.time - guardSince, heavy, damage, Vitals.Energy, tier);
            switch (result)
            {
                case GuardResult.Precise or GuardResult.Impact:
                    counterUntil = Time.time + CounterSeconds;
                    Vitals.Recover(12f);
                    Special.Add(SpecialGauge.PerBlock);
                    Effect.Play(effects, effects.hit, (Vector2)transform.position + toward.normalized * 0.5f + Vector2.up * 0.7f, 21);
                    CameraShake.Kick(2f);
                    break;
                case GuardResult.Held:
                    Vitals.Drain(Guard.EnergyCost(damage, tier));
                    break;
                case GuardResult.Broken:
                    Vitals.Drain(Vitals.MaxEnergy);
                    Lower();
                    break;
            }
            // o escudo só gasta quando segura a pancada; no momento certo, desvia
            if (result is GuardResult.Held or GuardResult.Broken) WearOut(shield, result == GuardResult.Broken ? 3 : 1);
            LastFight = Time.time;
            SoundPlayer.Play(result switch { GuardResult.Precise or GuardResult.Impact => Sfx.PerfectBlock, GuardResult.Held or GuardResult.Broken => Sfx.Block, _ => Sfx.HeroHurt });
            float taken = Guard.DamageAfter(result, damage, tier);
            Vitals.Hurt(taken);
            if (result != GuardResult.None) Guarded?.Invoke(result);
            safeUntil = Time.time + (result is GuardResult.None or GuardResult.Broken ? HurtSafeSeconds : 0.25f);
            if (taken > 0f)
            {
                hurtUntil = Time.time + 0.18f;
                Special.Add(SpecialGauge.PerHurt);
                CameraShake.Kick(heavy ? 4f : 2f);
            }
            if (result is GuardResult.None or GuardResult.Broken) player.Drive(-toward.normalized * 5f, 0.12f);
            if (taken > 0f) StopEating();
            if (Vitals.IsDown) Faint();
            return Guard.StunSeconds(result);
        }

        /// <summary>O toque de um fantasma: por um tempo, anda devagar.</summary>
        public void Chill(float seconds) => chilledUntil = Time.time + seconds;

        // ---------------------------------------------------------------- mira
        /// <summary>Para onde o mouse aponta; sem mouse, para onde o herói olha.</summary>
        public Vector2 AimDirection()
        {
            Vector2 point = AimPoint(float.MaxValue);
            Vector2 direction = point - (Vector2)transform.position;
            return direction.sqrMagnitude < 0.01f ? view.Facing.Direction : direction;
        }

        /// <summary>
        /// Ponto do chão sob o mouse, até uma distância. Refaz a conta da Pixel Perfect Camera, que amplia
        /// em passos inteiros e deixa margem em volta: a conversão da câmera erra quando há margem.
        /// </summary>
        public Vector2 AimPoint(float reach)
        {
            Vector2 here = transform.position;
            if (Mouse.current == null || Application.isBatchMode) return here + view.Facing.Direction * Mathf.Min(reach, 2.5f);
            float zoom = Mathf.Max(1, Mathf.Min(Screen.width / ReferenceWidth, Screen.height / ReferenceHeight));
            Vector2 offset = (Mouse.current.position.ReadValue() - new Vector2(Screen.width, Screen.height) / 2f) / (zoom * 32f);
            Vector2 point = (Vector2)Camera.main.transform.position + offset - Vector2.up * 0.5f;
            return here + Vector2.ClampMagnitude(point - here, reach);
        }
    }
}
