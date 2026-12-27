using System;
using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Ataque, guarda e esquiva do herói. A espada precisa estar na mão; o escudo basta estar na mochila.
    /// As regras de vida e de bloqueio ficam em Vitals e Guard.
    /// </summary>
    [RequireComponent(typeof(PlayerController))]
    public sealed class HeroCombat : MonoBehaviour
    {
        const int Frames = 8, Views = 5, SwingRow = 2, SwingFrames = 6, HitFrame = 2;
        const float DodgeEnergy = 22f, DodgeSpeed = 9f, DodgeSeconds = 0.2f, DodgeSafeSeconds = 0.3f;
        const float HurtSafeSeconds = 0.8f, CounterSeconds = 1.3f, CounterPower = 2f, GuardPace = 0.45f, HitArc = 80f;
        const int ReferenceWidth = 640, ReferenceHeight = 360;

        [SerializeField] CharacterView view;
        [SerializeField] SpriteRenderer image;
        [SerializeField] GameTime time;
        [SerializeField] ScreenFader fader;
        [SerializeField] Transform wakePlace;

        PlayerController player;
        float safeUntil, counterUntil, guardSince = -1f, hurtUntil;
        bool swinging;

        public Vitals Vitals { get; } = new();
        public bool IsGuarding => guardSince >= 0f;
        public bool IsSwinging => swinging;
        public bool IsSafe => Time.time < safeUntil;
        /// <summary>O próximo golpe vale em dobro, depois de um bloqueio no momento certo.</summary>
        public bool CanCounter => Time.time < counterUntil;
        public ItemData Weapon => !player.Inventory.Selected.IsEmpty && player.Inventory.Selected.Item.Kind == ItemKind.Weapon ? player.Inventory.Selected.Item : null;
        public event Action<GuardResult> Guarded;

        bool Free => player.CanAct && !swinging && !player.IsDriven;

        void Awake() => player = GetComponent<PlayerController>();

        void Update()
        {
            if (!player.IsLocked) Vitals.Tick(Time.deltaTime);
            image.color = Time.time < hurtUntil ? new Color(1f, 0.55f, 0.5f) : Color.white;
            var keyboard = Keyboard.current;
            if (keyboard == null) return;
            var mouse = Mouse.current;
            bool overUi = Hud.IsPointerOverUi;

            ReadGuard(keyboard.kKey.isPressed || mouse != null && mouse.rightButton.isPressed && !overUi);
            if (!Free) return;
            if (keyboard.spaceKey.wasPressedThisFrame) Dodge();
            else if (keyboard.jKey.wasPressedThisFrame) Attack(Vector2.zero);
            else if (mouse != null && mouse.leftButton.wasPressedThisFrame && !overUi) Attack(MouseDirection(mouse));
            else if (keyboard.fKey.wasPressedThisFrame) Eat();
        }

        // ---------------------------------------------------------------- ataque
        /// <param name="direction">Para onde golpear; zero usa a direção do herói.</param>
        public bool Attack(Vector2 direction)
        {
            var weapon = Weapon;
            if (weapon == null || !Free || IsGuarding || !Vitals.Spend(weapon.EnergyCost)) return false;
            if (direction != Vector2.zero) view.Tick(Vector2.zero, direction, 0f);
            StartCoroutine(Swing(weapon));
            return true;
        }

        IEnumerator Swing(ItemData weapon)
        {
            swinging = true;
            player.Busy = true;
            Vector2 direction = view.Facing.Direction;
            int first = (SwingRow * Views + (int)view.Facing.View) * Frames;
            for (int i = 0; i < SwingFrames; i++)
            {
                view.Override(player.Appearance.ActionFrames[first + i]);
                if (i == HitFrame - 1) player.Drive(direction * 2.4f, weapon.SwingSeconds / SwingFrames * 2f);
                if (i == HitFrame) Strike(weapon, direction);
                yield return new WaitForSeconds(weapon.SwingSeconds / SwingFrames);
            }
            view.ClearOverride();
            player.Busy = false;
            swinging = false;
        }

        void Strike(ItemData weapon, Vector2 direction)
        {
            float power = CanCounter ? CounterPower : 1f;
            bool any = false;
            for (int i = Enemy.Alive.Count - 1; i >= 0; i--)
            {
                var enemy = Enemy.Alive[i];
                Vector2 offset = (Vector2)enemy.transform.position - (Vector2)transform.position;
                bool touching = offset.magnitude < 0.6f;
                if (offset.magnitude > weapon.Reach + enemy.Radius || !touching && Vector2.Angle(direction, offset) > HitArc) continue;
                enemy.TakeHit(weapon.Damage * power, offset == Vector2.zero ? direction : offset.normalized);
                any = true;
            }
            if (any) counterUntil = 0f;
        }

        // ---------------------------------------------------------------- defesa
        void ReadGuard(bool wanted)
        {
            wanted &= player.CanAct && !swinging && !player.IsDriven && Vitals.Energy > 0f && player.Inventory.Has(ItemKind.Shield);
            if (wanted) Raise();
            else if (IsGuarding) Lower();
        }

        void Raise()
        {
            if (!IsGuarding) guardSince = Time.time;
            player.Pace = GuardPace;
            int first = (SwingRow * Views + (int)view.Facing.View) * Frames + SwingFrames;
            view.Override(player.Appearance.ActionFrames[first + (Time.time - guardSince > 0.07f ? 1 : 0)]);
        }

        void Lower()
        {
            guardSince = -1f;
            player.Pace = 1f;
            if (!swinging) view.ClearOverride();
        }

        public bool Dodge()
        {
            if (!Free || !Vitals.Spend(DodgeEnergy)) return false;
            if (IsGuarding) Lower();
            var direction = player.MoveInput != Vector2.zero ? player.MoveInput.normalized : view.Facing.Direction;
            safeUntil = Mathf.Max(safeUntil, Time.time + DodgeSafeSeconds);
            player.Drive(direction * DodgeSpeed, DodgeSeconds);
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
            var result = Guard.Resolve(IsGuarding, facing, Time.time - guardSince, heavy, damage, Vitals.Energy);
            switch (result)
            {
                case GuardResult.Precise or GuardResult.Impact:
                    counterUntil = Time.time + CounterSeconds;
                    Vitals.Recover(12f);
                    break;
                case GuardResult.Held:
                    Vitals.Drain(Guard.EnergyCost(damage));
                    break;
                case GuardResult.Broken:
                    Vitals.Drain(Vitals.MaxEnergy);
                    Lower();
                    break;
            }
            float taken = Guard.DamageAfter(result, damage);
            Vitals.Hurt(taken);
            if (result != GuardResult.None) Guarded?.Invoke(result);
            safeUntil = Time.time + (result is GuardResult.None or GuardResult.Broken ? HurtSafeSeconds : 0.25f);
            if (taken > 0f) hurtUntil = Time.time + 0.18f;
            if (result is GuardResult.None or GuardResult.Broken) player.Drive(-toward.normalized * 5f, 0.12f);
            if (Vitals.IsDown) Faint();
            return Guard.StunSeconds(result);
        }

        /// <summary>Sem vida, o herói desmaia e acorda em casa no dia seguinte. Não perde nada além do dia.</summary>
        void Faint()
        {
            StopAllCoroutines();
            swinging = false;
            player.Busy = false;
            if (IsGuarding) Lower();
            view.ClearOverride();
            player.Lock();
            fader.FadeThrough(() =>
            {
                time.SleepUntilMorning();
                player.Teleport(wakePlace.position, Vector2.down);
                Vitals.Restore();
                return $"Dia {time.Clock.Day}\nVocê acordou em casa. Alguém te trouxe de volta.";
            }, player.Unlock);
        }

        // ---------------------------------------------------------------- cuidados
        public bool Eat()
        {
            var held = player.Inventory.Selected;
            if (held.IsEmpty || held.Item.Healing <= 0 || Vitals.Health >= Vitals.MaxHealth) return false;
            Vitals.Heal(held.Item.Healing);
            player.Inventory.Items.RemoveAt(player.Inventory.SelectedIndex);
            return true;
        }

        /// <summary>
        /// Do herói até o mouse. Refaz a conta da Pixel Perfect Camera, que amplia em passos inteiros
        /// e deixa margem em volta: a conversão da câmera erra quando há margem.
        /// </summary>
        Vector2 MouseDirection(Mouse mouse)
        {
            float zoom = Mathf.Max(1, Mathf.Min(Screen.width / ReferenceWidth, Screen.height / ReferenceHeight));
            Vector2 offset = (mouse.position.ReadValue() - new Vector2(Screen.width, Screen.height) / 2f) / (zoom * 32f);
            Vector2 point = (Vector2)Camera.main.transform.position + offset;
            return point - (Vector2)transform.position - Vector2.up * 0.6f;
        }
    }
}
