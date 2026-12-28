using System.Collections;
using EnchantedVale.Player;
using EnchantedVale.Saving;
using EnchantedVale.Settings;
using EnchantedVale.Sound;
using EnchantedVale.Story;
using EnchantedVale.World;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace EnchantedVale.UI
{
    /// <summary>
    /// Cenas curtas: a abertura de um jogo novo e a primeira chegada a cada região. A câmera passeia entre faixas escuras
    /// e volta ao herói. Qualquer tecla pula.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public sealed class Cinema : MonoBehaviour
    {
        const string SeenPrefix = "Seen:";
        const float BarSeconds = 0.55f, TitleFrom = 0.22f, TitleUntil = 0.8f, ThereAt = 0.4f, BackFrom = 0.62f, FarthestLook = 15f;

        [System.Serializable]
        public sealed class Arrival
        {
            [Tooltip("Id da região, de Places.")] public string region;
            [Tooltip("De onde a câmera vem, até o herói.")] public Vector2[] path;
            public float seconds = 4f;
        }

        [SerializeField] PlayerController player;
        [SerializeField] MusicDirector places;
        [SerializeField] CameraFollow view;
        [SerializeField] SceneDirector director;
        [SerializeField] GameTime time;

        const string Village = "vila", VillageScene = "vilarejo";
        const float DayFrom = 7.5f, DayUntil = 17.5f;
        [SerializeField] Arrival[] arrivals;
        [SerializeField] Arrival opening;

        VisualElement screen, title;
        Label titleText;
        string region;
        bool skip;

        public bool IsPlaying { get; private set; }

        void Start()
        {
            screen = GetComponent<UIDocument>().rootVisualElement.Q("screen");
            title = screen.Q("place-title");
            titleText = screen.Q<Label>("place-name");
            region = RegionHere();
            if (!GameSession.IsBrandNew) return;
            GameSession.IsBrandNew = false;
            player.Story.Add(SeenPrefix + region);
            if (GameSettings.Scenes) StartCoroutine(Open());
        }

        /// <summary>Na história, a abertura é a chegada dos irmãos. Espera um quadro, para todos já estarem de pé.</summary>
        IEnumerator Open()
        {
            IsPlaying = true;
            player.Lock();
            yield return null;
            if (GameSession.IsStory) director.Play("chegada", () => IsPlaying = false);
            else yield return Play(opening, null);
        }

        string RegionHere() => Places.RegionOf(places.PlaceAt(player.transform.position));

        void Update()
        {
            if (IsPlaying)
            {
                skip |= Keyboard.current != null && Keyboard.current.anyKey.wasPressedThisFrame || Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame;
                return;
            }
            var here = RegionHere();
            if (director.IsPlaying || here == null || here == region || !player.CanAct) return;
            region = here;
            if (!GameSettings.Scenes || player.Story.Has(SeenPrefix + here)) return;
            // na história, a primeira vez no vilarejo é uma cena, e precisa de gente na rua
            if (GameSession.IsStory && here == Village)
            {
                if (time.Clock.Hour is < DayFrom or > DayUntil) return;
                player.Story.Add(SeenPrefix + here);
                director.Play(VillageScene);
                return;
            }
            player.Story.Add(SeenPrefix + here);
            foreach (var arrival in arrivals)
                if (arrival.region == here) StartCoroutine(Play(arrival, Places.NameOf(here)));
        }

        IEnumerator Play(Arrival scene, string name)
        {
            IsPlaying = true;
            skip = false;
            player.Lock();
            screen.AddToClassList("in-scene");
            titleText.text = name ?? string.Empty;
            for (float t = 0f; t < scene.seconds && !skip; t += Time.deltaTime)
            {
                float progress = t / scene.seconds;
                Vector2 hero = player.transform.position;
                // na abertura, a câmera chega até o herói; em uma região nova, sai dele, mostra o lugar e volta
                view.Focus = name == null ? PointAt(scene.path, hero, Mathf.SmoothStep(0f, 1f, progress)) : hero + Vector2.ClampMagnitude(scene.path[0] - hero, FarthestLook) * AwayAt(progress);
                title.EnableInClassList("showing", name != null && progress is > TitleFrom and < TitleUntil);
                yield return null;
            }
            view.Focus = null;
            title.RemoveFromClassList("showing");
            screen.RemoveFromClassList("in-scene");
            yield return new WaitForSeconds(skip ? 0.1f : BarSeconds);
            player.Unlock();
            IsPlaying = false;
        }

        /// <summary>Quanto a câmera está longe do herói, de 0 a 1, ao longo de uma chegada.</summary>
        public static float AwayAt(float progress) => progress < ThereAt ? Mathf.SmoothStep(0f, 1f, progress / ThereAt) : progress < BackFrom ? 1f : Mathf.SmoothStep(1f, 0f, (progress - BackFrom) / (1f - BackFrom));

        /// <summary>Um ponto do caminho, que sempre termina no herói. Os trechos valem pelo comprimento.</summary>
        public static Vector2 PointAt(Vector2[] path, Vector2 end, float progress)
        {
            float total = 0f;
            for (int i = 0; i < path.Length; i++) total += Vector2.Distance(path[i], i + 1 < path.Length ? path[i + 1] : end);
            float walked = Mathf.Clamp01(progress) * total;
            for (int i = 0; i < path.Length; i++)
            {
                Vector2 next = i + 1 < path.Length ? path[i + 1] : end;
                float stretch = Vector2.Distance(path[i], next);
                if (walked <= stretch) return stretch <= 0f ? next : Vector2.Lerp(path[i], next, walked / stretch);
                walked -= stretch;
            }
            return end;
        }
    }
}
