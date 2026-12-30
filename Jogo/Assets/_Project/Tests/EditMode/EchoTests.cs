using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Relations;
using EnchantedVale.Story;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class EchoTests
    {
        const string Sample = "[ana] Ana\ncor=azul !Cena:fim | Azul, né? | Eu gosto.\nmagoa cor=preto ate Cena:festa\n  fria Hum.\n  perdao Passou. | Senta aqui.\n[beto] Beto\ncor=azul | A Ana contou.";

        [Test]
        public void OEcoEsperaUmaNoiteESaiUmaVez()
        {
            var book = EchoBook.Parse(Sample);
            var echo = book.Echoes[0];
            var marks = new HashSet<string> { "Escolha:cor=azul" };
            Assert.AreEqual("Escolha:cor=azul", echo.Cause);
            Assert.IsFalse(echo.IsReady(marks.Contains), "a pessoa ainda não teve tempo de pensar");
            marks.Add(echo.RipeMark);
            Assert.IsTrue(echo.IsReady(marks.Contains));
            Assert.IsFalse(book.Echoes[1].IsReady(marks.Contains), "a mesma resposta tem um eco para cada pessoa");
            marks.Add("Cena:fim");
            Assert.IsFalse(echo.IsReady(marks.Contains), "o assunto já passou");
            marks.Remove("Cena:fim");
            marks.Add(echo.ToldMark);
            Assert.IsFalse(echo.IsReady(marks.Contains));
        }

        [Test]
        public void AMagoaTemFrioPerdaoEFim()
        {
            var wound = EchoBook.Parse(Sample).Wounds.Single();
            Assert.AreEqual("Escolha:cor=preto", wound.Cause);
            CollectionAssert.AreEqual(new[] { "Passou.", "Senta aqui." }, wound.Forgiving);
            Assert.IsFalse(wound.IsOver(_ => false));
            Assert.IsTrue(wound.IsOver(m => m == "Cena:festa"));
            Assert.Throws<System.FormatException>(() => EchoBook.Parse("[ana] Ana\nmagoa x=y\n  fria Hum."));
        }

        [Test]
        public void MagoaEscondeAConfiancaECuidadoConserta()
        {
            var people = new Relationships();
            people.Ensure("a", RelationLevel.Close);
            int before = people.ToArray()[0].points;
            people.Hurt("a");
            Assert.AreEqual(RelationLevel.Acquaintance, people.LevelOf("a"));
            for (int day = 1; day < 9; day++) people.Talk("a", day);
            Assert.IsTrue(people.IsHurt("a"), "conversa não conserta");
            Assert.AreEqual(before, people.ToArray()[0].points);
            people.Gift("a", 10, "flor", GiftTaste.Disliked);
            Assert.IsTrue(people.IsHurt("a"));
            people.Gift("a", 14, "pao", GiftTaste.Liked);
            Assert.IsTrue(people.IsHurt("a"));

            var loaded = new Relationships();
            loaded.Load(people.ToArray());
            loaded.KeepCompany("a", 15);
            Assert.IsFalse(loaded.IsHurt("a"), "um presente e um dia por perto, mesmo salvando no meio");
            Assert.AreEqual(RelationLevel.Close, loaded.LevelOf("a"), "o que se viveu não se perde");

            loaded.Hurt("a");
            loaded.Forgive("a");
            Assert.AreEqual(RelationLevel.Close, loaded.LevelOf("a"), "a história também resolve");
        }
    }
}
