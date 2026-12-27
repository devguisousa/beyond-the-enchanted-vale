using EnchantedVale.Characters;
using EnchantedVale.Core;
using EnchantedVale.Player;
using NUnit.Framework;
using UnityEngine;

namespace EnchantedVale.Tests
{
    public sealed class MovementTests
    {
        const float Dt = 0.02f;

        [TestCase(0, -1, FacingView.South, false)]
        [TestCase(1, -1, FacingView.SouthEast, false)]
        [TestCase(1, 0, FacingView.East, false)]
        [TestCase(1, 1, FacingView.NorthEast, false)]
        [TestCase(0, 1, FacingView.North, false)]
        [TestCase(-1, 1, FacingView.NorthEast, true)]
        [TestCase(-1, 0, FacingView.East, true)]
        [TestCase(-1, -1, FacingView.SouthEast, true)]
        public void OitoDirecoes(float x, float y, FacingView view, bool mirrored)
        {
            var facing = Facing.FromVector(new Vector2(x, y), default);
            Assert.AreEqual(view, facing.View);
            Assert.AreEqual(mirrored, facing.Mirrored);
        }

        [Test]
        public void SemMovimentoMantemADirecao()
        {
            var facing = Facing.FromVector(Vector2.zero, new Facing(FacingView.East, true));
            Assert.AreEqual(FacingView.East, facing.View);
            Assert.IsTrue(facing.Mirrored);
        }

        [Test]
        public void CorrerEMaisRapidoQueAndar() =>
            Assert.Greater(SteadyVelocity(Vector2.right, true).x, SteadyVelocity(Vector2.right, false).x * 1.5f);

        [Test]
        public void DiagonalNaoEMaisRapida() =>
            Assert.LessOrEqual(SteadyVelocity(Vector2.one, false).magnitude, SteadyVelocity(Vector2.right, false).magnitude + 0.001f);

        [Test]
        public void SoltarOControleParaDeVez()
        {
            var model = new MovementModel(MovementSettings.Default);
            var velocity = SteadyVelocity(Vector2.right, true);
            for (int i = 0; i < 30; i++) velocity = model.NextVelocity(velocity, Vector2.zero, false, Dt);
            Assert.AreEqual(Vector2.zero, velocity);
        }

        [Test]
        public void QuadroAcompanhaADistancia()
        {
            var set = ScriptableObject.CreateInstance<CharacterSpriteSet>();
            var cycle = new GaitCycle();
            // meio ciclo de caminhada percorrido em passos pequenos = quadro 4 de 8
            float speed = 1.8f, distance = 0f;
            while (distance < set.CycleDistance(Gait.Walk) / 2f + 0.01f)
            {
                cycle.Advance(speed, 0.005f, set);
                distance += speed * 0.005f;
            }
            Assert.AreEqual(Gait.Walk, cycle.Gait);
            Assert.AreEqual(4, cycle.Frame);
        }

        [TestCase(0f, 0f, 10f, 5f)]
        [TestCase(30f, 17f, 30f, 17f)]
        [TestCase(99f, 99f, 50f, 29f)]
        public void CameraNaoSaiDoMapa(float x, float y, float expectedX, float expectedY)
        {
            var center = World.CameraFollow.CenterFor(new Vector2(x, y), new Rect(0, 0, 60, 34), new Vector2(10, 5));
            Assert.AreEqual(new Vector2(expectedX, expectedY), center);
        }

        static Vector2 SteadyVelocity(Vector2 input, bool running)
        {
            var model = new MovementModel(MovementSettings.Default);
            var velocity = Vector2.zero;
            for (int i = 0; i < 100; i++) velocity = model.NextVelocity(velocity, input, running, Dt);
            return velocity;
        }
    }
}
