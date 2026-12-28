using EnchantedVale.Settings;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace EnchantedVale.Combat
{
    /// <summary>Um efeito em cena: toca os quadros, ilumina em volta e some no fim.</summary>
    public sealed class Effect : MonoBehaviour
    {
        const float FadeSeconds = 0.15f;

        EffectClip clip;
        SpriteRenderer image;
        Light2D glow;
        int first, count;
        float start;
        bool loop;
        float progress = -1f;
        Transform followed;

        public float Elapsed => Time.time - start;

        /// <param name="part">Qual parte do clipe tocar, quando ele guarda uma por direção.</param>
        /// <param name="parts">Em quantas partes iguais o clipe se divide.</param>
        public static Effect Play(EffectLibrary library, EffectClip clip, Vector2 position, int order = 20, bool flip = false, int part = 0, int parts = 1, bool loop = false)
        {
            var go = new GameObject("Effect");
            // alinhado aos pixels, para não tremer
            go.transform.position = new Vector3(Mathf.Round(position.x * 32f) / 32f, Mathf.Round(position.y * 32f) / 32f);
            var effect = go.AddComponent<Effect>();
            effect.clip = clip;
            effect.count = clip.frames.Length / parts;
            effect.first = part * effect.count;
            effect.loop = loop;
            effect.start = Time.time;
            effect.image = go.AddComponent<SpriteRenderer>();
            effect.image.sharedMaterial = library.material;
            effect.image.sortingOrder = order;
            effect.image.flipX = flip;
            effect.image.sprite = clip.frames[effect.first];
            if (clip.light.maxColorComponent > 0f && GameSettings.EffectLights) effect.AddLight();
            return effect;
        }

        /// <summary>Quem chama diz em que ponto o efeito está, de 0 a 1. Ele não anda sozinho nem termina.</summary>
        public void Guide(float value) => progress = Mathf.Clamp01(value);
        bool IsGuided => progress >= 0f;

        /// <summary>Acompanha alguém enquanto toca.</summary>
        public Effect Follow(Transform target)
        {
            followed = target;
            return this;
        }

        // depois de todos andarem, para não ficar um quadro atrás
        void LateUpdate()
        {
            if (followed != null) transform.position = followed.position;
        }

        void AddLight()
        {
            glow = gameObject.AddComponent<Light2D>();
            glow.lightType = Light2D.LightType.Point;
            glow.color = clip.light;
            glow.pointLightInnerRadius = 0.2f;
            glow.pointLightOuterRadius = clip.lightRadius;
            glow.falloffIntensity = 0.6f;
            glow.intensity = 1f;
        }

        void Update()
        {
            int frame = (int)(Elapsed * clip.fps);
            if (IsGuided) frame = Mathf.Min(count - 1, (int)(progress * count));
            else if (loop) frame %= count;
            else if (frame >= count)
            {
                Destroy(gameObject);
                return;
            }
            image.sprite = clip.frames[first + frame];
            if (glow == null) return;
            float left = IsGuided ? Mathf.Lerp(0.35f, 1f, progress) : loop ? 1f : (count / clip.fps - Elapsed) / FadeSeconds;
            glow.intensity = Mathf.Clamp01(left) * (0.9f + 0.2f * Mathf.PerlinNoise(Time.time * 14f, 0f));
        }

        public void Stop() => Destroy(gameObject);
    }
}
