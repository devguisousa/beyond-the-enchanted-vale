using System;
using EnchantedVale.Settings;
using UnityEngine;

namespace EnchantedVale.World
{
    /// <summary>
    /// O que voa em volta da câmera, conforme a hora: borboletas e folhas de dia, vaga-lumes à noite.
    /// São poucos, sempre os mesmos: quem sai da tela volta pelo outro lado.
    /// </summary>
    public sealed class AmbientLife : MonoBehaviour
    {
        const float HalfWidth = 11f, HalfHeight = 6.6f;

        [Serializable]
        public sealed class Kind
        {
            public string name;
            [Tooltip("Uma sequência por cor, todas do mesmo tamanho.")] public Sprite[] frames;
            public int variants = 1, count = 6;
            public float fps = 8f, speed = 0.6f, wander = 1.2f;
            [Tooltip("Vento: soma à direção de cada um.")] public Vector2 drift;
            [Tooltip("0 = de dia, 1 = de noite.")] public float darkness;
            [Tooltip("Acende e apaga devagar.")] public bool blinks;
            [Tooltip("A qualquer hora: neve e fuligem.")] public bool always;
        }

        sealed class Mote { public SpriteRenderer Image; public Kind Kind; public float Seed; public int Variant; public Vector2 Place; }

        [SerializeField] Kind[] kinds;
        [SerializeField] GameTime time;
        [SerializeField] Material lit, unlit;
        [Tooltip("Onde há céu aberto.")]
        [SerializeField] Rect[] outdoors;

        Mote[] motes;
        Transform view;

        public int Visible { get; private set; }
        /// <summary>De 1, dia comum, a 0: as borboletas vão embora do vilarejo que escurece. Folha e vaga-lume ficam.</summary>
        public float Gladness { get; set; } = 1f;

        void Start()
        {
            if (time == null) time = WorldAnchor.Time;
            view = Camera.main.transform;
            var all = new System.Collections.Generic.List<Mote>();
            foreach (var kind in kinds)
                for (int i = 0; i < kind.count; i++)
                {
                    var image = new GameObject(kind.name).AddComponent<SpriteRenderer>();
                    image.transform.SetParent(transform, false);
                    image.sharedMaterial = kind.blinks ? unlit : lit;
                    image.sortingOrder = 25;
                    all.Add(new Mote { Image = image, Kind = kind, Seed = UnityEngine.Random.value * 100f, Variant = i % kind.variants, Place = (Vector2)view.position + new Vector2(UnityEngine.Random.Range(-HalfWidth, HalfWidth), UnityEngine.Random.Range(-HalfHeight, HalfHeight)) });
                }
            motes = all.ToArray();
        }

        void LateUpdate()
        {
            Vector2 center = view.position;
            bool open = GameSettings.AmbientLife && Array.Exists(outdoors, o => o.Contains(center));
            float dark = open ? DayLighting.DarknessAt(time.Clock.Hour) : 0f;
            Visible = 0;
            foreach (var mote in motes)
            {
                var kind = mote.Kind;
                // cada um tem a própria hora de aparecer, para não surgirem todos juntos
                float amount = !open || kind.name == "Butterfly" && mote.Seed % 1f >= Gladness ? 0f : kind.always ? 1f : Mathf.Clamp01(1f - Mathf.Abs(dark - kind.darkness) * 2.4f - mote.Seed % 1f * 0.3f);
                mote.Image.enabled = amount > 0.02f;
                if (!mote.Image.enabled) continue;
                Visible++;
                Move(mote, center);
                float glow = kind.blinks ? Mathf.Clamp01(Mathf.Sin(Time.time * 1.3f + mote.Seed * 7f) * 1.6f + 0.35f) : 1f;
                mote.Image.color = new Color(1f, 1f, 1f, amount * glow);
                int length = kind.frames.Length / kind.variants;
                mote.Image.sprite = kind.frames[mote.Variant * length + (int)(Time.time * kind.fps + mote.Seed * 5f) % length];
            }
        }

        static void Move(Mote mote, Vector2 center)
        {
            float t = Time.time * 0.35f + mote.Seed;
            Vector2 wander = new Vector2(Mathf.PerlinNoise(t, mote.Seed) - 0.5f, Mathf.PerlinNoise(mote.Seed, t) - 0.5f) * (2f * mote.Kind.wander);
            Vector2 velocity = wander * mote.Kind.speed + mote.Kind.drift;
            mote.Place += velocity * Time.deltaTime;
            Vector2 offset = mote.Place - center;
            offset.x = Mathf.Repeat(offset.x + HalfWidth, HalfWidth * 2f) - HalfWidth;
            offset.y = Mathf.Repeat(offset.y + HalfHeight, HalfHeight * 2f) - HalfHeight;
            mote.Place = center + offset;
            mote.Image.transform.position = new Vector3(Mathf.Round(mote.Place.x * 32f) / 32f, Mathf.Round(mote.Place.y * 32f) / 32f);
            mote.Image.flipX = velocity.x < 0f;
        }
    }
}
