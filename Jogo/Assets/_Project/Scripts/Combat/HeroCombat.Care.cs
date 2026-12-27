using System.Collections;
using EnchantedVale.Items;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Comer e cair em combate.</summary>
    public sealed partial class HeroCombat
    {
        const int EatFrames = 10, SwallowFrame = 7, DefeatStart = 12, DefeatFrames = 12, FirstBite = 3;
        const float EatFrameSeconds = 0.11f;
        // onde a comida fica em cada quadro, em pixels a partir dos pés: sai de golpes.mao_ao_comer
        static readonly Vector2[] FoodPlaces = { new(-9, 16), new(-3, 17), new(-1, 33), new(-1, 32), new(-1, 33), new(-1, 32), new(-1, 33), new(-1, 32), new(0, 19), new(-9, 16) };

        SpriteRenderer food;

        public bool IsEating => eating != null;

        /// <summary>Come o que está na mão. Apanhar no meio interrompe, e a comida não se perde.</summary>
        public bool Eat()
        {
            var held = player.Inventory.Selected;
            if (held.IsEmpty || held.Item.Healing <= 0 || Vitals.Health >= Vitals.MaxHealth || !IsFree) return false;
            if (IsGuarding) Lower();
            eating = StartCoroutine(Chew(held.Item));
            return true;
        }

        IEnumerator Chew(ItemData item)
        {
            player.Busy = true;
            view.Tick(Vector2.zero, Vector2.down, 0f);
            food = new GameObject("Food").AddComponent<SpriteRenderer>();
            food.sharedMaterial = image.sharedMaterial;
            food.sortingOrder = image.sortingOrder + 1;
            for (int i = 0; i < EatFrames; i++)
            {
                view.Override(player.Appearance.LifeFrames[i], false);
                food.transform.position = transform.position + (Vector3)FoodPlaces[i] / 32f;
                // some em três mordidas
                int bites = Mathf.Max(0, (i - FirstBite) / 2 + (i >= FirstBite ? 1 : 0));
                food.enabled = bites < 3;
                if (i is 3 or 5 or 7) SoundPlayer.Play(Sfx.Eat);
                if (food.enabled) food.sprite = Bitten(item.Icon, bites);
                if (i == SwallowFrame && player.Inventory.Items.Remove(item, 1)) Vitals.Heal(item.Healing * player.Growth.FoodPower);
                yield return new WaitForSeconds(EatFrameSeconds);
            }
            StopEating();
        }

        static Sprite Bitten(Sprite icon, int bites)
        {
            var whole = icon.rect;
            float left = Mathf.Round(whole.width * bites / 3f);
            return Sprite.Create(icon.texture, new Rect(whole.x, whole.y, whole.width - left, whole.height), new Vector2(0.5f, 0.5f), 32f);
        }

        void StopEating()
        {
            if (eating == null) return;
            StopCoroutine(eating);
            eating = null;
            if (food != null) Destroy(food.gameObject);
            view.ClearOverride();
            player.Busy = false;
        }

        /// <summary>Sem vida, o herói cai e acorda em casa no dia seguinte. Não perde nada além do dia.</summary>
        void Faint()
        {
            StopEating();
            StopAllCoroutines();
            magic.Interrupt();
            swinging = false;
            queued = false;
            chilledUntil = 0f;
            Special.Clear();
            player.Busy = false;
            if (IsGuarding) Lower();
            player.Lock();
            StartCoroutine(Fall());
        }

        /// <summary>Cambaleia, cai de joelhos e tomba. Só depois a tela escurece.</summary>
        IEnumerator Fall()
        {
            CameraShake.Kick(6f);
            for (int i = 0; i < DefeatFrames; i++)
            {
                view.Override(player.Appearance.LifeFrames[DefeatStart + i]);
                if (i == 6)
                {
                    CameraShake.Kick(4f);
                    SoundPlayer.Play(Sfx.HeroFall);
                }
                // para um instante de joelhos, antes de cair
                yield return new WaitForSeconds(i is 4 or 5 ? 0.3f : i < 2 ? 0.09f : 0.12f);
            }
            yield return new WaitForSeconds(0.7f);
            fader.FadeThrough(() =>
            {
                view.ClearOverride();
                time.SleepUntilMorning();
                player.Teleport(wakePlace.position, Vector2.down);
                Vitals.Restore();
                return $"Dia {time.Clock.Day}\nVocê acordou em casa. Alguém te trouxe de volta.";
            }, player.Unlock);
        }
    }
}
