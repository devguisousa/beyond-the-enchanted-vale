using System;
using System.Collections;
using System.IO;
using EnchantedVale.Characters;
using EnchantedVale.Core;
using EnchantedVale.Dialogue;
using EnchantedVale.NPCs;
using EnchantedVale.Player;
using EnchantedVale.World;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.UIElements;

namespace EnchantedVale.Tests
{
    /// <summary>Joga a cena de verdade, com teclado simulado.</summary>
    public sealed class ValleyRoadTests
    {
        const float MapHeight = 34f;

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
            yield return SceneManager.LoadSceneAsync("ValleyRoad");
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
            Assert.Less(player.transform.position.y, MapHeight - 18.8f, "não pode entrar na casa");
        }

        [UnityTest]
        public IEnumerator CameraSegueOHeroi()
        {
            Hold(Key.D, Key.LeftShift);
            yield return new WaitForSeconds(1f);
            Assert.AreEqual(player.transform.position.x, Camera.main.transform.position.x, 0.1f);
            // no canto do mapa, a câmera para antes da borda
            Hold();
            yield return Place(2f, 20f);
            Assert.AreEqual(10f, Camera.main.transform.position.x, 0.05f);
        }

        [UnityTest]
        public IEnumerator PlacaPodeSerLida()
        {
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            yield return Place(36.7f, 20.4f);
            yield return Tap(Key.E);
            Assert.IsTrue(box.IsOpen);
            StringAssert.StartsWith("À esquerda", box.Session.Line);
        }

        [UnityTest]
        public IEnumerator EstradaDoSulEstaFechada()
        {
            yield return Place(34.6f, 24f);
            Hold(Key.S);
            yield return new WaitForSeconds(2f);
            Assert.Greater(player.transform.position.y, MapHeight - 25.6f);
        }

        [UnityTest]
        public IEnumerator PortaoDaPassagemParaOVilarejo()
        {
            yield return Place(47f, 10f);
            Hold(Key.W, Key.LeftShift);
            yield return new WaitForSeconds(1.8f);
            Assert.Greater(player.transform.position.y, MapHeight - 6f);
        }

        [UnityTest]
        public IEnumerator ArvoreFicaTransparenteComOHeroiAtras()
        {
            var tree = Array.Find(UnityEngine.Object.FindObjectsByType<FadeWhenCovering>(FindObjectsSortMode.None), f => f.name.StartsWith("arvore"));
            var image = tree.GetComponent<SpriteRenderer>();
            yield return Place(tree.transform.position.x, MapHeight - tree.transform.position.y - 2.5f);
            yield return new WaitForSeconds(0.4f);
            Assert.Less(image.color.a, 0.6f);
            yield return Place(12.4f, 21.1f);
            yield return new WaitForSeconds(0.4f);
            Assert.AreEqual(1f, image.color.a, 0.01f);
        }

        /// <summary>Leva o herói a um ponto do mapa, em tiles a partir do alto à esquerda.</summary>
        IEnumerator Place(float x, float yFromTop)
        {
            var point = new Vector2(x, MapHeight - yFromTop);
            player.GetComponent<Rigidbody2D>().position = point;
            player.transform.position = point;
            yield return new WaitForFixedUpdate();
            yield return null;
            yield return null;
        }

        [UnityTest]
        public IEnumerator ConversaComMorgana()
        {
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            yield return WalkToMorgana();
            yield return Tap(Key.E);
            Assert.IsTrue(box.IsOpen, "a conversa deveria abrir");
            Assert.AreEqual(0, box.Session.LineIndex);
            StringAssert.StartsWith("...Você", box.Session.Line);

            // durante a conversa, o herói não anda
            Vector2 before = player.transform.position;
            Hold(Key.A);
            yield return new WaitForSeconds(0.4f);
            Assert.Less(Vector2.Distance(before, player.transform.position), 0.05f);
            Hold();
            yield return null;

            for (int i = 0; i < 20 && box.IsOpen; i++) yield return Tap(Key.E);
            Assert.IsFalse(box.IsOpen, "a conversa deveria terminar");
            yield return null;
            Assert.IsTrue(player.CanAct);

            // na segunda vez, a fala é outra
            yield return Tap(Key.E);
            Assert.IsTrue(box.IsOpen);
            StringAssert.StartsWith("De novo?", box.Session.Line);
        }

