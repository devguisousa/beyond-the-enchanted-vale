using System.Linq;
using EnchantedVale.Dialogue;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class SpeechTests
    {
        static int Syllables(string line) => Enumerable.Range(0, line.Length).Count(i => Speech.StartsSyllable(line, i));

        [Test]
        public void UmaNotaPorSilaba()
        {
            Assert.AreEqual(2, Syllables("Loja"));
            Assert.AreEqual(1, Syllables("meu"));
            Assert.AreEqual(3, Syllables("Não é aí"), "til e acento contam, e vogais juntas soam uma vez só");
            Assert.AreEqual(0, Syllables("... 12, hm"));
            Assert.IsFalse(Speech.StartsSyllable("oi", 5));
        }

        [Test]
        public void PerguntaSobeEPontoDesce()
        {
            const string question = "Você viu a minha irmã por aí?", answer = "Ela passou perto do moinho.";
            Assert.AreEqual(1f, Speech.ToneAt(question, 0), 0.001f);
            Assert.Greater(Speech.ToneAt(question, question.Length - 2), 1.1f);
            Assert.Less(Speech.ToneAt(answer, answer.Length - 2), 0.95f);
            Assert.AreEqual(1f, Speech.ToneAt("sem ponto", 7), 0.001f);
        }
    }
}
