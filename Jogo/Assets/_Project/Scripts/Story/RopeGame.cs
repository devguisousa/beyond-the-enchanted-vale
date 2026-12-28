using System;
using System.Collections;
using EnchantedVale.Sound;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Story
{
    /// <summary>Pular corda: a corda gira cada vez mais depressa, e é preciso estar no ar quando ela raspa no chão.</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public sealed class RopeGame : MonoBehaviour
    {
        public const int Good = 12, Most = 60;
        const float FirstTurn = 1.3f, LastTurn = 0.68f, Faster = 0.035f, HopSeconds = 0.44f, HopHeight = 0.42f, Clear = 0.1f, Ground = 0.5f;

        [SerializeField] Sprite[] frames;

        /// <summary>Nos testes, ninguém erra.</summary>
        public static bool PlaysItself;

        SpriteRenderer rope;

        void Awake()
        {
            rope = GetComponent<SpriteRenderer>();
            rope.enabled = false;
        }

        /// <param name="place">Põe o herói em um ponto.</param>
        /// <param name="counted">Um pulo certo, com a conta de agora.</param>
        /// <param name="done">A conta final.</param>
        public IEnumerator Play(Vector2 ground, Action<Vector2> place, Action<int> counted, Func<bool> quit, Action<int> done)
        {
            int count = 0;
            // a primeira volta começa com a corda no alto, devagar, para dar tempo de entender
            float turn = FirstTurn, phase = 0f, hop = -1f;
            bool missed = false;
            transform.position = ground;
            rope.enabled = true;
            yield return null;
            while (!missed && count < (PlaysItself ? Good : Most) && !quit())
            {
                float before = phase;
                phase += Time.deltaTime / turn;
                bool wants = WasPressed() || PlaysItself && phase < Ground && phase > Ground - HopSeconds * 0.5f / turn;
                if (hop < 0f && wants)
                {
                    hop = 0f;
                    SoundPlayer.Play(Sfx.Dodge);
                }
                if (hop >= 0f && (hop += Time.deltaTime / HopSeconds) >= 1f) hop = -1f;
                float height = hop < 0f ? 0f : Mathf.Sin(hop * Mathf.PI) * HopHeight;
                place(ground + Vector2.up * height);
                if (before < Ground && phase >= Ground)
                {
                    SoundPlayer.Play(Sfx.StepGrass);
                    if (height < Clear) missed = true;
                    else
                    {
                        counted(++count);
                        turn = Mathf.Max(LastTurn, turn - Faster);
                    }
                }
                phase %= 1f;
                Show(phase);
                yield return null;
            }
            place(ground);
            if (missed)
            {
                Show(Ground);
                SoundPlayer.Play(Sfx.Hit);
                yield return new WaitForSeconds(0.5f);
            }
            rope.enabled = false;
            done(count);
        }

        void Show(float phase)
        {
            rope.sprite = frames[(int)(phase * frames.Length) % frames.Length];
            // descendo, passa na frente do corpo. Subindo, por trás
            rope.sortingOrder = phase is > 0.2f and < 0.55f ? 1 : -1;
        }

        static bool WasPressed()
        {
            var keys = Keyboard.current;
            bool key = keys != null && (keys.eKey.wasPressedThisFrame || keys.spaceKey.wasPressedThisFrame || keys.jKey.wasPressedThisFrame || keys.enterKey.wasPressedThisFrame);
            return key || Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame;
        }
    }
}