        [UnityTest]
        public IEnumerator MorganaPasseia()
        {
            var morgana = UnityEngine.Object.FindFirstObjectByType<NpcController>();
            Vector2 start = morgana.transform.position;
            yield return new WaitForSeconds(1f);
            Assert.Greater(Vector2.Distance(start, morgana.transform.position), 0.6f);
            Assert.AreEqual(Gait.Walk, morgana.GetComponent<CharacterView>().Gait);
        }

        IEnumerator WalkToMorgana()
        {
            var morgana = UnityEngine.Object.FindFirstObjectByType<NpcController>().transform;
            Hold(Key.D, Key.LeftShift);
            float limit = Time.time + 6f;
            while (Vector2.Distance(player.transform.position, morgana.position) > 1.15f && Time.time < limit) yield return null;
            Hold();
            yield return new WaitForSeconds(0.3f);
            Assert.AreEqual(Gait.Idle, morgana.GetComponent<CharacterView>().Gait, "ela deveria parar perto do herói");
        }

        IEnumerator Tap(Key key)
        {
            Hold(key);
            yield return null;
            Hold();
            yield return null;
        }

        [UnityTest]
        public IEnumerator CapturasParaRevisao()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            if (string.IsNullOrEmpty(folder)) Assert.Ignore("Defina VALE_SHOTS para gerar capturas.");
            var light = UnityEngine.Object.FindFirstObjectByType<DayNightPreview>();

            yield return Shot(folder, "casa");
            yield return WalkToMorgana();
            yield return Tap(Key.E);
            yield return Tap(Key.E);
            yield return Shot(folder, "morgana");
            for (int i = 0; i < 20 && !player.CanAct; i++) yield return Tap(Key.E);

            yield return Place(25.4f, 18.9f);
            yield return Shot(folder, "pedras");
            yield return Place(36.4f, 20.6f);
            yield return Tap(Key.E);
            yield return Tap(Key.E);
            yield return Shot(folder, "placa");
            for (int i = 0; i < 20 && !player.CanAct; i++) yield return Tap(Key.E);

            yield return Place(34.6f, 23.6f);
            Hold(Key.S);
            yield return new WaitForSeconds(0.5f);
            Hold();
            yield return Shot(folder, "estrada_fechada");
            yield return Place(47f, 11.4f);
            Hold(Key.W);
            yield return new WaitForSeconds(0.5f);
            light.SetImmediate(0.5f);
            yield return Shot(folder, "portao");
            light.SetImmediate(1f);
            yield return Shot(folder, "portao_noite");
        }

        void Hold(params Key[] keys) => InputSystem.QueueStateEvent(keyboard, new KeyboardState(keys));

        static IEnumerator Shot(string folder, string name)
        {
            var target = new RenderTexture(1280, 720, 24);
            var camera = Camera.main;
            camera.targetTexture = target;
            yield return null;
            camera.Render();
            // a interface não passa pela câmera: desenha por cima, na mesma textura
            var panel = UnityEngine.Object.FindFirstObjectByType<UIDocument>().panelSettings;
            panel.targetTexture = target;
            yield return null;
            yield return null;
            RenderTexture.active = target;
            var image = new Texture2D(1280, 720, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
            File.WriteAllBytes(Path.Combine(folder, name + ".png"), image.EncodeToPNG());
            RenderTexture.active = null;
            panel.targetTexture = null;
            camera.targetTexture = null;
        }
    }
}
