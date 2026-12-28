using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Menu
{
    /// <summary>
    /// A casa à noite, atrás do menu inicial. A luz treme, a fumaça sobe, a neblina passa, e na mata alguém olha de volta:
    /// os olhos se fecham quando o mouse chega perto. Medidas em pixels do desenho, a partir do canto de cima, à esquerda.
    /// </summary>
    public sealed class TitleScene : MonoBehaviour
    {
        const float Ppu = 32f, Width = 640f, Height = 360f;
        const float SmokeFps = 9f, GazeReach = 46f;
        const int Fireflies = 13, Moths = 3, EyeFrames = 4;
        const int NightOrder = -20, LightOrder = -19, SmokeOrder = -18, EyeOrder = -17, MistOrder = -16, FireflyOrder = -15, MothOrder = -14;
        // as mesmas posições de Arte/pixellab/tela_inicial.py
        static readonly Vector2 LightCenter = new(200f, 268f), SmokeCenter = new(258f, 44f), Lamp = new(250f, 264f);
        /// <summary>Vãos entre as árvores, fora do caminho dos botões.</summary>
        static readonly Vector2[] Gaps = { new(337, 187), new(37, 166), new(13, 252), new(301, 130), new(64, 98), new(364, 236), new(627, 216), new(629, 320) };
        static readonly Rect[] Meadows = { new(262, 236, 130, 110), new(14, 300, 120, 50), new(300, 160, 80, 60), new(392, 300, 60, 44) };
        static readonly (float y, float speed)[] Mists = { (182f, 5f), (322f, -3.5f) };

        [SerializeField] Material material;
        [SerializeField] Sprite night;
        [SerializeField] Sprite[] lights, smoke, eyes, firefly, moth, mist;

        /// <summary>Um vaga-lume: passeia em volta de um ponto e pisca no próprio compasso.</summary>
        sealed class Wanderer { public SpriteRenderer Image; public Vector2 Home; public float Phase, Pace, Reach; }

        readonly List<Wanderer> fireflies = new(), moths = new();
        readonly List<SpriteRenderer> mists = new();
        SpriteRenderer glow, plume, gaze;
        Camera view;
        float nextFlicker, gazeStart, gazeEnd, nextGaze;
        int watcher;

        /// <summary>Há olhos abertos na mata agora.</summary>
        public bool IsWatched => gaze.enabled;

        void Start()
        {
            view = Camera.main;
            Add("Night", night, NightOrder, new Vector2(Width, Height) / 2f);
            glow = Add("Light", lights[0], LightOrder, LightCenter);
            plume = Add("Smoke", smoke[0], SmokeOrder, SmokeCenter);
            gaze = Add("Eyes", eyes[0], EyeOrder, Gaps[0]);
            gaze.enabled = false;
            nextGaze = Time.unscaledTime + Random.Range(3f, 6f);
            for (int i = 0; i < Mists.Length; i++)
                for (int copy = 0; copy < 2; copy++) mists.Add(Add("Mist", mist[i], MistOrder, new Vector2(Width * (copy + 0.5f), Mists[i].y)));
            for (int i = 0; i < Fireflies; i++)
            {
                var meadow = Meadows[i % Meadows.Length];
                fireflies.Add(new Wanderer { Image = Add("Firefly", firefly[0], FireflyOrder, meadow.center), Home = new Vector2(Random.Range(meadow.xMin, meadow.xMax), Random.Range(meadow.yMin, meadow.yMax)), Phase = Random.value * 50f, Pace = Random.Range(0.6f, 1.2f), Reach = Random.Range(8f, 20f) });
            }
            for (int i = 0; i < Moths; i++)
                moths.Add(new Wanderer { Image = Add("Moth", moth[0], MothOrder, Lamp), Home = Lamp, Phase = Random.value * 50f, Pace = Random.Range(2.2f, 3.4f), Reach = Random.Range(7f, 13f) });
        }

        void Update()
        {
            float now = Time.unscaledTime;
            if (now >= nextFlicker)
            {
                // quase sempre firme; de vez em quando, um sopro
                glow.sprite = lights[Random.value < 0.45f ? 0 : Random.Range(0, lights.Length)];
                nextFlicker = now + Random.Range(0.09f, 0.26f);
            }
            plume.sprite = smoke[(int)(now * SmokeFps) % smoke.Length];
            for (int i = 0; i < mists.Count; i++)
            {
                var (y, speed) = Mists[i / 2];
                Place(mists[i], new Vector2(Mathf.Repeat(now * speed, Width) + (i % 2 - 0.5f) * Width, y));
            }
            foreach (var bug in fireflies)
            {
                float t = now * bug.Pace + bug.Phase, spark = Mathf.PerlinNoise(t * 0.55f, bug.Phase);
                Place(bug.Image, bug.Home + bug.Reach * new Vector2(Mathf.PerlinNoise(t * 0.21f, 3f) * 2f - 1f, Mathf.PerlinNoise(7f, t * 0.24f) * 2f - 1f));
                bug.Image.sprite = firefly[spark > 0.56f ? 2 : spark > 0.47f ? 1 : 0];
                bug.Image.enabled = spark > 0.36f;
            }
            foreach (var bug in moths)
            {
                float t = now * bug.Pace + bug.Phase, reach = bug.Reach * (0.6f + 0.8f * Mathf.PerlinNoise(t * 0.7f, 1f));
                Place(bug.Image, bug.Home + new Vector2(Mathf.Cos(t) * reach, Mathf.Sin(t * 1.3f) * reach * 0.7f));
                bug.Image.sprite = moth[(int)(now * 14f + bug.Phase) % moth.Length];
            }
            Watch(now);
        }

        // ---------------------------------------------------------------- os olhos
        void Watch(float now)
        {
            if (!gaze.enabled)
            {
                if (now < nextGaze) return;
                int place = Random.Range(0, Gaps.Length);
                if (IsPointerNear(Gaps[place])) return;
                Appear(place, now);
            }
            float left = gazeEnd - now, age = now - gazeStart;
            if (left > 0.12f && IsPointerNear(PlaceOf(gaze))) gazeEnd = now + 0.1f;
            if (left <= 0f)
            {
                gaze.enabled = false;
                nextGaze = now + Random.Range(5f, 13f);
                return;
            }
            // abre, encara, olha para o lado e pisca
            int pose = age < 0.14f || left < 0.12f ? 0 : age % 2.3f is > 2.05f and < 2.17f ? 3 : age % 3.7f > 2.6f ? 2 : 1;
            gaze.sprite = eyes[watcher * EyeFrames + pose];
        }

        void Appear(int place, float now)
        {
            watcher = Random.Range(0, eyes.Length / EyeFrames);
            Place(gaze, Gaps[place]);
            gaze.enabled = true;
            gazeStart = now;
            gazeEnd = now + Random.Range(2.4f, 5.5f);
        }

        /// <summary>Faz alguém olhar agora, de um lugar certo.</summary>
        public void Peek(int place)
        {
            Appear(place, Time.unscaledTime);
            gazeStart -= 0.2f;
        }

        bool IsPointerNear(Vector2 place)
        {
            var mouse = Mouse.current;
            if (mouse == null) return false;
            Vector2 world = view.ScreenToWorldPoint(mouse.position.ReadValue());
            return Vector2.Distance(new Vector2(world.x * Ppu + Width / 2f, Height / 2f - world.y * Ppu), place) < GazeReach;
        }

        // ---------------------------------------------------------------- medidas
        SpriteRenderer Add(string part, Sprite sprite, int order, Vector2 place)
        {
            var go = new GameObject(part);
            go.transform.SetParent(transform);
            var image = go.AddComponent<SpriteRenderer>();
            image.sharedMaterial = material;
            image.sprite = sprite;
            image.sortingOrder = order;
            Place(image, place);
            return image;
        }

        static void Place(SpriteRenderer image, Vector2 place) =>
            image.transform.position = new Vector3((Mathf.Round(place.x) - Width / 2f) / Ppu, (Height / 2f - Mathf.Round(place.y)) / Ppu);

        static Vector2 PlaceOf(SpriteRenderer image) =>
            new(image.transform.position.x * Ppu + Width / 2f, Height / 2f - image.transform.position.y * Ppu);
    }
}
