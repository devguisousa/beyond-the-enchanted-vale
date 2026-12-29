using System.Collections;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.World
{
    /// <summary>Lugar alto de onde se vê longe: a câmera passeia pelo que há em volta e volta. Qualquer tecla desce antes.</summary>
    public sealed class Lookout : MonoBehaviour, IInteractable
    {
        [Tooltip("Por onde o olhar passa, na ordem.")]
        [SerializeField] Vector2[] sights;
        [SerializeField] float speed = 9f, rest = 1.3f;
        [SerializeField] string hint = "Subir e olhar";
        [SerializeField] SpriteRenderer prompt;

        bool isBusy;
        public Vector2 Position => transform.position;
        void Awake() => prompt.enabled = false;
        public string HintFor(PlayerController player) => isBusy ? null : hint;
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted;

        public void Interact(PlayerController player)
        {
            if (isBusy) return;
            isBusy = true;
            player.Lock();
            SoundPlayer.Play(Sfx.StepStone);
            var view = Camera.main.GetComponent<CameraFollow>();
            WorldAnchor.Fader.FadeThrough(() =>
            {
                view.Focus = sights[0];
                return string.Empty;
            }, () => StartCoroutine(Look(player, view)), quick: true);
        }

        IEnumerator Look(PlayerController player, CameraFollow view)
        {
            bool enough = false;
            IEnumerator Wait(float seconds, System.Action<float> step)
            {
                for (float t = 0f; t < seconds && !enough; t += Time.deltaTime)
                {
                    step?.Invoke(t / seconds);
                    yield return null;
                    enough = Keyboard.current != null && Keyboard.current.anyKey.wasPressedThisFrame;
                }
            }
            yield return Wait(rest, null);
            for (int i = 1; i < sights.Length && !enough; i++)
            {
                Vector2 from = sights[i - 1], to = sights[i];
                yield return Wait(Vector2.Distance(from, to) / speed, t => view.Focus = Vector2.Lerp(from, to, Mathf.SmoothStep(0f, 1f, t)));
                yield return Wait(rest, null);
            }
            WorldAnchor.Fader.FadeThrough(() =>
            {
                view.Focus = null;
                return string.Empty;
            }, () =>
            {
                player.Unlock();
                isBusy = false;
            }, quick: true);
        }

        void OnDestroy()
        {
            var eye = isBusy ? Camera.main : null;
            if (eye != null) eye.GetComponent<CameraFollow>().Focus = null;
        }
    }
}
