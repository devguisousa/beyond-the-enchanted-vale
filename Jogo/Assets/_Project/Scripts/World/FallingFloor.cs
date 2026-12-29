using EnchantedVale.Combat;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>Pedaço de um anel em que o piso cede: quem pisa cai, machuca e volta ao começo dele. A beira de fora aguenta.</summary>
    public sealed class FallingFloor : MonoBehaviour
    {
        [Tooltip("Raio de dentro e de fora, em tiles, a partir deste ponto.")]
        [SerializeField] Vector2 radii;
        [Tooltip("De um ângulo a outro, em graus, no sentido do relógio a partir do leste.")]
        [SerializeField] Vector2 angles;
        [SerializeField] Transform back;
        [SerializeField] float damage = 8f, patience = 0.22f;

        float since;
        bool isBusy;

        public bool Holds(Vector2 point)
        {
            Vector2 way = point - (Vector2)transform.position;
            float far = way.magnitude, angle = Mathf.Repeat(Mathf.Atan2(-way.y, way.x) * Mathf.Rad2Deg, 360f);
            return far < radii.x || far > radii.y || angle < angles.x || angle > angles.y;
        }

        void Update()
        {
            var hero = WorldAnchor.Hero;
            if (isBusy || hero == null || !hero.CanAct || Holds(hero.transform.position))
            {
                since = 0f;
                return;
            }
            if (since == 0f) SoundPlayer.Play(Sfx.RockBreak, 0.5f);
            if ((since += Time.deltaTime) >= patience) Drop(hero);
        }

        void Drop(PlayerController hero)
        {
            isBusy = true;
            hero.Lock();
            CameraShake.Kick(3f);
            SoundPlayer.Play(Sfx.RockBreak);
            WorldAnchor.Fader.FadeThrough(() =>
            {
                hero.Teleport(back.position, Vector2.right);
                return string.Empty;
            }, () =>
            {
                hero.Unlock();
                hero.GetComponent<HeroCombat>().TakeHit(damage, transform.position, heavy: false);
                isBusy = false;
            }, quick: true);
        }
    }
}
