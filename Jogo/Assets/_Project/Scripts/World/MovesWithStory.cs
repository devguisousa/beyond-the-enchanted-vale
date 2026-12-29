using System.Collections;
using EnchantedVale.Combat;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// Parte de máquina que obedece a uma marca da história: começa a girar, corre até outro lugar e tira uma barreira do caminho.
    /// Em um jogo carregado, já aparece no fim do movimento.
    /// </summary>
    public sealed class MovesWithStory : MonoBehaviour
    {
        [SerializeField] string mark;
        [Tooltip("Gira ou corre enquanto a marca existe.")]
        [SerializeField] SpriteLoop[] loops;
        [Tooltip("Aparecem com a marca, e somem sem ela.")]
        [SerializeField] SpriteRenderer[] shows, hides;
        [SerializeField] Collider2D[] barriers;
        [Tooltip("Quanto anda, em tiles.")]
        [SerializeField] Vector2 slide;
        [SerializeField] float seconds = 3f;
        [SerializeField] Sfx sound = Sfx.HeavyStep;

        PlayerController player;
        Vector3 home;
        bool isOn;

        void Start()
        {
            home = transform.position;
            player = WorldAnchor.Hero;
            player.Story.Changed += Refresh;
            Set(player.Story.Has(mark));
            if (isOn) Arrive();
        }

        void OnDestroy()
        {
            if (player != null) player.Story.Changed -= Refresh;
        }

        void Refresh()
        {
            if (isOn || !player.Story.Has(mark)) return;
            Set(true);
            StartCoroutine(Run());
        }

        void Set(bool value)
        {
            isOn = value;
            foreach (var loop in loops) loop.enabled = value;
            foreach (var image in shows) image.enabled = value;
            foreach (var image in hides) image.enabled = !value;
        }

        void Arrive()
        {
            transform.position = home + (Vector3)slide;
            foreach (var barrier in barriers) barrier.enabled = false;
        }

        IEnumerator Run()
        {
            if (slide != Vector2.zero)
            {
                float nextNoise = 0f;
                for (float t = 0f; t < 1f; t += Time.deltaTime / seconds)
                {
                    var place = home + (Vector3)slide * Mathf.SmoothStep(0f, 1f, t);
                    transform.position = new Vector3(Mathf.Round(place.x * 32f) / 32f, Mathf.Round(place.y * 32f) / 32f);
                    if (Time.time > nextNoise)
                    {
                        nextNoise = Time.time + 0.45f;
                        SoundPlayer.PlayAt(sound, transform.position, 0.7f);
                        CameraShake.Kick(1f);
                    }
                    yield return null;
                }
            }
            Arrive();
        }
    }
}
