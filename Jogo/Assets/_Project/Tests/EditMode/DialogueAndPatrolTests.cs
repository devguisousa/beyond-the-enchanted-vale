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
