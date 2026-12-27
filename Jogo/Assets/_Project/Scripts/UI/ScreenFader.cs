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
        [SerializeField] float darkSeconds = 0.5f;

        VisualElement cover;

        void OnEnable()
        {
            cover = GetComponent<UIDocument>().rootVisualElement.Q("fader");
            cover.style.opacity = 0f;
        }

        public void FadeThrough(Action whileDark, Action done) => StartCoroutine(Run(whileDark, done));

        IEnumerator Run(Action whileDark, Action done)
        {
            yield return FadeTo(1f);
            whileDark?.Invoke();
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
