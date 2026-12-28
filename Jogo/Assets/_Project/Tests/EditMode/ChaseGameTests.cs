using EnchantedVale.Story;
using NUnit.Framework;
using UnityEngine;

namespace EnchantedVale.Tests
{
    public sealed class ChaseGameTests
    {
        static readonly Vector2[] Ring = { new(0f, -4f), new(-4.6f, 0f), new(0f, 4f), new(4.6f, 0f) };

        [Test]
        public void FogeParaLongeDeQuemPersegue()
        {
            var chase = new ChaseGame(Ring, new Vector2(0f, 1f), new Vector2(2f, 1f));
            Assert.AreEqual(1, chase.Goal, "veio da direita, foge para a esquerda");
            chase.Next(Ring[1], new Vector2(-2f, 3f));
            Assert.AreEqual(0, chase.Goal, "no ponto, escolhe o vizinho mais longe");
        }

        [Test]
        public void DaMeiaVoltaQuandoCortamOCaminho()
        {
            var chase = new ChaseGame(Ring, new Vector2(0f, 1f), new Vector2(2f, 1f));
            chase.Next(Ring[1], new Vector2(-2f, 3f));
            chase.Next(new Vector2(-2.3f, -2f), new Vector2(-0.6f, -3.4f));
            Assert.AreEqual(1, chase.Goal);
        }

        // correndo, pega cedo; andando, só quando ele cansa. Ninguém fica preso na brincadeira
        [TestCase(5f, 45f)]
        [TestCase(2.7f, 69f)]
        public void QuemInsisteConseguePegar(float pace, float limit)
        {
            const float Step = 1f / 60f;
            Vector2 runner = new(0f, 1f), hunter = new(1.4f, 1f);
            var chase = new ChaseGame(Ring, runner, hunter);
            float ran = 0f, time = 0f;
            for (; time < limit; time += Step)
            {
                if (Vector2.Distance(runner, hunter) < 0.95f && chase.Touch(runner, hunter)) break;
                hunter = Vector2.MoveTowards(hunter, runner, pace * Step);
                if (Vector2.Distance(runner, hunter) > 5.5f) continue;
                ran += Step;
                runner = chase.Run(runner, hunter, ran, Step);
            }
            Assert.Less(time, limit);
            Assert.Greater(time, 2.5f, "pegar na hora não tem graça");
        }
    }
}
