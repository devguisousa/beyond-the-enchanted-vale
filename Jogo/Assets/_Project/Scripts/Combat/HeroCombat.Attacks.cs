using System;
using System.Collections;
using EnchantedVale.Characters;
using EnchantedVale.Items;
using EnchantedVale.Progress;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Golpes comuns: cada arma segue a própria sequência de WeaponMove.</summary>
    public sealed partial class HeroCombat
    {
        const float ComboSeconds = 0.45f, ChestHeight = 0.75f;

        Vector2 aim;

        /// <param name="direction">Para onde golpear; zero usa a direção do herói.</param>
        public bool Attack(Vector2 direction)
        {
            var weapon = Weapon;
            if (weapon == null || !IsFree || IsGuarding) return false;
            if (player.Inventory.Selected.IsBroken)
            {
                player.Inventory.Warn($"{weapon.DisplayName}: não aguenta mais.\nO Garrick conserta.");
                return false;
            }
            // com a barra cheia, o contra-ataque vira especial
            if (CanCounter && UseSpecial()) return true;
            if (!Vitals.Spend(weapon.EnergyCost)) return false;
            if (direction != Vector2.zero) view.Tick(Vector2.zero, direction, 0f);
            aim = direction == Vector2.zero ? view.Facing.Direction : direction.normalized;
            StartCoroutine(Swing(weapon));
            return true;
        }

        /// <summary>Apertar de novo durante o golpe emenda o próximo, até o fim da sequência.</summary>
        IEnumerator Swing(ItemData weapon)
        {
            swinging = true;
            player.Busy = true;
            var moves = WeaponMove.Of(weapon.Style);
            var frames = player.Appearance.WeaponFrames(weapon.Style);
            if (Time.time > comboUntil || combo >= moves.Length) combo = 0;
            do
            {
                queued = false;
                var move = moves[combo];
                Vector2 direction = view.Facing.Direction;
                for (int i = 0; i < Frames; i++)
                {
                    view.Override(frames[FrameIndex(combo, view.Facing.View, i)]);
                    if (i == move.Hits[0] - 1) player.Drive(direction * move.Lunge, weapon.SwingSeconds * 0.25f);
                    // os golpes de perto riscam o ar um quadro antes de acertar; os de longe, ao disparar
                    if (i == move.Hits[0] - (WeaponMove.IsRanged(weapon.Style) ? 0 : 1))
                    {
                        PlayFromChest(move.Clip(effects));
                        SoundPlayer.Play(SwingSound(weapon.Style, move.Heavy));
                    }
                    int hit = Array.IndexOf(move.Hits, i);
                    if (hit >= 0 && WeaponMove.IsRanged(weapon.Style))
                    {
                        Fire(weapon, aim);
                        WearOut(player.Inventory.SelectedIndex);
                    }
                    else if (hit >= 0) Strike(weapon, move, direction, breaksRocks: hit == 0, isLast: moves.Length > 1 && combo == moves.Length - 1);
                    if (i >= 6 && queued) break;
                    yield return new WaitForSeconds(move.SecondsOf(i, weapon.SwingSeconds) * player.Growth.BlowPace);
                }
                combo = (combo + 1) % moves.Length;
            }
            while (queued && combo != 0 && !player.Inventory.Selected.IsBroken && Vitals.Spend(weapon.EnergyCost));
            comboUntil = Time.time + ComboSeconds;
            FinishMove();
        }

        static Sfx SwingSound(WeaponStyle style, bool heavy) => style switch
        {
            WeaponStyle.Bow => Sfx.Bow, WeaponStyle.Crossbow => Sfx.Crossbow, WeaponStyle.Knives or WeaponStyle.Daggers => Sfx.Knife,
            _ => heavy ? Sfx.HeavySwing : Sfx.Swing
        };

        void FinishMove()
        {
            view.ClearOverride();
            player.Busy = false;
            swinging = false;
            queued = false;
        }

        void PlayFromChest(EffectClip clip) =>
            Effect.Play(effects, clip, (Vector2)transform.position + Vector2.up * ChestHeight, 20, view.Facing.Mirrored, (int)view.Facing.View, Views);

        void Strike(ItemData weapon, WeaponMove move, Vector2 direction, bool breaksRocks, bool isLast)
        {
            float power = move.Power * (CanCounter ? CounterPower : 1f) * (isLast ? player.Growth.LastBlow : 1f), reach = weapon.Reach + move.ExtraReach;
            bool any = false;
            Vector2 here = transform.position;
            for (int i = Enemy.Alive.Count - 1; i >= 0; i--)
            {
                var enemy = Enemy.Alive[i];
                Vector2 offset = (Vector2)enemy.transform.position - here;
                if (!enemy.CanBeHit || !Reaches(offset, enemy.Radius)) continue;
                Hit(enemy, Edge * power, offset == Vector2.zero ? direction : offset.normalized, weapon.Element);
                any = true;
            }
            for (int i = ResourceNode.Standing.Count - 1; breaksRocks && i >= 0; i--)
            {
                var node = ResourceNode.Standing[i];
                if (!Reaches((Vector2)node.transform.position - here, 0.35f)) continue;
                Effect.Play(effects, effects.hit, node.transform.position + Vector3.up * 0.4f, 21);
                any = true;
                SoundPlayer.Play(Sfx.Mine);
                node.Strike(weapon.Style == WeaponStyle.Hammer ? 2 : 1);
                CameraShake.Kick(1.5f);
            }
            if (weapon.Style == WeaponStyle.Hammer)
            {
                Effect.Play(effects, effects.tremor, here + direction * 1.3f + Vector2.up * 0.5f, -20);
                GroundScar.Leave(effects, weapon.Element, here + direction * 1.3f, 1f);
                CameraShake.Kick(3f);
                SoundPlayer.Play(Sfx.Slam, 0.6f);
            }
            if (!any) return;
            if (breaksRocks) WearOut(player.Inventory.SelectedIndex);
            counterUntil = 0f;
            CameraShake.Kick(move.Heavy ? 4f : 1.5f);

            bool Reaches(Vector2 offset, float radius) =>
                offset.magnitude <= reach + radius && (offset.magnitude < 0.6f || Vector2.Angle(direction, offset) <= move.Arc);
        }

        void WearOut(int index, int amount = 1)
        {
            if (index < 0 || !player.Inventory.Items.WearOut(index, amount)) return;
            player.Inventory.Warn($"{player.Inventory.Items[index].Item.DisplayName}: chegou ao fim.\nO Garrick conserta.");
        }

        /// <summary>O bônus de quem acabou de bloquear bem. Vale para um golpe só, de arma ou de magia.</summary>
        public float TakeCounter()
        {
            if (!CanCounter) return 1f;
            counterUntil = 0f;
            return CounterPower;
        }

        /// <summary>Solta o projétil da arma de longe.</summary>
        void Fire(ItemData weapon, Vector2 direction, float power = 1f, bool special = false)
        {
            power *= TakeCounter();
            var shot = new Shot { Angles = 16, Damage = Edge * power, Kind = weapon.Element, Radius = 0.2f, Impact = effects.hit, FromSpecial = special };
            (shot.Clip, shot.Speed, shot.Seconds, shot.Pierce) = weapon.Style switch
            {
                WeaponStyle.Crossbow => (effects.quarrel, 18f, 0.7f, 1),
                WeaponStyle.Knives => (effects.knife, 12f, 0.45f, 0),
                _ => (effects.arrow, 15f, 0.75f, 0),
            };
            Projectile.Launch(this, effects, shot, (Vector2)transform.position + direction.normalized * 0.5f, direction);
        }

        /// <param name="fills">Se o acerto enche a barra. Os do próprio especial, não.</param>
        public void Hit(Enemy enemy, float damage, Vector2 push, DamageKind kind, bool fills = true)
        {
            Effect.Play(effects, effects.HitOf(kind), enemy.transform.position + Vector3.up * 0.6f, 21);
            // só golpes de arma acertam em cheio
            if (Weapon != null && UnityEngine.Random.value < player.Growth.CriticalChance)
            {
                damage *= HeroGrowth.CriticalPower;
                AffinityMark.Show(effects, effects.criticalMark, enemy.transform.position + Vector3.up * 1.2f);
                CameraShake.Kick(4f);
                SoundPlayer.Play(Sfx.Critical);
            }
            LastFight = Time.time;
            // a magia já fez barulho ao estourar
            if (Weapon != null) SoundPlayer.PlayAt(Weapon.Style == WeaponStyle.Hammer ? Sfx.HeavyHit : Sfx.Hit, enemy.transform.position);
            Enemy.Blow = CanCounter ? "contragolpe" : Weapon == null ? "magia " + kind : fills ? Weapon.Style.ToString() : "especial";
            enemy.TakeHit(damage, push, kind);
            if (fills) Special.Add(SpecialGauge.PerHit);
        }

        /// <summary>Acerta todas as criaturas em volta de um ponto: magias e especiais.</summary>
        public void HitAround(Vector2 point, float radius, float damage, DamageKind kind, bool fills = true)
        {
            for (int i = Enemy.Alive.Count - 1; i >= 0; i--)
            {
                var enemy = Enemy.Alive[i];
                Vector2 offset = (Vector2)enemy.transform.position - point;
                if (enemy.CanBeHit && offset.magnitude <= radius + enemy.Radius) Hit(enemy, damage, offset.normalized, kind, fills);
            }
        }
    }
}
