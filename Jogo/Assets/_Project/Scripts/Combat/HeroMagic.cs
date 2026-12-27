using System;
using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Magia com o cajado ou um grimório na mão. Toque: dardo. Segurar: orbe. Q: círculo de runas.
    /// O elemento da arma decide as cores e o tipo de dano. Usa a mesma energia das outras armas.
    /// </summary>
    [RequireComponent(typeof(HeroCombat))]
    public sealed class HeroMagic : MonoBehaviour
    {
        const float ChargeSeconds = 0.75f, ShowGatherAfter = 0.18f, ChargePace = 0.35f, ChannelFps = 10f;
        const float BoltEnergy = 9f, OrbEnergy = 28f, CircleEnergy = 36f;
        const float CircleRadius = 2.7f, EclipseRadius = 4.2f, CastReach = 6f;
        // movimentos da folha: lançar, canalizar e, só no cajado, erguer-se no especial
        const int CastMove = 0, ChannelMove = 1, RiseMove = 2, Frames = WeaponMove.Frames, ReleaseFrame = 4;
        static readonly float[] CastRhythm = { 0.6f, 0.8f, 1.1f, 0.5f, 0.6f, 0.9f, 0.8f, 0.6f };
        const float CastWeight = 5.9f;
        // de onde sai a energia em cada vista, em pixels a partir dos pés: o cristal do cajado e as páginas do livro
        static readonly Vector2[] CrystalPlaces = { new(-9, 58), new(-3, 58), new(-1, 58), new(5, 59), new(8, 59) };
        static readonly Vector2[] BookPlaces = { new(0, 38), new(11, 36), new(15, 41), new(11, 45), new(0, 50) };

        [SerializeField] CharacterView view;
        [SerializeField] EffectLibrary effects;

        HeroCombat combat;
        PlayerController player;
        Effect ground, crystal;
        float chargeStart = -1f;
        bool ready;
        Vector2 lastDirection;

        public bool IsCharging => chargeStart >= 0f;
        public ItemData Staff => combat.Held(ItemKind.Staff);
        float ChargeTime => ChargeSeconds * player.Growth.ChargeTime;
        bool Spend(float energy) => combat.Vitals.Spend(energy * player.Growth.SpellCost);
        MagicClips Clips => effects.MagicOf(Staff.Element);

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
            if (time < ShowGatherAfter) return;
            player.Pace = ChargePace;
            view.Tick(Vector2.zero, combat.AimDirection(), 0f);
            view.Override(Frame(ChannelMove, (int)(time * ChannelFps) % Frames));
            if (ground == null) ShowEnergy(Clips.gatherGround, Clips.gatherCrystal, loop: false);
            // o zumbido sobe com a carga e firma quando a orbe está pronta
            SoundPlayer.StartLoop(Sfx.Charge);
            SoundPlayer.LoopPitch(ready ? 1.25f : Mathf.Lerp(0.7f, 1.15f, time / ChargeTime));
            if (!ready && time >= ChargeTime)
            {
                ready = true;
                HideEnergy();
                ShowEnergy(Clips.readyGround, Clips.readyCrystal, loop: true);
                CameraShake.Kick(2f);
            }
            Vector2 place = (Staff.Style == WeaponStyle.Staff ? CrystalPlaces : BookPlaces)[(int)view.Facing.View] / 32f;
            if (view.Facing.Mirrored) place.x = -place.x;
            ground.transform.position = transform.position;
            crystal.transform.position = (Vector2)transform.position + place;
        }

        void ShowEnergy(EffectClip below, EffectClip above, bool loop)
        {
            // as chamas sobem por trás do herói
            ground = Effect.Play(effects, below, transform.position, -5, loop: loop);
            crystal = Effect.Play(effects, above, transform.position, 21, loop: loop);
        }

        void HideEnergy()
        {
            if (ground != null) ground.Stop();
            if (crystal != null) crystal.Stop();
            ground = crystal = null;
        }

        void Release()
        {
            bool charged = Time.time - chargeStart >= ChargeTime;
            StopCharging();
            Vector2 direction = combat.AimDirection();
            if (charged && Spend(OrbEnergy)) StartCoroutine(Cast(direction, () => Shoot(Clips.orb, 6.5f, 2.6f, 0.55f, 1.9f)));
            else if (Spend(BoltEnergy)) StartCoroutine(Cast(direction, () => Shoot(Clips.bolt, 11f, 1f, 0.28f, 0.7f)));
        }

        void StopCharging()
        {
            if (IsCharging) SoundPlayer.StopLoop();
            chargeStart = -1f;
            ready = false;
            player.Pace = 1f;
            view.ClearOverride();
            HideEnergy();
        }

        void Shoot(EffectClip clip, float speed, float power, float radius, float splash)
        {
            Vector2 way = lastDirection == Vector2.zero ? view.Facing.Direction : lastDirection;
            var shot = new Shot { Clip = clip, Trail = Clips.trail, Impact = Clips.impact, Speed = speed, Damage = combat.Edge * power, Radius = radius, Splash = splash, Seconds = 1.6f, Kind = Staff.Element };
            Projectile.Launch(combat, effects, shot, (Vector2)transform.position + way.normalized * 0.7f, way);
        }

        IEnumerator Cast(Vector2 direction, Action release)
        {
            lastDirection = direction;
            var staff = Staff;
            player.Busy = true;
            view.Tick(Vector2.zero, direction, 0f);
            for (int i = 0; i < Frames; i++)
            {
                view.Override(Frame(CastMove, i, staff));
                if (i == ReleaseFrame && Staff == staff)
                {
                    release();
                    SoundPlayer.Play(CastSound(staff.Element));
                }
                yield return new WaitForSeconds(staff.SwingSeconds * CastRhythm[i] / CastWeight);
            }
            view.ClearOverride();
            player.Busy = false;
        }

        static Sfx CastSound(DamageKind kind) => kind switch { DamageKind.Fire => Sfx.CastFire, DamageKind.Water => Sfx.CastWater, _ => Sfx.Cast };
        public static Sfx ImpactSound(DamageKind kind) => kind switch { DamageKind.Fire => Sfx.ImpactFire, DamageKind.Water => Sfx.ImpactWater, _ => Sfx.Impact };

        // ---------------------------------------------------------------- círculo e especiais
        public bool CastCircle(Vector2 point)
        {
            if (Staff == null || !combat.IsFree || !Spend(CircleEnergy)) return false;
            StartCoroutine(Cast(point - (Vector2)transform.position, () => Circle(point, 1f)));
            return true;
        }

        void Circle(Vector2 point, float power)
        {
            float damage = combat.Edge * power;
            AreaSpell.Play(combat, effects, Clips.circle, point, CircleRadius * player.Growth.CircleSize, Staff.Element, false, (0.52f, damage * 1.6f), (0.64f, damage * 0.8f), (0.76f, damage * 0.8f));
        }

        /// <summary>Cajado: o eclipse. Grimórios: três círculos seguidos.</summary>
        public void CastSpecial(Vector2 point) => StartCoroutine(Staff.Style == WeaponStyle.Staff ? Eclipse(point) : ThreeCircles(point));

        /// <summary>O herói flutua com o cajado erguido enquanto um sol negro puxa as criaturas e explode.</summary>
        IEnumerator Eclipse(Vector2 point)
        {
            const float blowAt = 1.22f, holdUntil = 1.45f;
            var staff = Staff;
            float damage = combat.Edge;
            player.Busy = true;
            combat.Shelter(2f);
            SoundPlayer.Play(Sfx.Eclipse);
            view.Tick(Vector2.zero, point - (Vector2)transform.position, 0f);
            ShowEnergy(Clips.readyGround, Clips.readyCrystal, loop: true);
            crystal.transform.position = (Vector2)transform.position + Vector2.up * 2.3f;
            AreaSpell.Play(combat, effects, effects.eclipse, point, EclipseRadius, staff.Element, true, (blowAt, damage * 5f), (blowAt + 0.25f, damage));
            float start = Time.time;
            while (Time.time - start < holdUntil)
            {
                // sobe nos primeiros quadros e fica no ar
                int frame = (int)((Time.time - start) * ChannelFps);
                view.Override(Frame(RiseMove, frame < Frames ? frame : 5 + frame % 3, staff));
                yield return null;
            }
            HideEnergy();
            for (int i = 5; i < Frames; i++)
            {
                view.Override(Frame(CastMove, i, staff));
                yield return new WaitForSeconds(0.07f);
            }
            view.ClearOverride();
            player.Busy = false;
        }

        IEnumerator ThreeCircles(Vector2 point)
        {
            var book = Staff;
            player.Busy = true;
            combat.Shelter(2f);
            Vector2 way = (point - (Vector2)transform.position).normalized, side = Vector2.Perpendicular(way);
            view.Tick(Vector2.zero, way, 0f);
            ShowEnergy(Clips.readyGround, Clips.readyCrystal, loop: true);
            crystal.transform.position = (Vector2)transform.position + BookPlaces[(int)view.Facing.View] / 32f * new Vector2(view.Facing.Mirrored ? -1f : 1f, 1f);
            var places = new[] { point, point + side * 2.4f + way * 0.8f, point - side * 2.4f + way * 0.8f };
            for (int i = 0; i < 12; i++)
            {
                view.Override(Frame(ChannelMove, i % Frames, book));
                if (i % 4 == 0 && Staff == book) Circle(places[i / 4], 1.5f);
                yield return new WaitForSeconds(0.08f);
            }
            HideEnergy();
            view.ClearOverride();
            player.Busy = false;
        }

        /// <summary>O herói caiu no meio de uma magia.</summary>
        public void Interrupt()
        {
            StopAllCoroutines();
            StopCharging();
        }

        Sprite Frame(int move, int frame, ItemData staff = null) =>
            player.Appearance.WeaponFrames((staff == null ? Staff : staff).Style)[HeroCombat.FrameIndex(move, view.Facing.View, frame)];
    }
}
