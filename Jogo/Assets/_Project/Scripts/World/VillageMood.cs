using System;
using EnchantedVale.Saving;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.World
{
    /// <summary>
    /// O vilarejo escurece conforme a verdade aparece (decisões 098 e 194), um degrau por capítulo: some a cor, o dia fica pesado, a névoa
    /// entra, as plantas morrem uma a uma, lampiões e janelas deixam de acender e a música do dia se cala. Nada muda à vista do jogador.
    /// Quando tudo se resolve, volta tudo, e mais vivo do que era. As regiões têm as próprias cores e ficam de fora.
    /// </summary>
    public sealed class VillageMood : MonoBehaviour
    {
        // quanto já escureceu quando a história chega a cada marca. A última que existir vale
        static readonly (string mark, float gloom)[] Steps =
        {
            ("Capitulo:2", 0.10f), ("Capitulo:3", 0.20f), ("Capitulo:4", 0.31f), ("Capitulo:5", 0.43f), ("Capitulo:6", 0.55f), ("Cena:mes_dezesseis", 0.62f),
            ("FestaGrande", 0f), ("LinaLevada", 0.74f), // a melhor noite do ano, e o que vem depois dela
            ("Capitulo:8", 0.80f), ("Capitulo:9", 0.90f), ("Capitulo:10", 1f), (Healed, -1f),
        };
        /// <summary>A marca do fim da história: a vida volta.</summary>
        public const string Healed = "Vilarejo:curado";
        /// <summary>Daqui em diante, de dia toca a música da noite, e os pássaros param.</summary>
        public const float QuietFrom = 0.5f;
        const float FadePerSecond = 0.02f, MistFrom = 0.28f, OutX = 12.5f, OutY = 8.5f, CheckEvery = 0.5f;

        /// <summary>Uma planta, e o que ela vira. Sem desenho novo, ela some.</summary>
        [Serializable]
        struct Withering
        {
            public SpriteRenderer image;
            public Sprite dead;
            [Tooltip("Com quanto de escuridão ela morre.")] public float at;
        }

        [Serializable]
        struct Failing
        {
            public NightGlow light;
            public float at;
        }

        [SerializeField] GameTime time;
        [SerializeField] MusicDirector places;
        [SerializeField] UniversalAdditionalCameraData view;
        [SerializeField] Withering[] plants;
        [SerializeField] Failing[] lights;
        [SerializeField] SpriteRenderer[] mists;
        [Tooltip("Passarinhos: vão embora quando a música do dia para.")] [SerializeField] GameObject[] birds;
        [SerializeField] AmbientLife air;

        ColorAdjustments grade;
        Vignette edge;
        Sprite[] alive;
        SpriteLoop[] sways;
        bool[] isDead;
        float shown, lastShare = -1f, nextCheck;

        /// <summary>De -1, curado, a 1, no fundo do poço.</summary>
        public float Gloom { get; private set; }
        /// <summary>O que está na tela agora: acompanha devagar.</summary>
        public float Shown => shown;
        public int DeadPlants => Array.FindAll(isDead, d => d).Length;
        public int BrokenLights => Array.FindAll(lights, l => l.light.IsBroken).Length;
        public int Plants => plants.Length;

        void Awake()
        {
            var volume = gameObject.AddComponent<Volume>();
            volume.isGlobal = true;
            volume.priority = 10f;
            volume.profile = ScriptableObject.CreateInstance<VolumeProfile>();
            grade = volume.profile.Add<ColorAdjustments>(true);
            edge = volume.profile.Add<Vignette>(true);
            edge.color.value = new Color(0.02f, 0.02f, 0.06f);
            edge.smoothness.value = 0.55f;
            alive = Array.ConvertAll(plants, p => p.image.sprite);
            sways = Array.ConvertAll(plants, p => p.image.GetComponent<SpriteLoop>());
            isDead = new bool[plants.Length];
            Paint(0f);
        }

        float Wanted()
        {
            var hero = WorldAnchor.Hero;
            if (!GameSession.IsStory || hero == null) return Gloom = 0f;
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
            if (WorldAnchor.Hero == null) return;
            float wanted = Wanted(), share = ShareHere(), target = wanted * share;
            // trocar de lugar já escurece e abre a tela: assume a cor certa na hora. No mesmo lugar, muda sem se notar
            shown = share != lastShare ? target : Mathf.MoveTowards(shown, target, FadePerSecond * Time.deltaTime);
            places.Muffled = wanted >= QuietFrom && share > 0f;
            Paint(shown);
            if (share == lastShare && Time.time < nextCheck) return;
            nextCheck = Time.time + CheckEvery;
            lastShare = share;
            Wither(wanted);
        }

        /// <summary>Planta e lampião mudam só fora da tela.</summary>
        void Wither(float gloom)
        {
            Vector2 hero = WorldAnchor.Hero.transform.position;
            bool Seen(Vector2 place) => Mathf.Abs(place.x - hero.x) < OutX && Mathf.Abs(place.y - hero.y) < OutY;
            for (int i = 0; i < plants.Length; i++)
            {
                bool dies = gloom >= plants[i].at;
                if (dies == isDead[i] || Seen(plants[i].image.transform.position)) continue;
                isDead[i] = dies;
                if (sways[i] != null) sways[i].enabled = !dies;
                plants[i].image.sprite = dies && plants[i].dead != null ? plants[i].dead : alive[i];
                plants[i].image.enabled = !dies || plants[i].dead != null;
            }
            foreach (var l in lights)
                if (l.light.IsBroken != gloom >= l.at && !Seen(l.light.transform.position)) l.light.IsBroken = gloom >= l.at;
            air.Gladness = 1f - Mathf.InverseLerp(0.1f, 0.45f, gloom);
            foreach (var bird in birds)
                if (bird.activeSelf != gloom < QuietFrom && !Seen(bird.transform.position)) bird.SetActive(gloom < QuietFrom);
        }

        void Paint(float gloom)
        {
            bool used = Mathf.Abs(gloom) > 0.005f;
            if (view.renderPostProcessing != used) view.renderPostProcessing = used;
            float dark = Mathf.Max(0f, gloom), bright = Mathf.Max(0f, -gloom);
            float mist = Mathf.InverseLerp(MistFrom, 0.85f, dark) * 0.85f + (dark > MistFrom ? 0.15f : 0f);
            foreach (var m in mists)
            {
                if (m.enabled != mist > 0f) m.enabled = mist > 0f;
                m.color = new Color(1f, 1f, 1f, mist);
            }
            if (!used) return;
            // de noite já é escuro: ali vai embora a cor, e a borda se fecha
            float daylight = 1f - DayLighting.DarknessAt(time.Clock.Hour);
            grade.saturation.value = -58f * dark + 20f * bright;
            grade.postExposure.value = (-1.25f * dark + 0.12f * bright) * daylight;
            grade.contrast.value = 16f * dark * daylight + 4f * bright;
            grade.colorFilter.value = Color.Lerp(Color.white, new Color(0.78f, 0.87f, 1f), dark) * Color.Lerp(Color.white, new Color(1f, 0.98f, 0.93f), bright);
            edge.intensity.value = (0.26f + 0.20f * daylight) * dark;
        }
    }
}
