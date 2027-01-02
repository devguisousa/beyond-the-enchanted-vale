using EnchantedVale.Dialogue;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class PortraitTests
    {
        [TestCase("Oi.", Expression.Neutral, "Oi.")]
        [TestCase("[feliz] Até que enfim!", Expression.Happy, "Até que enfim!")]
        [TestCase("[emocionado]Você veio.", Expression.Moved, "Você veio.")]
        [TestCase("[carta] Querida irmã", Expression.Neutral, "[carta] Querida irmã")]
        [TestCase("[sem fim", Expression.Neutral, "[sem fim")]
        [TestCase("", Expression.Neutral, "")]
        public void ExpressaoVemNaFrenteDaFala(string raw, Expression face, string text)
        {
            var line = SpokenLine.Parse(raw);
            Assert.AreEqual(face, line.Face);
            Assert.AreEqual(text, line.Text);
        }

        [Test]
        public void TrocaDeExpressaoESuave()
        {
            var motion = new PortraitMotion();
            Assert.AreEqual(1f, motion.Fade);
            motion.ChangeFace();
            motion.Tick(0.06f, false);
            Assert.That(motion.Fade, Is.InRange(0.3f, 0.7f));
            motion.Tick(1f, false);
            Assert.AreEqual(1f, motion.Fade);
        }

        [Test]
        public void BalancaUmPixelFalandoEParaNoLugar()
        {
            var motion = new PortraitMotion();
            bool rose = false;
            for (int i = 0; i < 60; i++)
            {
                motion.Tick(1f / 60f, true);
                Assert.That(motion.Lift, Is.InRange(0, 1));
                rose |= motion.Lift == 1;
            }
            Assert.IsTrue(rose);
            motion.Tick(1f / 60f, false);
            Assert.AreEqual(0, motion.Lift);
        }
    }
}
