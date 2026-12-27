using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>Escurece a tela, faz algo no escuro e clareia de novo.</summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class ScreenFader : MonoBehaviour
    {
        [SerializeField] float seconds = 0.6f;
        [SerializeField] float darkSeconds = 1.3f;

        VisualElement cover;
        Label message;

        void OnEnable()
        {
            cover = GetComponent<UIDocument>().rootVisualElement.Q("fader");
            message = cover.Q<Label>("fader-message");
            cover.style.opacity = 0f;
        }

        /// <param name="whileDark">Roda com a tela escura e devolve o texto a mostrar.</param>
        public void FadeThrough(Func<string> whileDark, Action done) => StartCoroutine(Run(whileDark, done));

        IEnumerator Run(Func<string> whileDark, Action done)
        {
            message.text = string.Empty;
            yield return FadeTo(1f);
            message.text = whileDark();
            yield return new WaitForSeconds(darkSeconds);
            yield return FadeTo(0f);
            done?.Invoke();
        }

        IEnumerator FadeTo(float target)
        {
            float value = 1f - target;
            while (!Mathf.Approximately(value, target))
            {
                value = Mathf.MoveTowards(value, target, Time.deltaTime / seconds);
                cover.style.opacity = value;
                yield return null;
            }
        }
    }
}
