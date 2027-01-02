using EnchantedVale.UI;
using EnchantedVale.World;
using NUnit.Framework;
using UnityEngine;

namespace EnchantedVale.Tests
{
    public sealed class BoundsAndScreenTests
    {
        // telas em que 640x360 não cabe um número inteiro de vezes: é nelas que a interface saía borrada e maior que o mundo
        [TestCase(1280, 720, 2, 0f, 0f)]
        [TestCase(1920, 1080, 3, 0f, 0f)]
        [TestCase(1366, 768, 2, 21.5f, 12f)]
        [TestCase(1280, 800, 2, 0f, 20f)]
        [TestCase(1600, 900, 2, 80f, 45f)]
        [TestCase(2560, 1080, 3, 320f / 3f, 0f)]
        [TestCase(500, 300, 1, 0f, 0f)]
        public void InterfaceUsaOMesmoZoomDaCamera(int width, int height, int zoom, float marginX, float marginY)
        {
            var screen = new Vector2Int(width, height);
            Assert.AreEqual(zoom, PixelPanel.ZoomFor(screen));
            Assert.AreEqual(marginX, PixelPanel.MarginFor(screen).x, 0.01f);
            Assert.AreEqual(marginY, PixelPanel.MarginFor(screen).y, 0.01f);
        }

        [Test]
        public void CameraContinuaNaAreaQuandoOAlvoSaiDela()
        {
            var areas = new[] { new Rect(0f, 0f, 60f, 34f), new Rect(0f, 100f, 84f, 56f) };
            Assert.AreEqual(1, CameraFollow.AreaIndex(areas, new Vector2(42f, 120f), 0));
            Assert.AreEqual(1, CameraFollow.AreaIndex(areas, new Vector2(42f, 99.9f), 1), "um passo para fora não pode levar a câmera para outro mapa");
            Assert.AreEqual(0, CameraFollow.AreaIndex(areas, new Vector2(10f, 10f), 1));
        }

        [Test]
        public void GalinhaPerseguidaNaoVaiEmboraDoQuintal()
        {
            var home = new Vector2(10f, 10f);
            var chicken = home;
            for (int i = 0; i < 200; i++)
            {
                var hero = chicken + Vector2.left * 0.5f; // sempre colado nela, empurrando para a direita
                chicken = Critter.Escape(chicken, hero, home, 3f, _ => true) ?? chicken;
                Assert.LessOrEqual(Vector2.Distance(chicken, home), 3.001f);
            }
        }

        [Test]
        public void GalinhaDesviaDaParede()
        {
            var from = new Vector2(5f, 5f);
            var step = Critter.Escape(from, from + Vector2.left * 0.5f, from, 3f, p => p.x < 5.3f); // parede logo à direita
            Assert.IsTrue(step.HasValue, "há saída para os lados");
            Assert.Less(step.Value.x, 5.3f);
            Assert.IsNull(Critter.Escape(from, from + Vector2.left * 0.5f, from, 3f, _ => false), "encurralada, fica parada");
        }
    }
}
