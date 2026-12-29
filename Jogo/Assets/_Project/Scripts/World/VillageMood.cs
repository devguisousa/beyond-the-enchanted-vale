using EnchantedVale.Saving;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>
    /// O vilarejo perde cor conforme a verdade aparece (decisão 098), um degrau por capítulo, tão devagar que ninguém vê mudar. Quando
    /// tudo se resolve, ela volta, e volta mais viva do que era. As regiões têm as próprias cores e ficam de fora.
    /// </summary>
    public sealed class VillageMood : MonoBehaviour
    {
        // quanto da cor já foi embora quando a história chega a cada marca. A última que existir vale
        static readonly (string mark, float gloom)[] Steps =
        {
            ("Capitulo:2", 0.10f), ("Capitulo:3", 0.20f), ("Capitulo:4", 0.30f), ("Capitulo:5", 0.42f), ("Capitulo:6", 0.52f), ("Cena:mes_dezesseis", 0.60f),
            ("Capitulo:8", 0.80f), ("Capitulo:9", 0.90f), ("Capitulo:10", 1f), (Healed, -1f),
        };
        /// <summary>A marca do fim da história: a cor volta.</summary>
        public const string Healed = "Vilarejo:curado";
        const float FadePerSecond = 0.02f;

        [SerializeField] GameTime time;
        [SerializeField] MusicDirector places;
        [SerializeField] UniversalAdditionalCameraData view;

        ColorAdjustments grade;
        float shown, lastShare = -1f;

        /// <summary>De -1, curado, a 1, sem cor nenhuma.</summary>
        public float Gloom { get; private set; }
        /// <summary>O que está na tela agora: acompanha devagar.</summary>
        public float Shown => shown;

        void Awake()
        {
            var volume = gameObject.AddComponent<Volume>();
            volume.isGlobal = true;
            volume.priority = 10f;
            volume.profile = ScriptableObject.CreateInstance<VolumeProfile>();
            grade = volume.profile.Add<ColorAdjustments>(true);
            Paint(0f);
        }

        float Wanted()
        {
            var hero = WorldAnchor.Hero;
            if (!GameSession.IsStory || hero == null) return 0f;
            float gloom = 0f;
            foreach (var (mark, value) in Steps)
                if (hero.Story.Has(mark)) gloom = value;
            return Gloom = gloom;
        }

        /// <summary>No vilarejo e no vale, inteiro; dentro das casas, metade; nas regiões, nada.</summary>
        float ShareHere()
        {
            string place = places.PlaceAt(WorldAnchor.Hero.transform.position);
            return Places.RegionOf(place) switch { "vale" or "vila" => 1f, null when place is "casa" or "estalagem" or "biblioteca" or "clinica" => 0.5f, _ => 0f };
        }

        void Update()
        {
            float wanted = Wanted();
            if (WorldAnchor.Hero == null) return;
            float share = ShareHere(), target = wanted * share;
            // trocar de lugar já escurece e abre a tela: assume a cor certa na hora. No mesmo lugar, muda sem se notar
            shown = share != lastShare ? target : Mathf.MoveTowards(shown, target, FadePerSecond * Time.deltaTime);
            lastShare = share;
            Paint(shown);
        }

        void Paint(float gloom)
        {
            bool used = Mathf.Abs(gloom) > 0.005f;
            if (view.renderPostProcessing != used) view.renderPostProcessing = used;
            if (!used) return;
            float dark = Mathf.Max(0f, gloom), bright = Mathf.Max(0f, -gloom);
            // de noite já é escuro: ali só a cor vai embora
            float daylight = 1f - 0.7f * DayLighting.DarknessAt(time.Clock.Hour);
            grade.saturation.value = -58f * dark + 20f * bright;
            grade.postExposure.value = (-0.55f * dark + 0.10f * bright) * daylight;
            grade.contrast.value = 9f * dark + 4f * bright;
            grade.colorFilter.value = Color.Lerp(Color.white, new Color(0.84f, 0.90f, 1f), dark) * Color.Lerp(Color.white, new Color(1f, 0.98f, 0.93f), bright);
        }
    }
}
