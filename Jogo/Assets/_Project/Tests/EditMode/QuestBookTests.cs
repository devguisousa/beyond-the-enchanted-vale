using System;
using System.Collections.Generic;
using System.Linq;
using EnchantedVale.Story;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class QuestBookTests
    {
        const string Sample = "[a] Uma\ncomeca x\n- Primeiro ({feitos}/2) | p, q\n  Nota um\n  continua\n- Juntar {item:stone/6} | r\n  Nota dois\nfim Acabou\n[encontros]\n@fala Porta > cena | p | wood 6, stone 2\n@perto Casa_Velha 3.5 6-18 > outra\n@amanhece dia | p";

        [Test]
        public void PassosAndamPelasMarcas()
        {
            var quest = QuestBook.Parse(Sample).Quests.Single();
            var marks = new HashSet<string>();
            Assert.IsFalse(quest.HasStarted(marks.Contains));
            marks.Add("x");
            marks.Add("r"); // o segundo passo, antes da hora
            Assert.IsTrue(quest.HasStarted(marks.Contains));
            Assert.AreEqual(0, quest.StepNow(marks.Contains));
            Assert.AreEqual("Nota um continua", quest.Steps[0].Note);
            marks.Add("p");
            Assert.AreEqual("Primeiro (1/2)", QuestBook.Fill(quest.Steps[0], marks.Contains, _ => 0));
            marks.Add("q");
            Assert.AreEqual(2, quest.StepNow(marks.Contains), "o que já foi feito não é pedido de novo");
            Assert.AreEqual("Juntar 6/6", QuestBook.Fill(quest.Steps[1], marks.Contains, _ => 9));
        }

        [Test]
        public void EncontrosTrazemLugarHoraEItens()
        {
            var meetings = QuestBook.Parse(Sample).Meetings;
            CollectionAssert.AreEqual(new[] { ("wood", 6), ("stone", 2) }, meetings[0].Items);
            Assert.AreEqual("Casa Velha", meetings[1].Target);
            Assert.AreEqual(18f, meetings[1].ToHour);
            Assert.AreEqual(MeetingKind.Dawn, meetings[2].Kind);
        }

        [Test]
        public void DiarioOfereceRespostas()
        {
            var step = QuestBook.Parse("[a] Uma\ncomeca x\n- Escolher | Acredita\n  Nota\n  > Em um. | um\n  > Em outro. | outro\nfim F").Quests[0].Steps[0];
            Assert.AreEqual("Nota", step.Note);
            CollectionAssert.AreEqual(new[] { ("Em um.", "um"), ("Em outro.", "outro") }, step.Options);
            Assert.AreEqual("Escolha:acredita=outro", step.AnswerMark("outro"));
        }

        [Test]
        public void ObjetivoMudaConformeAEscolha()
        {
            var step = QuestBook.Parse("[a] Uma\ncomeca x\n- Juntar {se Escolha:p=um;4 galhos ({item:wood/4});3 luas} | m\n  N\nfim F").Quests[0].Steps[0];
            Assert.AreEqual("Juntar 4 galhos (2/4)", QuestBook.Fill(step, m => m == "Escolha:p=um", _ => 2));
            Assert.AreEqual("Juntar 3 luas", QuestBook.Fill(step, _ => false, _ => 2));
        }

        [Test]
        public void EncontroPodeEsperarUmaMarcaEProibirOutra()
        {
            var meeting = QuestBook.Parse("[encontros]\n@quando Plantou > semente | dia, !Colheu\n@perto a:36,15.5 2 6-17 > ponte").Meetings[0];
            Assert.AreEqual(MeetingKind.When, meeting.Kind);
            Assert.IsFalse(meeting.Allows(new HashSet<string>().Contains));
            Assert.IsTrue(meeting.Allows(new HashSet<string> { "dia" }.Contains));
            Assert.IsFalse(meeting.Allows(new HashSet<string> { "dia", "Colheu" }.Contains));
        }

        [Test]
        public void SecundariaNaoSeguraAHistoria()
        {
            var quests = QuestBook.Parse("[a] Uma\ncomeca x\n- P | p\n  N\nfim F\n[b] Outra\ncomeca y\nlado É da Dalva.\n- P | q\n  {se q;Fui;Não fui}\nfim F").Quests;
            Assert.IsFalse(quests[0].IsSide);
            Assert.IsTrue(quests[1].IsSide);
            Assert.AreEqual("É da Dalva.", quests[1].Asker);
            Assert.IsTrue(quests[1].Uses("y") && quests[1].Uses("q") && !quests[1].Uses("p"));
            Assert.AreEqual("Não fui", QuestBook.FillNote(quests[1].Steps[0].Note, _ => false));
        }

        [TestCase("- solto | a")]
        [TestCase("[a] Uma\ncomeca x\n- sem marcas")]
        [TestCase("[a] Uma\ncomeca x\n- p | a\n  nota")]
        [TestCase("[encontros]\n@fala Porta")]
        [TestCase("[encontros]\n@voa Porta > cena")]
        public void ErroNoArquivoDizALinha(string text) => Assert.Throws<FormatException>(() => QuestBook.Parse(text));
    }
}
