using System;
using System.Linq;
using EnchantedVale.Spells;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class SpellTests
    {
        static Spellbook Knowing(params Spell[] spells)
        {
            var book = new Spellbook();
            foreach (var spell in spells) book.Learn(spell);
            return book;
        }

        static Spell[] Everything => SpellInfo.All.Select(s => s.Id).ToArray();

        [Test]
        public void CadaFeiticoTemOProprioTexto()
        {
            Assert.AreEqual(Enum.GetValues(typeof(Spell)).Length - 1, SpellInfo.All.Count);
            foreach (Spell spell in Everything) Assert.AreEqual(spell, SpellInfo.Of(spell).Id);
            Assert.AreEqual(SpellInfo.All.Count, SpellInfo.All.Select(s => s.Name).Distinct().Count());
        }

        [Test]
        public void OPrimeiroAprendidoJaFicaEscolhido()
        {
            var book = new Spellbook();
            Assert.AreEqual(Spell.None, book.Chosen);
            Assert.IsTrue(book.Learn(Spell.BarkSkin));
            Assert.IsFalse(book.Learn(Spell.BarkSkin), "não se aprende duas vezes");
            book.Learn(Spell.WarmSap);
            Assert.AreEqual(Spell.BarkSkin, book.Chosen);
            Assert.AreEqual(0, book.PlaceOf(Spell.BarkSkin));
            Assert.AreEqual(1, book.PlaceOf(Spell.WarmSap));
        }

        [Test]
        public void ONonoFicaForaAteSerTrocado()
        {
            var book = Knowing(Everything);
            Assert.AreEqual(9, book.Count);
            Assert.AreEqual(-1, book.PlaceOf(Spell.BorrowedSleep));
            Assert.IsTrue(book.Place(0, Spell.BorrowedSleep));
            Assert.AreEqual(-1, book.PlaceOf(Spell.BrokenRune), "quem estava ali sai");
            Assert.AreEqual(Spell.BorrowedSleep, book.Chosen, "o que saiu da roda não pode continuar no Q");
        }

        [Test]
        public void TrocarDeLugarNaoDuplica()
        {
            var book = Knowing(Spell.BrokenRune, Spell.FlameWall);
            book.Place(1, Spell.BrokenRune);
            Assert.AreEqual(Spell.FlameWall, book.At(0));
            Assert.AreEqual(Spell.BrokenRune, book.At(1));
            book.Place(5, Spell.BrokenRune);
            Assert.AreEqual(Spell.None, book.At(1));
            Assert.AreEqual(Spell.BrokenRune, book.Chosen);
            Assert.IsFalse(book.Place(2, Spell.MistStep), "não sabe esse");
            Assert.IsFalse(book.Place(8, Spell.BrokenRune), "a roda tem oito lugares");
        }

        [Test]
        public void EscolherLugarVazioNaoMudaNada()
        {
            var book = Knowing(Spell.BrokenRune, Spell.FlameWall);
            Assert.IsFalse(book.Choose(4));
            Assert.IsTrue(book.Choose(1));
            Assert.AreEqual(Spell.FlameWall, book.Chosen);
        }

        [Test]
        public void DescansaAntesDeLancarDeNovo()
        {
            var book = Knowing(Spell.WarmSap, Spell.BorrowedSleep);
            Assert.IsFalse(book.IsReady(Spell.MistStep, 1), "não sabe esse");
            Assert.IsTrue(book.IsReady(Spell.WarmSap, 1));
            book.StartRest(Spell.WarmSap, 1);
            book.Tick(19f);
            Assert.IsFalse(book.IsReady(Spell.WarmSap, 1));
            book.Tick(1.1f);
            Assert.IsTrue(book.IsReady(Spell.WarmSap, 1));
            book.StartRest(Spell.BorrowedSleep, 3);
            book.Tick(999f);
            Assert.IsFalse(book.IsReady(Spell.BorrowedSleep, 3), "uma vez por dia");
            Assert.IsTrue(book.IsReady(Spell.BorrowedSleep, 4));
        }

        [Test]
        public void SalvaEVoltaIgual()
        {
            var book = Knowing(Everything);
            book.Place(2, Spell.BorrowedSleep);
            book.Choose(2);
            book.StartRest(Spell.BorrowedSleep, 7);
            var again = new Spellbook();
            again.Load(book.KnownIds, book.WheelIds, (int)book.Chosen, book.DayUsed(Spell.BorrowedSleep));
            CollectionAssert.AreEqual(book.WheelIds, again.WheelIds);
            CollectionAssert.AreEqual(book.KnownIds, again.KnownIds);
            Assert.AreEqual(Spell.BorrowedSleep, again.Chosen);
            Assert.IsFalse(again.IsReady(Spell.BorrowedSleep, 7), "carregar não devolve o sono do dia");
        }

        [Test]
        public void JogoSalvoAntigoOuEstragadoNaoQuebra()
        {
            var book = Knowing(Spell.BrokenRune);
            book.Load(null, null, 0, 0);
            Assert.AreEqual(0, book.Count);
            Assert.AreEqual(Spell.None, book.Chosen);
            book.Load(new[] { 2, 99, -4 }, new[] { 2, 2, 5, 99 }, 5, 0);
            Assert.AreEqual(1, book.Count);
            Assert.AreEqual(Spell.FlameWall, book.At(0));
            Assert.AreEqual(Spell.None, book.At(1), "o mesmo feitiço não ocupa dois lugares");
            Assert.AreEqual(Spell.FlameWall, book.Chosen);
        }
    }
}
