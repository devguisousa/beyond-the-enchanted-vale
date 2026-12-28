using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Um especial para cada arma. Durante todos eles, nada acerta o herói.</summary>
    public sealed partial class HeroCombat
    {
        const float SwordRadius = 3.6f;

        /// <summary>Só com a barra cheia.</summary>
        public bool UseSpecial()
        {
            var weapon = Weapon;
            if (!IsFree || weapon == null && magic.Staff == null || player.Inventory.Selected.IsBroken || !Special.Use()) return false;
            if (IsGuarding) Lower();
            counterUntil = 0f;
            if (weapon == null)
            {
                magic.CastSpecial(AimPoint(5f));
                return true;
            }
            aim = AimDirection().normalized;
            StartCoroutine(Run(weapon));
            return true;
        }

        /// <summary>Protege o herói por um tempo, sem encurtar uma proteção maior.</summary>
        public void Shelter(float seconds) => safeUntil = Mathf.Max(safeUntil, Time.time + seconds);

        IEnumerator Run(ItemData weapon)
        {
            swinging = true;
            player.Busy = true;
            view.Tick(Vector2.zero, aim, 0f);
            Shelter(5f);
            yield return weapon.Style switch
            {
                WeaponStyle.Daggers => BladeDance(weapon),
                WeaponStyle.Spear => Charge(weapon),
                WeaponStyle.Hammer => Earthquake(weapon),
                WeaponStyle.Bow => ArrowRain(weapon),
                WeaponStyle.Crossbow => IronBolt(weapon),
                WeaponStyle.Knives => KnifeWheel(weapon),
                _ => EmberFall(weapon),
            };
            safeUntil = Time.time + 0.25f;
            combo = 0;
            FinishMove();
        }

        Sprite MoveFrame(ItemData weapon, int move, int frame) => player.Appearance.WeaponFrames(weapon.Style)[FrameIndex(move, view.Facing.View, frame)];

        /// <summary>Espada: junta fogo agachado, gira duas vezes, salta e crava a lâmina no chão.</summary>
        IEnumerator EmberFall(ItemData weapon)
        {
            Vector2 feet = transform.position;
            Effect.Play(effects, effects.gather, feet, -5);
            SoundPlayer.Play(Sfx.CastFire);
            for (int i = 0; i < 3; i++) yield return Pose(i, 0.19f);
            Effect.Play(effects, effects.swordSpecial, feet + Vector2.up * 0.4f, 20);
            for (int turn = 0; turn < 2; turn++)
                for (int i = 3; i < 7; i++)
                {
                    if (i == 4)
                    {
                        HitAround(feet, SwordRadius * 0.8f, Edge * 1.2f, DamageKind.Fire, fills: false);
                        CameraShake.Kick(4f);
                        SoundPlayer.Play(Sfx.HeavySwing);
                    }
                    yield return Pose(i, 0.055f);
                }
            for (int i = 7; i < 11; i++) yield return Pose(i, i == 9 ? 0.14f : 0.07f);
            Effect.Play(effects, effects.fall, feet, 19);
            HitAround(feet, SwordRadius, Edge * 3.4f, DamageKind.Fire, fills: false);
            GroundScar.Leave(effects, DamageKind.Fire, feet, SwordRadius);
            CameraShake.Kick(10f);
            SoundPlayer.Play(Sfx.ImpactFire);
            SoundPlayer.Play(Sfx.Slam);
            yield return Pose(11, 0.06f);
            yield return Pose(12, 0.22f);
            CameraShake.Kick(4f);
            yield return Pose(13, 0.2f);
            yield return Pose(14, 0.12f);
            yield return Pose(15, 0.1f);

            object Pose(int i, float seconds)
            {
                view.Override(player.Appearance.SpecialFrames[FrameIndex(i / Frames, view.Facing.View, i % Frames)]);
                return new WaitForSeconds(seconds);
            }
        }

        /// <summary>Adagas: três avanços, cada um atrás da criatura mais próxima, girando com as duas lâminas.</summary>
        IEnumerator BladeDance(ItemData weapon)
        {
            for (int dash = 0; dash < 3; dash++)
            {
                var prey = Closest(5f);
                Vector2 way = prey == null ? aim : (Vector2)(prey.transform.position - transform.position);
                view.Tick(Vector2.zero, way, 0f);
                player.Drive(way.normalized * Mathf.Min(13f, way.magnitude / 0.13f + 4f), 0.13f);
                StartCoroutine(Trail());
                for (int i = 0; i < Frames; i++)
                {
                    view.Override(MoveFrame(weapon, 2, i));
                    if (i is 3 or 5)
                    {
                        PlayFromChest(effects.dagger);
                        SoundPlayer.Play(Sfx.Knife);
                        HitAround(transform.position, 1.7f, Edge * 1.5f, weapon.Element, fills: false);
                        CameraShake.Kick(3f);
                    }
                    yield return new WaitForSeconds(0.036f);
                }
            }
        }

        /// <summary>Lança: recua, e atravessa tudo o que estiver na frente.</summary>
        IEnumerator Charge(ItemData weapon)
        {
            Effect.Play(effects, effects.gather, transform.position, -5);
            SoundPlayer.Play(Sfx.CastFire, 0.7f);
            for (int i = 0; i < 3; i++)
            {
                view.Override(MoveFrame(weapon, 0, i));
                yield return new WaitForSeconds(0.14f);
            }
            var struck = new System.Collections.Generic.HashSet<Enemy>();
            StartCoroutine(Trail());
            for (int step = 0; step < 9; step++)
            {
                view.Override(MoveFrame(weapon, 0, step < 1 ? 3 : 4));
                player.Drive(aim * 15f, 0.06f);
                if (step % 2 == 0) PlayFromChest(effects.thrust);
                if (step == 0) SoundPlayer.Play(Sfx.HeavySwing);
                for (int i = Enemy.Alive.Count - 1; i >= 0; i--)
                {
                    var enemy = Enemy.Alive[i];
                    Vector2 offset = enemy.transform.position - transform.position;
                    if (!enemy.CanBeHit || offset.magnitude > weapon.Reach + enemy.Radius || Vector2.Angle(aim, offset) > 60f && offset.magnitude > 0.8f || !struck.Add(enemy)) continue;
                    Hit(enemy, Edge * 4f, aim, weapon.Element, fills: false);
                    CameraShake.Kick(6f);
                }
                yield return new WaitForSeconds(0.04f);
            }
            for (int i = 5; i < Frames; i++)
            {
                view.Override(MoveFrame(weapon, 0, i));
                yield return new WaitForSeconds(0.09f);
            }
        }

        /// <summary>Martelo: um salto, e o chão racha em ondas cada vez maiores.</summary>
        IEnumerator Earthquake(ItemData weapon)
        {
            for (int i = 0; i < 6; i++)
            {
                view.Override(MoveFrame(weapon, 1, i));
                yield return new WaitForSeconds(i < 2 ? 0.16f : i == 3 ? 0.16f : 0.07f);
            }
            view.Override(MoveFrame(weapon, 1, 6));
            Vector2 center = (Vector2)transform.position + aim * 0.8f;
            PlayFromChest(effects.smash);
            GroundScar.Leave(effects, weapon.Element, center, SwordRadius);
            for (int wave = 0; wave < 3; wave++)
            {
                int cracks = wave * 4 + 1;
                for (int k = 0; k < cracks; k++)
                {
                    float angle = (k + wave * 0.37f) / cracks * 2f * Mathf.PI;
                    Vector2 place = center + new Vector2(Mathf.Cos(angle), Mathf.Sin(angle) * 0.65f) * (wave * 1.5f);
                    Effect.Play(effects, effects.tremor, place + Vector2.up * 0.5f, -20);
                }
                HitAround(center, 1.4f + wave * 1.3f, Edge * (1.8f - wave * 0.4f), weapon.Element, fills: false);
                CameraShake.Kick(9f - wave * 2f);
                SoundPlayer.Play(Sfx.Slam, 1f - wave * 0.2f);
                yield return new WaitForSeconds(0.17f);
            }
            view.Override(MoveFrame(weapon, 1, 7));
            yield return new WaitForSeconds(0.15f);
        }

        /// <summary>Arco: três leques de flechas.</summary>
        IEnumerator ArrowRain(ItemData weapon)
        {
            for (int volley = 0; volley < 3; volley++)
                for (int i = volley == 0 ? 0 : 2; i < 7; i++)
                {
                    view.Override(MoveFrame(weapon, 0, i));
                    if (i == 5)
                    {
                        PlayFromChest(effects.shot);
                        SoundPlayer.Play(Sfx.Bow);
                        for (int k = -2; k <= 2; k++) Fire(weapon, Turn(aim, k * 11f + (volley - 1) * 4f), 1.1f, special: true);
                        CameraShake.Kick(3f);
                    }
                    yield return new WaitForSeconds(i == 4 ? 0.09f : 0.05f);
                }
        }

        /// <summary>Besta: um virote em brasa que atravessa todos no caminho.</summary>
        IEnumerator IronBolt(ItemData weapon)
        {
            Effect.Play(effects, effects.gather, transform.position, -5);
            for (int i = 0; i < Frames; i++)
            {
                view.Override(MoveFrame(weapon, 0, i));
                if (i == 3)
                {
                    PlayFromChest(effects.shot);
                    SoundPlayer.Play(Sfx.Crossbow);
                    SoundPlayer.Play(Sfx.CastFire);
                    player.Drive(-aim * 7f, 0.12f);
                    var shot = new Shot { Clip = effects.quarrel, Angles = 16, Trail = effects.ember.trail, Impact = effects.ember.impact, Speed = 21f, Damage = Edge * 3.2f, Radius = 0.55f, Seconds = 0.8f, Pierce = 99, Kind = DamageKind.Fire, FromSpecial = true };
                    Projectile.Launch(this, effects, shot, (Vector2)transform.position + aim * 0.5f, aim);
                    CameraShake.Kick(8f);
                }
                yield return new WaitForSeconds(i < 3 ? 0.2f : 0.09f);
            }
        }

        /// <summary>Facas: um giro que atira para todos os lados, duas vezes.</summary>
        IEnumerator KnifeWheel(ItemData weapon)
        {
            for (int turn = 0; turn < 2; turn++)
                for (int k = 0; k < 12; k++)
                {
                    Vector2 way = Turn(aim, k * 30f + turn * 15f);
                    view.Tick(Vector2.zero, way, 0f);
                    view.Override(MoveFrame(weapon, 0, 3 + k % 2));
                    Fire(weapon, way, 1.8f, special: true);
                    if (k % 3 == 0) CameraShake.Kick(2f);
                    if (k % 2 == 0) SoundPlayer.Play(Sfx.Knife, 0.8f);
                    yield return new WaitForSeconds(0.028f);
                }
            view.Tick(Vector2.zero, aim, 0f);
        }

        Enemy Closest(float reach)
        {
            Enemy best = null;
            foreach (var enemy in Enemy.Alive)
            {
                float distance = Vector2.Distance(enemy.transform.position, transform.position);
                if (!enemy.CanBeHit || distance > reach) continue;
                reach = distance;
                best = enemy;
            }
            return best;
        }

        static Vector2 Turn(Vector2 direction, float degrees) => Quaternion.Euler(0f, 0f, degrees) * direction;
    }
}
