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

        VisualElement cover;
        Label message;

        void OnEnable()
        {
            cover = GetComponent<UIDocument>().rootVisualElement.Q("fader");
            message = cover.Q<Label>("fader-message");
            cover.style.opacity = 0f;
        }

        /// <param name="whileDark">Roda com a tela escura e devolve o texto a mostrar.</param>
        /// <param name="quick">Troca de lugar; sem ser rápida, dá tempo de ler o texto.</param>
        public void FadeThrough(Func<string> whileDark, Action done, bool quick = false) =>
            StartCoroutine(Run(whileDark, done, quick ? 0.2f : 0.6f, quick ? 0.1f : 1.3f));

        IEnumerator Run(Func<string> whileDark, Action done, float seconds, float darkSeconds)
        {
            message.text = string.Empty;
            yield return FadeTo(1f, seconds);
            message.text = whileDark();
            yield return new WaitForSeconds(darkSeconds);
            yield return FadeTo(0f, seconds);
            done?.Invoke();
        }

        IEnumerator FadeTo(float target, float seconds)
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
