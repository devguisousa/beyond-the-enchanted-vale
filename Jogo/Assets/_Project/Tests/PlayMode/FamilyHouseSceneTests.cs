using System;
using System.Collections;
using System.IO;
using EnchantedVale.Characters;
using EnchantedVale.Core;
using EnchantedVale.Player;
using EnchantedVale.World;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace EnchantedVale.Tests
{
    /// <summary>Joga a cena de verdade, com teclado simulado.</summary>
    public sealed class FamilyHouseSceneTests
    {
        Keyboard keyboard;
        PlayerController player;
        CharacterView view;

        [UnitySetUp]
        public IEnumerator SetUp()
        {
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
#if UNITY_EDITOR
            InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
#endif
            keyboard = InputSystem.AddDevice<Keyboard>("TestKeyboard");
            yield return SceneManager.LoadSceneAsync("FamilyHouseTest");
            player = UnityEngine.Object.FindFirstObjectByType<PlayerController>();
            view = player.GetComponent<CharacterView>();
            yield return null;
        }

        [TearDown]
        public void TearDown() => InputSystem.RemoveDevice(keyboard);

        [UnityTest]
        public IEnumerator AndaCorreEPara()
        {
            Vector2 start = player.transform.position;
            Hold(Key.D);
            yield return new WaitForSeconds(0.6f);
            float walked = player.transform.position.x - start.x;
            Assert.AreEqual(Gait.Walk, view.Gait);
            Assert.AreEqual(FacingView.East, view.Facing.View);
            Assert.That(walked, Is.InRange(0.7f, 1.4f));

            float from = player.transform.position.x;
            Hold(Key.D, Key.LeftShift);
            yield return new WaitForSeconds(0.6f);
            Assert.AreEqual(Gait.Run, view.Gait);
            Assert.Greater(player.transform.position.x - from, walked * 1.4f);

            Hold();
            yield return new WaitForSeconds(0.4f);
            Assert.AreEqual(Gait.Idle, view.Gait);
        }

        [UnityTest]
        public IEnumerator ACasaBloqueiaOCaminho()
        {
            Hold(Key.W);
            yield return new WaitForSeconds(2.5f);
            Assert.AreEqual(FacingView.North, view.Facing.View);
            Assert.AreEqual(Gait.Idle, view.Gait, "encostado na parede, não deve andar no lugar");
            // degraus da casa: base em 213 px a partir do topo
            Assert.Less(player.transform.position.y, (360f - 208f) / 32f);
        }

        [UnityTest]
        public IEnumerator CapturasParaRevisao()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            if (string.IsNullOrEmpty(folder)) Assert.Ignore("Defina VALE_SHOTS para gerar capturas.");
            var light = UnityEngine.Object.FindFirstObjectByType<DayNightPreview>();

            yield return Shot(folder, "dia");
            Hold(Key.D, Key.LeftShift);
            yield return new WaitForSeconds(0.45f);
            yield return Shot(folder, "correndo");
            Hold(Key.A, Key.S);
            yield return new WaitForSeconds(0.5f);
            light.SetImmediate(0.5f);
            yield return Shot(folder, "entardecer");
            Hold();
            yield return new WaitForSeconds(0.4f);
            light.SetImmediate(1f);
            yield return Shot(folder, "noite");
        }

        void Hold(params Key[] keys) => InputSystem.QueueStateEvent(keyboard, new KeyboardState(keys));

        static IEnumerator Shot(string folder, string name)
        {
            var target = new RenderTexture(1280, 720, 24);
            var camera = Camera.main;
            camera.targetTexture = target;
            yield return null;
            camera.Render();
            RenderTexture.active = target;
            var image = new Texture2D(1280, 720, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
            File.WriteAllBytes(Path.Combine(folder, name + ".png"), image.EncodeToPNG());
            RenderTexture.active = null;
            camera.targetTexture = null;
        }
    }
}
