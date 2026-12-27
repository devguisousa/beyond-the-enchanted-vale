using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.UI;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Magia com o cajado na mão. Toque: dardo. Segurar: orbe. Q: círculo de runas. Especial: eclipse.
    /// Usa a mesma energia da espada.
    /// </summary>
    [RequireComponent(typeof(HeroCombat))]
    public sealed class HeroMagic : MonoBehaviour
    {
        const float ChargeSeconds = 0.75f, ShowAuraAfter = 0.18f, ChargePace = 0.35f;
        const float BoltEnergy = 9f, OrbEnergy = 28f, CircleEnergy = 36f;
        const float CircleRadius = 2.7f, EclipseRadius = 4.2f, CastReach = 6f;
        const int CastGroup = 5, FirstCast = 2, CastFrames = 5, ReleaseFrame = 2, ChannelFrame = 5;

        [SerializeField] CharacterView view;
        [SerializeField] EffectLibrary effects;

        HeroCombat combat;
        PlayerController player;
        Effect aura;
        float chargeStart = -1f;

        public bool IsCharging => chargeStart >= 0f;
        public ItemData Staff => combat.Held(ItemKind.Staff);

        void Awake()
        {
            combat = GetComponent<HeroCombat>();
            player = GetComponent<PlayerController>();
        }

        void Update()
        {
            var keyboard = Keyboard.current;
            if (keyboard == null) return;
            var mouse = Mouse.current;
            if (IsCharging)
            {
                bool held = keyboard.jKey.isPressed || mouse != null && mouse.leftButton.isPressed;
                if (!player.CanAct || Staff == null || player.IsDriven) StopCharging();
                else if (held) Channel();
                else Release();
                return;
            }
            if (Staff == null || !combat.IsFree || combat.IsGuarding) return;
            bool pressed = keyboard.jKey.wasPressedThisFrame || mouse != null && mouse.leftButton.wasPressedThisFrame && !Hud.IsPointerOverUi;
            if (pressed) chargeStart = Time.time;
            else if (keyboard.qKey.wasPressedThisFrame) CastCircle(combat.AimPoint(CastReach));
        }

        // ---------------------------------------------------------------- toque e carga
        void Channel()
        {
            float time = Time.time - chargeStart;
            if (time < ShowAuraAfter) return;
            player.Pace = ChargePace;
            view.Tick(Vector2.zero, combat.AimDirection(), 0f);
            view.Override(Frame(ChannelFrame));
            if (aura == null) aura = Effect.Play(effects, effects.aura, transform.position, 18, loop: true);
            aura.transform.position = transform.position;
        }

        void Release()
        {
            bool charged = Time.time - chargeStart >= ChargeSeconds;
            StopCharging();
            Vector2 direction = combat.AimDirection();
            if (charged && combat.Vitals.Spend(OrbEnergy)) StartCoroutine(Cast(direction, () => Shoot(effects.orb, 6.5f, 2.6f, 0.55f, 1.9f)));
            else if (combat.Vitals.Spend(BoltEnergy)) StartCoroutine(Cast(direction, () => Shoot(effects.bolt, 11f, 1f, 0.28f, 0.7f)));
        }

        void StopCharging()
        {
            chargeStart = -1f;
            player.Pace = 1f;
            view.ClearOverride();
            if (aura != null) aura.Stop();
            aura = null;
        }

        void Shoot(EffectClip clip, float speed, float power, float radius, float splash)
        {
            Vector2 direction = view.Facing.Direction;
            Vector2 aim = lastDirection == Vector2.zero ? direction : lastDirection;
            Projectile.Launch(combat, effects, clip, (Vector2)transform.position + aim.normalized * 0.7f, aim, speed, Staff.Damage * power, radius, splash);
        }

        Vector2 lastDirection;

        IEnumerator Cast(Vector2 direction, System.Action release)
        {
            lastDirection = direction;
            var staff = Staff;
            player.Busy = true;
            view.Tick(Vector2.zero, direction, 0f);
            for (int i = 0; i < CastFrames; i++)
            {
                view.Override(Frame(i));
                if (i == ReleaseFrame && Staff == staff) release();
                yield return new WaitForSeconds(staff.SwingSeconds / CastFrames);
            }
            view.ClearOverride();
            player.Busy = false;
        }

        // ---------------------------------------------------------------- círculo e eclipse
        public bool CastCircle(Vector2 point)
        {
            if (Staff == null || !combat.IsFree || !combat.Vitals.Spend(CircleEnergy)) return false;
            float damage = Staff.Damage;
            StartCoroutine(Cast(point - (Vector2)transform.position, () => AreaSpell.Play(combat, effects, effects.runeCircle, point, CircleRadius, false,
                (0.52f, damage * 1.6f), (0.64f, damage * 0.8f), (0.76f, damage * 0.8f))));
            return true;
        }

        /// <summary>O especial da magia: puxa as criaturas para um sol negro e explode.</summary>
        public void CastEclipse(Vector2 point)
        {
            float damage = Staff.Damage;
            StartCoroutine(Cast(point - (Vector2)transform.position, () => AreaSpell.Play(combat, effects, effects.eclipse, point, EclipseRadius, true,
                (0.98f, damage * 5f))));
        }

        /// <summary>O herói desmaiou no meio de uma magia.</summary>
        public void Interrupt()
        {
            StopAllCoroutines();
            StopCharging();
        }

        Sprite Frame(int cast) => player.Appearance.ActionFrames[HeroCombat.FrameIndex(CastGroup, view.Facing.View, FirstCast + cast)];
    }
}
