using System;
using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Core;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.UI;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Golpes, guarda, esquiva e especial do herói. A espada precisa estar na mão; o escudo basta estar na mochila.
    /// As regras ficam em Vitals, Guard e SpecialGauge. A magia fica em HeroMagic.
    /// </summary>
    [RequireComponent(typeof(PlayerController))]
    public sealed class HeroCombat : MonoBehaviour
    {
        // grupos de oito quadros por vista na folha de ações: regar, plantar, três golpes e guarda com conjuro
        const int Frames = 8, Views = 5, FirstSwing = 2, Swings = 3, HitFrame = 3, GuardGroup = 5;
        static readonly float[] SwingWeights = { 0.6f, 0.8f, 1f, 0.5f, 0.55f, 0.9f, 1.3f, 1.2f };
        static readonly float[] SwingPower = { 1f, 1.1f, 1.8f };
        const float SwingWeight = 6.85f, ComboSeconds = 0.45f;
        const float SpecialPower = 2.6f, SpecialRadius = 3.1f;
        const float DodgeEnergy = 22f, DodgeSpeed = 9f, DodgeSeconds = 0.2f, DodgeSafeSeconds = 0.3f;
        const float HurtSafeSeconds = 0.8f, CounterSeconds = 1.3f, CounterPower = 2f, GuardPace = 0.45f, ChilledPace = 0.5f, HitArc = 80f;
        const int ReferenceWidth = 640, ReferenceHeight = 360;

        [SerializeField] CharacterView view;
        [SerializeField] SpriteRenderer image;
        [SerializeField] GameTime time;
        [SerializeField] ScreenFader fader;
        [SerializeField] Transform wakePlace;
        [SerializeField] EffectLibrary effects;

        PlayerController player;
        HeroMagic magic;
        float safeUntil, counterUntil, guardSince = -1f, hurtUntil, comboUntil, chilledUntil;
        int combo;
        bool swinging, queued;

        public Vitals Vitals { get; } = new();
        public SpecialGauge Special { get; } = new();
        public bool IsGuarding => guardSince >= 0f;
        public bool IsSwinging => swinging;
        public bool IsSafe => Time.time < safeUntil;
        /// <summary>O próximo golpe vale em dobro, depois de um bloqueio no momento certo.</summary>
        public bool CanCounter => Time.time < counterUntil;
        public bool IsChilled => Time.time < chilledUntil;
        public ItemData Weapon => Held(ItemKind.Weapon);
        public ItemData Held(ItemKind kind) => !player.Inventory.Selected.IsEmpty && player.Inventory.Selected.Item.Kind == kind ? player.Inventory.Selected.Item : null;
        public static int FrameIndex(int group, FacingView view, int frame) => (group * Views + (int)view) * Frames + frame;
        public event Action<GuardResult> Guarded;

        public bool IsFree => player.CanAct && !swinging && !player.IsDriven;

        void Awake()
        {
            player = GetComponent<PlayerController>();
            magic = GetComponent<HeroMagic>();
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

            ReadGuard(keyboard.kKey.isPressed || mouse != null && mouse.rightButton.isPressed && !overUi);
            bool strike = keyboard.jKey.wasPressedThisFrame || mouse != null && mouse.leftButton.wasPressedThisFrame && !overUi;
            if (swinging && strike) queued = true;
            if (!IsFree) return;
            if (keyboard.spaceKey.wasPressedThisFrame) Dodge();
            else if (keyboard.rKey.wasPressedThisFrame) UseSpecial();
            else if (strike && Weapon != null) Attack(keyboard.jKey.wasPressedThisFrame ? Vector2.zero : AimDirection());
            else if (keyboard.fKey.wasPressedThisFrame) Eat();
        }

        // ---------------------------------------------------------------- ataque
        /// <param name="direction">Para onde golpear; zero usa a direção do herói.</param>
        public bool Attack(Vector2 direction)
        {
            var weapon = Weapon;
            if (weapon == null || !IsFree || IsGuarding) return false;
            // com a barra cheia, o contra-ataque vira especial
            if (CanCounter && UseSpecial()) return true;
            if (!Vitals.Spend(weapon.EnergyCost)) return false;
            if (direction != Vector2.zero) view.Tick(Vector2.zero, direction, 0f);
            StartCoroutine(Swing(weapon));
            return true;
        }

        /// <summary>Corte, volta e batida final. Apertar de novo durante o golpe emenda o próximo.</summary>
        IEnumerator Swing(ItemData weapon)
        {
            swinging = true;
            player.Busy = true;
            if (Time.time > comboUntil) combo = 0;
            do
            {
                queued = false;
                Vector2 direction = view.Facing.Direction;
                int part = (int)view.Facing.View;
                for (int i = 0; i < Frames; i++)
                {
                    view.Override(player.Appearance.ActionFrames[FrameIndex(FirstSwing + combo, view.Facing.View, i)]);
                    if (i == HitFrame - 1)
                    {
                        var clip = combo == 0 ? effects.slash : combo == 1 ? effects.backSlash : effects.finisher;
                        Effect.Play(effects, clip, (Vector2)transform.position + Vector2.up * 0.75f, 20, view.Facing.Mirrored, part, Views);
                        player.Drive(direction * (combo == 2 ? 6f : 3f), weapon.SwingSeconds * 0.25f);
                    }
                    if (i == HitFrame) Strike(weapon, direction, SwingPower[combo]);
                    if (i >= 6 && queued) break;
                    yield return new WaitForSeconds(weapon.SwingSeconds * SwingWeights[i] / SwingWeight);
                }
                combo = (combo + 1) % Swings;
            }
            while (queued && combo != 0 && Vitals.Spend(weapon.EnergyCost));
            comboUntil = Time.time + ComboSeconds;
            view.ClearOverride();
            player.Busy = false;
            swinging = false;
        }

        void Strike(ItemData weapon, Vector2 direction, float power)
        {
            if (CanCounter) power *= CounterPower;
            bool any = false;
            Vector2 here = transform.position;
            float reach = weapon.Reach + (power > 1.5f ? 0.5f : 0f);
            for (int i = Enemy.Alive.Count - 1; i >= 0; i--)
            {
                var enemy = Enemy.Alive[i];
                Vector2 offset = (Vector2)enemy.transform.position - here;
                if (!enemy.CanBeHit || !Reaches(offset, enemy.Radius)) continue;
                Hit(enemy, weapon.Damage * power, offset == Vector2.zero ? direction : offset.normalized);
                any = true;
            }
            for (int i = ResourceNode.Standing.Count - 1; i >= 0; i--)
            {
                var node = ResourceNode.Standing[i];
                if (!Reaches((Vector2)node.transform.position - here, 0.35f)) continue;
                Effect.Play(effects, effects.hit, node.transform.position + Vector3.up * 0.4f, 21);
                node.Strike();
                CameraShake.Kick(1.5f);
            }
            if (!any) return;
            counterUntil = 0f;
            CameraShake.Kick(power > 1.5f ? 4f : 1.5f);

            bool Reaches(Vector2 offset, float radius) =>
                offset.magnitude <= reach + radius && (offset.magnitude < 0.6f || Vector2.Angle(direction, offset) <= HitArc);
        }

        void Hit(Enemy enemy, float damage, Vector2 push)
        {
            Effect.Play(effects, effects.hit, enemy.transform.position + Vector3.up * 0.6f, 21);
            enemy.TakeHit(damage, push);
            Special.Add(SpecialGauge.PerHit);
        }

        /// <summary>Acerta todas as criaturas em volta de um ponto: magias e especiais.</summary>
        public void HitAround(Vector2 point, float radius, float damage)
        {
            for (int i = Enemy.Alive.Count - 1; i >= 0; i--)
            {
                var enemy = Enemy.Alive[i];
                Vector2 offset = (Vector2)enemy.transform.position - point;
                if (enemy.CanBeHit && offset.magnitude <= radius + enemy.Radius) Hit(enemy, damage, offset.normalized);
            }
        }

        // ---------------------------------------------------------------- especial
        /// <summary>Com a barra cheia: giro em brasa com a espada, ou eclipse com o cajado.</summary>
        public bool UseSpecial()
        {
            var weapon = Weapon;
            if (!IsFree || weapon == null && magic.Staff == null || !Special.Use()) return false;
            if (IsGuarding) Lower();
            counterUntil = 0f;
            if (weapon == null) magic.CastEclipse(AimPoint(5f));
            else StartCoroutine(Spin(weapon));
            return true;
        }

        IEnumerator Spin(ItemData weapon)
        {
            swinging = true;
            player.Busy = true;
            safeUntil = Time.time + 1.1f;
            Effect.Play(effects, effects.swordSpecial, (Vector2)transform.position + Vector2.up * 0.4f, 20);
            // uma volta e meia de corpo, passando por todas as vistas
            var turn = new[] { (0, false), (1, false), (2, false), (3, false), (4, false), (3, true), (2, true), (1, true) };
            for (int i = 0; i < 14; i++)
            {
                var (side, mirrored) = turn[i % turn.Length];
                view.Override(player.Appearance.ActionFrames[FrameIndex(FirstSwing, (FacingView)side, 4)], mirrored);
                if (i is 5 or 8) HitAround(transform.position, SpecialRadius, weapon.Damage * SpecialPower);
                if (i is 5 or 8) CameraShake.Kick(i == 5 ? 5f : 7f);
                yield return new WaitForSeconds(0.05f);
            }
            view.ClearOverride();
            player.Busy = false;
            swinging = false;
            queued = false;
            combo = 0;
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
            view.Override(player.Appearance.ActionFrames[FrameIndex(GuardGroup, view.Facing.View, Time.time - guardSince > 0.07f ? 1 : 0)]);
        }

        void Lower()
        {
            guardSince = -1f;
            player.Pace = 1f;
            if (!swinging) view.ClearOverride();
        }

        public bool Dodge()
        {
            if (!IsFree || !Vitals.Spend(DodgeEnergy)) return false;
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
                    Special.Add(SpecialGauge.PerBlock);
                    Effect.Play(effects, effects.hit, (Vector2)transform.position + toward.normalized * 0.5f + Vector2.up * 0.7f, 21);
                    CameraShake.Kick(2f);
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
            if (taken > 0f)
            {
                hurtUntil = Time.time + 0.18f;
                Special.Add(SpecialGauge.PerHurt);
                CameraShake.Kick(heavy ? 4f : 2f);
            }
            if (result is GuardResult.None or GuardResult.Broken) player.Drive(-toward.normalized * 5f, 0.12f);
            if (Vitals.IsDown) Faint();
            return Guard.StunSeconds(result);
        }

        /// <summary>O toque de um fantasma: por um tempo, anda devagar.</summary>
        public void Chill(float seconds) => chilledUntil = Time.time + seconds;

        /// <summary>Sem vida, o herói desmaia e acorda em casa no dia seguinte. Não perde nada além do dia.</summary>
        void Faint()
        {
            StopAllCoroutines();
            magic.Interrupt();
            swinging = false;
            chilledUntil = 0f;
            Special.Clear();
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
