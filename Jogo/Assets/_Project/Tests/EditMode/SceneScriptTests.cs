using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Sound;
using EnchantedVale.Story;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class SceneScriptTests
    {
        const string Sample = "[a]\n@&anda lina v:3,4.5 2\nlina: Oi: tudo bem?\n@pergunta gosta\n> Sim | sim\n> Não | nao\n:sim\nlina: Oba!\n@vai fim\n:nao\n@espera 0.5\n:fim\n@claro";

        [Test]
        public void LeFalaAcaoEEscolha()
        {
            var script = SceneScript.Parse(Sample);
            var steps = script.StepsOf("a");
            Assert.AreEqual(StepKind.Walk, steps[0].Kind);
            Assert.IsTrue(steps[0].AtOnce);
            Assert.AreEqual((3f, 4.5f, 2f), (steps[0].X, steps[0].Y, steps[0].Number));
            Assert.AreEqual("Oi: tudo bem?", steps[1].Text, "só os primeiros dois-pontos separam quem fala");
            Assert.AreEqual(2, steps[2].Options.Count);
            Assert.AreEqual("Oba!", steps[script.MarkOf("a", "sim")].Text);
            Assert.AreEqual(StepKind.Bright, steps[script.MarkOf("a", "fim")].Kind);
        }

        [TestCase("lina: sem cena")]
        [TestCase("[a]\n@voa lina")]
        [TestCase("[a]\n@anda lina 3,4")]
        [TestCase("[a]\n@vai sumiu")]
        [TestCase("[a]\n@pergunta x\n> Só uma | a\n:a")]
        [TestCase("[a]\n> solta | a")]
        [TestCase("[a]\n@jogo dama Marca")]
        [TestCase("[a]\n@aceita colcha")]
        public void ErroDizALinha(string text) => StringAssert.Contains("linha", Assert.Throws<FormatException>(() => SceneScript.Parse(text)).Message);

        /// <summary>Quando a cena clareia em outro lugar, a câmera tem de ter ido junto com o protagonista.</summary>
        [Test]
        public void ACameraVaiJuntoQuandoACenaMudaDeLugar()
        {
            var script = SceneScript.Parse(File.ReadAllText("Assets/_Project/UI/Hud/Cenas.txt"));
            var lost = new List<string>();
            foreach (var scene in script.Names)
            {
                string camera = null, hero = null;
                foreach (var step in script.StepsOf(scene))
                    switch (step.Kind)
                    {
                        case StepKind.Camera: camera = step.Space; break;
                        case StepKind.Follow: camera = null; break;
                        case StepKind.Place or StepKind.Walk when step.Actor == "heroi": hero = step.Space ?? hero; break;
                        case StepKind.Bright when camera != null && hero != null && camera != hero: lost.Add($"{scene}, linha {step.Line}"); break;
                    }
            }
            Assert.IsEmpty(lost, string.Join("; ", lost));
        }

        [Test]
        public void AsCenasDoJogoEstaoInteiras()
        {
            var script = SceneScript.Parse(File.ReadAllText("Assets/_Project/UI/Hud/Cenas.txt"));
            CollectionAssert.IsSubsetOf(new[] { "chegada", "primeira_noite" }, script.Names);
            foreach (var step in script.Names.SelectMany(script.StepsOf))
            {
                if (step.Kind == StepKind.Sound) Assert.IsTrue(Enum.IsDefined(typeof(Sfx), step.Target), $"linha {step.Line}: não há o som {step.Target}");
                if (step.Kind == StepKind.Emote) Assert.IsTrue(File.Exists($"Assets/_Project/Art/UI/Emotes/{step.Target}.png"), $"linha {step.Line}: não há o balão {step.Target}");
            }
        }
    }
}
