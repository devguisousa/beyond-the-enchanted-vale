using System;
using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.UI;
using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Combat
{
    /// <summary>
    /// Magia com o cajado ou um grimório na mão. Toque, segurar, Q e especial mudam de arma para arma:
    /// cajado: dardo, orbe, círculo e eclipse; brasas: sopro, ave, muralha e meteoros;
    /// marés: lua d'água, bolha, redemoinho e leviatã. Usa a mesma energia das outras armas.
    /// </summary>
    [RequireComponent(typeof(HeroCombat))]
    public sealed class HeroMagic : MonoBehaviour
    {
        const float ChargeSeconds = 0.75f, ShowGatherAfter = 0.18f, ChargePace = 0.35f, ChannelFps = 10f;
        const float TapEnergy = 9f, HoldEnergy = 28f, GroundEnergy = 36f;
        const float CircleRadius = 2.7f, EclipseRadius = 4.2f, CastReach = 6f;
        const float BreathReach = 2.5f, BreathArc = 42f, WallRadius = 1.5f, WallSeconds = 4f, WhirlRadius = 2.9f, WhirlSeconds = 2.6f;
        const int Meteors = 6;
        const float MeteorFall = 0.4f, MeteorEvery = 0.17f, MeteorSpread = 2.6f, MeteorRadius = 1.5f, GiantFall = 0.55f, GiantRadius = 3.4f;
        // o leviatã sai da água à esquerda do ponto e mergulha à direita, em segundos e em tiles
        const float LeviathanRise = 0.25f, LeviathanDive = 0.74f, LeviathanSpan = 1.94f, LeviathanRadius = 2.4f;
        // movimentos da folha: lançar, canalizar e o corpo do especial
        const int CastMove = 0, ChannelMove = 1, SpecialMove = 2, Frames = WeaponMove.Frames, ReleaseFrame = 4;
        static readonly float[] CastRhythm = { 0.6f, 0.8f, 1.1f, 0.5f, 0.6f, 0.9f, 0.8f, 0.6f };
        const float CastWeight = 5.9f;
        // de onde sai a energia em cada vista, em pixels a partir dos pés: o cristal do cajado e as páginas do livro
        static readonly Vector2[] CrystalPlaces = { new(-9, 58), new(-3, 58), new(-1, 58), new(5, 59), new(8, 59) };
        static readonly Vector2[] BookPlaces = { new(0, 38), new(11, 36), new(15, 41), new(11, 45), new(0, 50) };

        [SerializeField] CharacterView view;
        [SerializeField] EffectLibrary effects;

        HeroCombat combat;
        PlayerController player;
        Effect ground, crystal, burst;
        float chargeStart = -1f;
        bool ready;
        Vector2 lastDirection;
        ItemData specialBook;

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
                bool held = KeyMap.Held(Command.Strike) || mouse != null && mouse.leftButton.isPressed;
                if (!player.CanAct || Staff == null || player.IsDriven) StopCharging();
                else if (held) Channel();
                else Release();
                return;
            }
            if (Staff == null || !combat.IsFree || combat.IsGuarding) return;
            bool pressed = KeyMap.Pressed(Command.Strike) || mouse != null && mouse.leftButton.wasPressedThisFrame && !Hud.IsPointerOverUi;
            if (pressed) chargeStart = Time.time;
            else if (KeyMap.Pressed(Command.Spell)) CastCircle(combat.AimPoint(CastReach));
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
            // o desenho conta quanto falta: quem carrega mais rápido o vê andar mais rápido
            float filled = (time - ShowGatherAfter) / (ChargeTime - ShowGatherAfter);
            // o zumbido sobe com a carga e firma quando a orbe está pronta
            SoundPlayer.StartLoop(ChargeSound(Staff.Element));
            SoundPlayer.LoopPitch(ready ? 1.25f : Mathf.Lerp(0.7f, 1.15f, time / ChargeTime));
            if (!ready && time >= ChargeTime)
            {
                ready = true;
                ShowEnergy(Clips.readyGround, Clips.readyCrystal, loop: true);
                burst = Effect.Play(effects, Clips.readyBurst, transform.position, -4);
                SoundPlayer.Play(ReadySound(Staff.Element));
                CameraShake.Kick(2f);
            }
            else if (!ready)
            {
                ground.Guide(filled);
                crystal.Guide(filled);
            }
            if (burst != null) burst.transform.position = transform.position;
            ground.transform.position = transform.position;
            crystal.transform.position = CastingPlace(Staff);
        }

        /// <summary>De onde a energia sai: o cristal do cajado ou as páginas do livro.</summary>
        Vector2 CastingPlace(ItemData staff)
        {
            Vector2 place = (staff.Style == WeaponStyle.Staff ? CrystalPlaces : BookPlaces)[(int)view.Facing.View] / 32f;
            if (view.Facing.Mirrored) place.x = -place.x;
            return (Vector2)transform.position + place;
        }

        void ShowEnergy(EffectClip below, EffectClip above, bool loop)
        {
            HideEnergy();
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
            if (charged && Spend(HoldEnergy)) StartCoroutine(Cast(direction, HoldSpell, HoldSound(Staff.Style)));
            else if (Spend(TapEnergy)) StartCoroutine(Cast(direction, TapSpell, CastSound(Staff.Element)));
        }

        /// <summary>O escudo subiu no meio da carga.</summary>
        public void CancelCharge()
        {
            if (IsCharging) StopCharging();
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

        // ---------------------------------------------------------------- feitiços de cada arma
        void TapSpell()
        {
            float power = combat.TakeCounter();
            switch (Staff.Style)
            {
                case WeaponStyle.EmberGrimoire: Breathe(power); break;
                // atravessa todos, mas vai devagar e não vai longe
                case WeaponStyle.TideGrimoire: Shoot(new Shot { Clip = effects.moon, Angles = 8, Speed = 7.5f, Damage = 0.95f * power, Radius = 0.6f, Seconds = 0.75f, Pierce = 99 }); break;
                default: Shoot(new Shot { Clip = effects.bolt, Angles = 8, Speed = 11f, Damage = power, Radius = 0.28f, Splash = 0.7f, Seconds = 1.6f }); break;
            }
        }

        void HoldSpell()
        {
            float power = combat.TakeCounter();
            switch (Staff.Style)
            {
                // a ave procura a presa
                case WeaponStyle.EmberGrimoire: Shoot(new Shot { Clip = effects.bird, Angles = 8, Speed = 7f, Damage = 2.6f * power, Radius = 0.5f, Splash = 1.7f, Seconds = 1.8f, Homing = 150f }); break;
                case WeaponStyle.TideGrimoire: Shoot(new Shot { Clip = effects.bubble, Speed = 5f, Damage = 2.4f * power, Radius = 0.6f, Splash = 1.2f, Seconds = 1.7f, Traps = true }); break;
                default: Shoot(new Shot { Clip = effects.orb, Speed = 6.5f, Damage = 2.6f * power, Radius = 0.55f, Splash = 1.9f, Seconds = 1.6f }); break;
            }
        }

        /// <summary>O dano chega em múltiplos do dano da arma.</summary>
        void Shoot(Shot shot)
        {
            Vector2 way = lastDirection == Vector2.zero ? view.Facing.Direction : lastDirection;
            shot.Damage *= combat.Edge;
            shot.Kind = Staff.Element;
            // o tamanho do estouro acompanha o alcance: só o feitiço carregado explode grande
            shot.Impact = shot.Splash >= 1f ? Clips.impact : Clips.release;
            shot.Trail ??= Clips.trail;
            Projectile.Launch(combat, effects, shot, (Vector2)transform.position + way.normalized * 0.7f, way);
        }

        /// <summary>Um leque curto de fogo à frente, que queima duas vezes.</summary>
        void Breathe(float power)
        {
            Vector2 way = view.Facing.Direction;
            Effect.Play(effects, effects.breath, (Vector2)transform.position + Vector2.up * 0.75f, 20, view.Facing.Mirrored, (int)view.Facing.View, 5);
            GroundScar.Leave(effects, DamageKind.Fire, (Vector2)transform.position + way * 1.6f, 1f);
            StartCoroutine(Burn(way, combat.Edge * 0.62f * power));
        }

        IEnumerator Burn(Vector2 way, float damage)
        {
            for (int tick = 0; tick < 2; tick++)
            {
                for (int i = Enemy.Alive.Count - 1; i >= 0; i--)
                {
                    var enemy = Enemy.Alive[i];
                    Vector2 offset = enemy.transform.position - transform.position;
                    if (enemy.CanBeHit && offset.magnitude < BreathReach + enemy.Radius && (offset.magnitude < 0.6f || Vector2.Angle(way, offset) < BreathArc)) combat.Hit(enemy, damage, offset.normalized, DamageKind.Fire);
                }
                yield return new WaitForSeconds(0.16f);
            }
        }

        /// <summary>O feitiço de chão, no ponto escolhido.</summary>
        void GroundSpell(Vector2 point)
        {
            float damage = combat.Edge * combat.TakeCounter(), size = player.Growth.CircleSize;
            switch (Staff.Style)
            {
                case WeaponStyle.EmberGrimoire:
                    FieldSpell.Play(combat, effects, new FieldSpell.Field { Rise = effects.wallRise, Stay = effects.wall, Fade = effects.wallFade, Seconds = WallSeconds * size, Radius = WallRadius, Damage = damage * 0.55f, TickSeconds = 0.5f, Kind = DamageKind.Fire }, point);
                    break;
                case WeaponStyle.TideGrimoire:
                    FieldSpell.Play(combat, effects, new FieldSpell.Field { Rise = effects.whirlRise, Stay = effects.whirl, Fade = effects.whirlFade, Seconds = WhirlSeconds, Radius = WhirlRadius * size, Damage = damage * 0.45f, TickSeconds = 0.4f, Pull = 3.2f, Kind = DamageKind.Water }, point);
                    break;
                default:
                    AreaSpell.Play(combat, effects, effects.runeCircle, point, CircleRadius * size, Staff.Element, false, false, ImpactSound(Staff.Element), (0.52f, damage * 1.6f), (0.64f, damage * 0.8f), (0.76f, damage * 0.8f));
                    break;
            }
        }

        IEnumerator Cast(Vector2 direction, Action release, Sfx sound)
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
                    Effect.Play(effects, effects.MagicOf(staff.Element).release, CastingPlace(staff), 21);
                    SoundPlayer.Play(sound);
                }
                yield return new WaitForSeconds(staff.SwingSeconds * CastRhythm[i] / CastWeight);
            }
            view.ClearOverride();
            player.Busy = false;
        }

        static Sfx CastSound(DamageKind kind) => kind switch { DamageKind.Fire => Sfx.CastFire, DamageKind.Water => Sfx.CastWater, _ => Sfx.Cast };
        static Sfx ChargeSound(DamageKind kind) => kind switch { DamageKind.Fire => Sfx.ChargeFire, DamageKind.Water => Sfx.ChargeWater, _ => Sfx.Charge };
        static Sfx ReadySound(DamageKind kind) => kind switch { DamageKind.Fire => Sfx.ReadyFire, DamageKind.Water => Sfx.ReadyWater, _ => Sfx.ReadyArcane };
        static Sfx HoldSound(WeaponStyle style) => style switch { WeaponStyle.EmberGrimoire => Sfx.CastBird, WeaponStyle.TideGrimoire => Sfx.CastBubble, _ => Sfx.CastOrb };
        static Sfx GroundSound(WeaponStyle style) => style switch { WeaponStyle.EmberGrimoire => Sfx.FireWall, WeaponStyle.TideGrimoire => Sfx.Whirlpool, _ => Sfx.CastRune };
        public static Sfx ImpactSound(DamageKind kind) => kind switch { DamageKind.Fire => Sfx.ImpactFire, DamageKind.Water => Sfx.ImpactWater, _ => Sfx.Impact };

        // ---------------------------------------------------------------- chão e especiais
        public bool CastCircle(Vector2 point)
        {
            if (Staff == null || !combat.IsFree || !Spend(GroundEnergy)) return false;
            StartCoroutine(Cast(point - (Vector2)transform.position, () => GroundSpell(point), GroundSound(Staff.Style)));
            return true;
        }

        public void CastSpecial(Vector2 point)
        {
            // a carga que estava na mão some antes de o especial acender a dele
            StopCharging();
            StartCoroutine(Staff.Style switch { WeaponStyle.EmberGrimoire => MeteorRain(point), WeaponStyle.TideGrimoire => Leviathan(point), _ => Eclipse(point) });
        }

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
            AreaSpell.Play(combat, effects, effects.eclipse, point, EclipseRadius, staff.Element, true, true, Sfx.None, (blowAt, damage * 5f), (blowAt + 0.25f, damage));
            float start = Time.time;
            while (Time.time - start < holdUntil)
            {
                // sobe nos primeiros quadros e fica no ar
                int frame = (int)((Time.time - start) * ChannelFps);
                view.Override(Frame(SpecialMove, frame < Frames ? frame : 5 + frame % 3, staff));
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

        /// <summary>Brasas: o livro sobe, e o céu cai em volta do ponto.</summary>
        IEnumerator MeteorRain(Vector2 point)
        {
            Begin(point);
            float damage = combat.Edge;
            for (int i = 0; i < 4; i++) yield return Body(i, 0.09f);
            for (int i = 0; i < Meteors; i++)
            {
                // o primeiro cai no alvo; os outros, espalhados e em desordem
                Vector2 place = i == 0 ? point : point + UnityEngine.Random.insideUnitCircle * MeteorSpread;
                SoundPlayer.PlayAt(Sfx.MeteorFall, place);
                AreaSpell.Play(combat, effects, effects.meteor, place, MeteorRadius, DamageKind.Fire, false, true, Sfx.MeteorHit, (MeteorFall, damage * 1.9f));
                yield return Body(4 + i % 2, MeteorEvery);
            }
            // a última pedra é do tamanho da casa
            SoundPlayer.PlayAt(Sfx.MeteorFall, point);
            AreaSpell.Play(combat, effects, effects.giantMeteor, point, GiantRadius, DamageKind.Fire, false, true, Sfx.MeteorHit, (GiantFall, damage * 3.4f));
            for (int i = 0; i < 4; i++) yield return Body(4 + i % 2, GiantFall / 4f);
            SoundPlayer.Play(Sfx.Slam);
            CameraShake.Kick(12f);
            yield return Body(6, 0.12f);
            yield return Body(7, 0.14f);
            End();
        }

        /// <summary>Marés: a serpente salta de um lado do ponto e mergulha do outro.</summary>
        IEnumerator Leviathan(Vector2 point)
        {
            Begin(point);
            float damage = combat.Edge;
            for (int i = 0; i < 4; i++) yield return Body(i, 0.09f);
            bool flip = view.Facing.Mirrored;
            Vector2 side = Vector2.right * (flip ? -LeviathanSpan : LeviathanSpan);
            SoundPlayer.Play(Sfx.LeviathanRoar);
            Effect.Play(effects, effects.leviathan, point, 19, flip);
            StartCoroutine(Splash(point - side, LeviathanRise, damage * 2.4f));
            StartCoroutine(Splash(point + side, LeviathanDive, damage * 3.4f));
            for (int i = 0; i < 6; i++) yield return Body(4 + i % 2, 0.12f);
            yield return Body(6, 0.1f);
            yield return Body(7, 0.12f);
            End();
        }

        IEnumerator Splash(Vector2 place, float delay, float damage)
        {
            yield return new WaitForSeconds(delay);
            SoundPlayer.PlayAt(Sfx.ImpactWater, place);
            CameraShake.Kick(7f);
            combat.HitAround(place, LeviathanRadius, damage, DamageKind.Water, fills: false);
            GroundScar.Leave(effects, DamageKind.Water, place, LeviathanRadius);
        }

        void Begin(Vector2 point)
        {
            player.Busy = true;
            combat.Shelter(2.6f);
            view.Tick(Vector2.zero, point - (Vector2)transform.position, 0f);
            SoundPlayer.Play(CastSound(Staff.Element));
            specialBook = Staff;
        }

        object Body(int frame, float seconds)
        {
            view.Override(Frame(SpecialMove, frame, specialBook));
            return new WaitForSeconds(seconds);
        }

        void End()
        {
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
