using System;
using System.Collections;
using EnchantedVale.Combat;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Story
{
    /// <summary>Bater ferro a dois: o ferreiro bate, um anel se fecha sobre a brasa, e a resposta é quando ele encosta. Errar não acaba o jogo.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class HammerGame : MonoBehaviour
    {
        public const int Blows = 10, Good = 7;
        const float FirstBeat = 1.5f, LastBeat = 1.05f, Strike = 0.62f, Window = 0.15f, FrameSeconds = 0.05f;
        const int FirstSwing = 2, LastSwing = 6;

        [Tooltip("O anel fechando, do mais aberto ao mais justo.")]
        [SerializeField] Sprite[] ring;
        [SerializeField] Sprite[] sparks;

        /// <summary>Nos testes, ninguém erra.</summary>
        public static bool PlaysItself;

        SpriteRenderer image;

        void Awake()
        {
            image = GetComponent<SpriteRenderer>();
            image.enabled = false;
        }

        /// <param name="smith">Ergue e baixa o corpo do ferreiro na batida dele.</param>
        /// <param name="swing">O quadro do golpe do herói. Negativo: parado.</param>
        /// <param name="iron">Verdadeiro na bigorna. Falso no lago: puxar rede tem o mesmo ritmo, com outro som.</param>
        public IEnumerator Play(Action<bool> smith, Action<int> swing, Action<string> say, Func<bool> quit, Action<int> done, bool iron = true)
        {
            int good = 0;
            image.enabled = true;
            for (int blow = 0; blow < Blows && !quit(); blow++)
            {
                float beat = Mathf.Lerp(FirstBeat, LastBeat, blow / (Blows - 1f)), target = beat * Strike, struck = -1f;
                bool hit = false;
                SoundPlayer.Play(iron ? Sfx.Forge : Sfx.Rustle, 0.6f);
                yield return null;
                for (float t = 0f; t < beat && !quit(); t += Time.deltaTime)
                {
                    smith(t < 0.12f || t > beat - 0.2f);
                    if (struck < 0f && (PlaysItself ? t >= target : WasPressed()))
                    {
                        struck = t;
                        hit = Mathf.Abs(t - target) <= Window;
                        SoundPlayer.Play(iron ? hit ? Sfx.Forge : Sfx.Block : hit ? Sfx.Water : Sfx.BubblePop);
                        if (hit)
                        {
                            good++;
                            if (iron) CameraShake.Kick(1.2f);
                        }
                        say(hit ? good.ToString() : t < target ? "Cedo!" : "Tarde!");
                    }
                    float since = struck < 0f ? -1f : t - struck;
                    int frame = FirstSwing + (int)(since / FrameSeconds);
                    swing(since < 0f || frame > LastSwing ? -1 : frame);
                    int spark = (int)(since / FrameSeconds);
                    image.sprite = since < 0f ? ring[Mathf.Min(ring.Length - 1, (int)(t / target * (ring.Length - 1)))] : hit && spark < sparks.Length ? sparks[spark] : null;
                    yield return null;
                }
                if (struck < 0f && !quit()) say(iron ? "Bate!" : "Puxa!");
            }
            swing(-1);
            image.enabled = false;
            done(good);
        }

        static bool WasPressed()
        {
            var keys = Keyboard.current;
            bool key = keys != null && (keys.eKey.wasPressedThisFrame || keys.spaceKey.wasPressedThisFrame || keys.jKey.wasPressedThisFrame || keys.enterKey.wasPressedThisFrame);
            return key || Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame;
        }
    }
}
