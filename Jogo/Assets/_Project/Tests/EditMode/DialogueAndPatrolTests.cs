using EnchantedVale.Dialogue;
using EnchantedVale.NPCs;
using NUnit.Framework;
using UnityEngine;

namespace EnchantedVale.Tests
{
    public sealed class DialogueAndPatrolTests
    {
        [Test]
        public void FalaApareceAosPoucos()
        {
            var session = new DialogueSession(new[] { "0123456789" }, 10f);
            session.Tick(0.45f);
            Assert.AreEqual(4, session.VisibleLetters);
            Assert.IsFalse(session.LineComplete);
        }

        [Test]
        public void PrimeiroApertoCompletaOSegundoAvanca()
        {
            var session = new DialogueSession(new[] { "primeira", "segunda" }, 10f);
            session.Next();
            Assert.AreEqual(0, session.LineIndex);
            Assert.IsTrue(session.LineComplete);
            session.Next();
            Assert.AreEqual(1, session.LineIndex);
            Assert.AreEqual(0, session.VisibleLetters);
        }

        [Test]
        public void ConversaTermina()
        {
            var session = new DialogueSession(new[] { "a" }, 1000f);
            session.Tick(1f);
            session.Next();
            Assert.IsTrue(session.IsFinished);
            session.Next();
            Assert.IsTrue(session.IsFinished);
        }

        [TestCase(7f, 0)]
        [TestCase(13f, 1)]
        [TestCase(23f, 2)]
        [TestCase(3f, 2)]
        public void RotinaMudaComAHora(float hour, int expected)
        {
            var day = new DailyRoutine(new[] { new RoutineBlock { fromHour = 7f }, new RoutineBlock { fromHour = 12f }, new RoutineBlock { fromHour = 19f } });
            Assert.AreEqual(expected, day.IndexAt(hour));
        }

        [Test]
        public void CaminhoSegueAsRuas()
        {
            // quadrado sem a ligação direta entre o primeiro e o último ponto
            var nodes = new[] { new Vector2(0f, 0f), new Vector2(0f, 10f), new Vector2(10f, 10f), new Vector2(10f, 0f) };
            var graph = new RoadGraph(nodes, new[] { new Vector2Int(0, 1), new Vector2Int(1, 2), new Vector2Int(2, 3) });
            var path = graph.FindPath(new Vector2(0f, 1f), new Vector2(10f, 1f));
            Assert.AreEqual(new Vector2(0f, 10f), path[0], "não deveria voltar ao começo da rua");
            Assert.AreEqual(new Vector2(10f, 1f), path[^1]);
            Assert.Contains(new Vector2(10f, 10f), path);
        }

        [TestCase(21f, true)]
        [TestCase(2f, true)]
        [TestCase(12f, false)]
        public void FalaDaNoitePassaDaMeiaNoite(float hour, bool expected) =>
            Assert.AreEqual(expected, new TimedLines { fromHour = 20f, toHour = 6f }.Includes(hour));

        [Test]
        public void PatrulhaChegaEsperaESegue()
        {
            const float dt = 0.02f;
            var route = new PatrolRoute(new[]
            {
                new PatrolStop { position = Vector2.right, wait = 0.5f },
                new PatrolStop { position = Vector2.zero, wait = 0f }
            }, 1f);
            var position = Vector2.zero;
            for (int i = 0; i < 60; i++) position += route.NextVelocity(position, dt) * dt;
            Assert.That(position.x, Is.EqualTo(1f).Within(0.04f), "deveria estar esperando no primeiro ponto");
            for (int i = 0; i < 60; i++) position += route.NextVelocity(position, dt) * dt;
            Assert.Less(position.x, 0.8f, "deveria estar voltando");
        }
    }
}
