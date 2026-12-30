using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Saving;
using EnchantedVale.Story;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class HappeningTests
    {
        const string Sample = "[a] Um\ncomeca x, !y\nespera 1\nacaba feito\nfase um 2\npreco carrot +20\nfala Ana: Oi: tudo bem?\nfala Ana: E aí?\nfase dois 3\npreco carrot +50\ndepois fim 1\npreco carrot -10";

        static int PriceOf(Happening happening, StoryFlags story) => happening.Now(story.Has)?.Prices["carrot"] ?? 0;

        [Test]
        public void AndaSozinhoAtePassar()
        {
            var story = new StoryFlags();
            var it = HappeningBook.Parse(Sample).Single();
            it.Dawn(4, story);
            Assert.IsEmpty(story.ToArray(), "ainda não pode começar");
            story.Add("x");
            var prices = new List<int>();
            for (int day = 5; day < 13; day++)
            {
                it.Dawn(day, story);
                prices.Add(PriceOf(it, story));
            }
            CollectionAssert.AreEqual(new[] { 0, 20, 20, 50, 50, 50, 0, 0 }, prices);
            Assert.IsTrue(story.Has("Acontece:a:um") && story.Has("Acontece:a:passou"));
            CollectionAssert.AreEqual(new[] { "Oi: tudo bem?", "E aí?" }, it.Phases[0].Lines["Ana"]);
        }

        [Test]
        public void QuemResolveMudaOQueVemDepoisMesmoSalvandoNoMeio()
        {
            var story = new StoryFlags();
            story.Add("x");
            var it = HappeningBook.Parse(Sample).Single();
            it.Dawn(1, story);
            it.Dawn(2, story);
            var loaded = new StoryFlags();
            loaded.Load(story.ToArray());
            it = HappeningBook.Parse(Sample).Single();
            Assert.AreEqual(20, PriceOf(it, loaded), "o jogo carregado continua do mesmo trecho");
            loaded.Add("feito");
            Assert.AreEqual(0, PriceOf(it, loaded), "resolvido, o preço volta na hora");
            it.Dawn(3, loaded);
            Assert.AreEqual(-10, PriceOf(it, loaded));
            Assert.IsFalse(loaded.Has("Acontece:a:dois"));
            it.Dawn(4, loaded);
            Assert.AreEqual(0, PriceOf(it, loaded));
        }

        [Test]
        public void MarcaProibidaImpedeOComecoMasNaoInterrompe()
        {
            var story = new StoryFlags();
            story.Load(new[] { "x", "y" });
            var it = HappeningBook.Parse(Sample).Single();
            it.Dawn(1, story);
            it.Dawn(2, story);
            Assert.IsNull(it.Now(story.Has));
            story.Remove("y");
            it.Dawn(3, story);
            it.Dawn(4, story);
            story.Add("y");
            it.Dawn(6, story);
            Assert.AreEqual(50, PriceOf(it, story), "o que já começou vai até o fim");
        }
    }
}
