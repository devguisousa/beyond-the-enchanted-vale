using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Inner;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class MindTests
    {
        const string Sample = "[pesos]\nculpa 60 Erro ate Conserto\nmedo 40 Susto\n[pensamentos]\ncalma | Que dia bom.\nculpa | Eu errei.\nculpa lugar:casa Erro | Foi aqui.\nmente culpa | Você sempre faz isso.\nmente culpa com:Ana | Ela sabe de você.";

        static MindState Awake() => new() { IsAwake = true, Today = 1 };

        [Test]
        public void OPesoVemDasMarcasEPassa()
        {
            var book = MindBook.Parse(Sample);
            var marks = new HashSet<string>();
            Assert.AreEqual(0f, book.WeightOf(Feeling.Guilt, marks.Contains));
            marks.Add("Erro");
            Assert.AreEqual(60f, book.WeightOf(Feeling.Guilt, marks.Contains));
            marks.Add("Conserto");
            Assert.AreEqual(0f, book.WeightOf(Feeling.Guilt, marks.Contains));
            Assert.Throws<FormatException>(() => MindBook.Parse("[pesos]\nraiva 10 X"));
            Assert.Throws<FormatException>(() => MindBook.Parse("[pensamentos]\nmente calma | Você."));
        }

        [Test]
        public void QuemViveDiferenteSenteDiferente()
        {
            var alone = Awake();
            for (int day = 2; day <= 4; day++) alone.Dawn(day, 0, true);
            Assert.AreEqual(Feeling.Loneliness, alone.Strongest, "três dias sem ninguém");

            var beaten = Awake();
            beaten.Fainted();
            beaten.Fainted();
            Assert.AreEqual(Feeling.Fear, beaten.Strongest);
            beaten.Dawn(2, 3, true);
            Assert.IsNull(beaten.Strongest, "dormir em casa cura o susto");

            var calm = Awake();
            for (int day = 2; day <= 9; day++) calm.Dawn(day, 1, true);
            Assert.IsNull(calm.Strongest);
            Assert.IsFalse(calm.AllowsSound, "em paz, nada estranho");
        }

        [Test]
        public void EscuroInquietaMasNaoAtormenta()
        {
            var mind = Awake();
            mind.StayInTheDark(60 * 40);
            Assert.AreEqual(Feeling.Fear, mind.Strongest);
            Assert.IsNull(mind.Nightmare, "só o escuro não dá pesadelo");
            mind.Met(4);
            Assert.IsNull(mind.Strongest, "gente por perto alivia");
        }

        [Test]
        public void NoMaximoUmDetalheEstranhoPorDia()
        {
            foreach (var (weight, gap) in new[] { (35f, 3), (55f, 2), (90f, 1) })
            {
                var mind = Awake();
                mind.Weigh(Feeling.Guilt, weight);
                int count = 0, last = -9;
                for (int day = 1; day <= 30; day++)
                {
                    if (day > 1) mind.Dawn(day, 1, true);
                    for (int hour = 0; hour < 24; hour++)
                    {
                        if (!mind.AllowsSound) continue;
                        Assert.GreaterOrEqual(day - last, gap);
                        last = day;
                        count++;
                        mind.Unsettle();
                        Assert.IsFalse(mind.AllowsSound || mind.AllowsLurker || mind.AllowsChange);
                    }
                }
                Assert.AreEqual((30 + gap - 1) / gap, count);
            }
        }

        [Test]
        public void OVultoSoVemComMedoENoTesteTudoValeComoAntes()
        {
            var mind = Awake();
            mind.Weigh(Feeling.Guilt, 80f);
            Assert.IsTrue(mind.AllowsSound);
            Assert.IsFalse(mind.AllowsLurker);
            mind.Weigh(Feeling.Fear, 90f);
            Assert.IsTrue(mind.AllowsLurker);
            var test = new MindState();
            test.Unsettle();
            Assert.IsTrue(test.AllowsSound && test.AllowsLurker && test.AllowsChange);
        }

        [Test]
        public void PesadeloContaComoODetalheDoDiaEEsperaQuatroNoites()
        {
            var mind = Awake();
            mind.Weigh(Feeling.Guilt, 80f);
            Assert.AreEqual(Feeling.Guilt, mind.Nightmare);
            mind.Dreamed();
            for (int day = 2; day <= 5; day++)
            {
                mind.Dawn(day, 1, true);
                Assert.AreEqual(day == 2, !mind.AllowsChange, "o dia depois do pesadelo já teve o seu");
                Assert.AreEqual(day == 5, mind.Nightmare != null);
            }
        }

        [Test]
        public void PensamentoVemUmaVezEMentiraNuncaVemEmDobro()
        {
            var book = MindBook.Parse(Sample);
            var mind = Awake();
            var marks = new HashSet<string> { "Erro" };
            Thought Next(string place, string with, bool lies, bool lied) => book.Next(mind, place, with, false, lies, lied, marks.Contains);
            Assert.AreEqual("Que dia bom.", Next("vila", "", true, false).Text);
            mind.Weigh(Feeling.Guilt, 60f);
            Assert.AreEqual("Foi aqui.", Next("casa", "", false, false).Text, "o que se viveu vem primeiro");
            Assert.IsTrue(Next("casa", "", true, false).Lies);
            Assert.IsFalse(Next("casa", "", true, true).Lies);
            Assert.AreEqual("Ela sabe de você.", Next("casa", "Ana", true, true).Text);
            Assert.IsNull(Next("casa", "Beto", true, true));
            mind.Think(Next("vila", "", false, false).Id);
            Assert.IsNull(Next("vila", "", false, false));
            mind.Weigh(Feeling.Guilt, 40f);
            Assert.IsNull(Next("vila", "", true, false), "com pouco peso, nada mente");
        }

        [Test]
        public void OJogoSalvoGuardaAMente()
        {
            var mind = Awake();
            mind.Fainted();
            mind.Fainted();
            mind.Think(7);
            mind.Unsettle();
            var loaded = Awake();
            loaded.Load(mind.ToRecord());
            Assert.AreEqual(mind.LevelOf(Feeling.Fear), loaded.LevelOf(Feeling.Fear));
            Assert.IsTrue(loaded.HasThought(7));
            Assert.IsFalse(loaded.AllowsChange, "carregar o jogo não devolve o detalhe do dia");
            loaded.Load(default);
            Assert.IsNull(loaded.Strongest, "jogo salvo antes da mente: em paz");
        }

        /// <summary>A regra que o jogador pode descobrir sozinho: a voz que mente diz "você"; ele, nunca.</summary>
        [Test]
        public void SoAVozQueMenteDizVoce()
        {
            var book = MindBook.Parse(File.ReadAllText("Assets/_Project/UI/Hud/Mente.txt"));
            foreach (var thought in book.Thoughts)
            {
                bool says = thought.Text.Split(' ', '.', ',', '?', '!', '"').Any(w => w.ToLowerInvariant() is "você" or "vocês");
                Assert.AreEqual(thought.Lies, says, thought.Text);
                Assert.LessOrEqual(thought.Text.Length, 95, thought.Text);
            }
            foreach (Feeling feeling in Enum.GetValues(typeof(Feeling)))
            {
                Assert.GreaterOrEqual(book.Thoughts.Count(t => t.Feeling == feeling && t.Lies), 5);
                Assert.GreaterOrEqual(book.Thoughts.Count(t => t.Feeling == feeling && !t.Lies), 5);
            }
        }

        /// <summary>O capítulo 1 é acolhedor: nenhuma resposta dele, sozinha, chega a inquietar.</summary>
        [Test]
        public void NoCapitulo1AHistoriaSozinhaNaoInquieta()
        {
            var book = MindBook.Parse(File.ReadAllText("Assets/_Project/UI/Hud/Mente.txt"));
            var first = new HashSet<string> { "Escolha:lencois=cuidado", "Escolha:lina_festa=perto", "Escolha:segredo=contar", "Escolha:de_quem=luto" };
            foreach (Feeling feeling in Enum.GetValues(typeof(Feeling))) Assert.Less(book.WeightOf(feeling, first.Contains), MindState.Uneasy, feeling.ToString());
        }
    }
}
