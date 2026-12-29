using System;
using System.Collections;
using EnchantedVale.Interaction;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using UnityEngine;

namespace EnchantedVale.Combat
{
    /// <summary>Um rosto querido na luta com a Fellen. Todos se parecem; o que ele diz é que decide. Ficar do lado dele é a resposta.</summary>
    public sealed class BorrowedFace : MonoBehaviour, IInteractable
    {
        [SerializeField] SpriteRenderer body, words, prompt;
        [SerializeField] Sprite[] splash;

        Action<BorrowedFace> chosen;

        public bool IsUp { get; private set; }
        public bool IsTrue { get; private set; }
        public string Says { get; private set; } = string.Empty;
        public Vector2 Position => transform.position;

        void Awake() => Hide();

        public void Rise(Vector2 place, Sprite face, Sprite line, bool isTrue, Action<BorrowedFace> onChosen)
        {
            StopAllCoroutines();
            transform.position = place;
            body.sprite = face;
            words.sprite = line;
            // embaixo dos pés: em cima, a frase de quem está no alto sairia da tela
            words.transform.localPosition = new Vector3(0f, -(line.rect.height + 8f) / line.pixelsPerUnit);
            Says = line.texture.name;
            IsTrue = isTrue;
            chosen = onChosen;
            IsUp = true;
            body.enabled = words.enabled = true;
            body.color = words.color = Color.white;
        }

        public void Hide()
        {
            IsUp = false;
            body.enabled = words.enabled = prompt.enabled = false;
        }

        /// <summary>Vira água e cai.</summary>
        public void Burst()
        {
            if (!IsUp) return;
            IsUp = false;
            words.enabled = prompt.enabled = false;
            SoundPlayer.PlayAt(Sfx.Water, transform.position, 0.7f);
            StartCoroutine(Fall());
        }

        IEnumerator Fall()
        {
            foreach (var frame in splash)
            {
                body.sprite = frame;
                yield return new WaitForSeconds(0.07f);
            }
            body.enabled = false;
        }

        public string HintFor(PlayerController player) => IsUp ? "Ficar do lado" : null;
        public void SetHighlighted(bool highlighted) => prompt.enabled = highlighted && IsUp;

        public void Interact(PlayerController player)
        {
            if (IsUp) chosen?.Invoke(this);
        }
    }
}
