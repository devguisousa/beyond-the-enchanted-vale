using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Relations;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class MemoryBookTests
    {
        const string Sample = "[dalva] Dalva\nx | pao | Um\ny | flor | Dois\n\n[bento] Bento\n";

        [Test]
        public void LembrancaSoApareceDepoisDeVivida()
        {
            var book = MemoryBook.Parse(Sample);
            Assert.AreEqual(2, book.People.Count);
            Assert.AreEqual(0, book.CountLived(new HashSet<string>().Contains));
            var marks = new HashSet<string> { "y" };
            Assert.AreEqual("Dois", book.People[0].Lived(marks.Contains).Single().Text);
            Assert.AreEqual(1, book.CountLived(marks.Contains));
        }

        [TestCase("x | pao | sem pessoa")]
        [TestCase("[dalva]")]
        [TestCase("[dalva] Dalva\nx | pao")]
        public void ErroNoArquivoDizALinha(string text) => Assert.Throws<FormatException>(() => MemoryBook.Parse(text));
    }
}
