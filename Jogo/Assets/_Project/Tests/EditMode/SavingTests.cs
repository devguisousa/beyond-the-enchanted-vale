using System;
using System.IO;
using EnchantedVale.Relations;
using EnchantedVale.Saving;
using NUnit.Framework;
using UnityEngine;

namespace EnchantedVale.Tests
{
    public sealed class SavingTests
    {
        string folder;

        [SetUp]
        public void SetUp()
        {
            folder = Path.Combine(Path.GetTempPath(), "vale-test-" + Guid.NewGuid().ToString("N"));
            SaveFile.FolderOverride = folder;
        }

        [TearDown]
        public void TearDown() => SaveFile.FolderOverride = null;

        [Test]
        public void SemArquivoNaoHaJogoSalvo() => Assert.IsNull(SaveFile.Read());

        [Test]
        public void GravaELeDeVolta()
        {
            var data = new SaveData
            {
                heroName = "João", elapsedMinutes = 1440.5, day = 2, heroPosition = new Vector2(12f, 13.5f), selectedSlot = 1,
                inventory = new[] { new SaveData.Slot { item = "carrot", count = 7 }, default },
                garden = new[] { new SaveData.Plot { crop = "kale", grownDays = 2, watered = true } },
                story = new[] { "MorganaFirstMeeting" }
            };
            Assert.IsTrue(SaveFile.Write(data));
            var read = SaveFile.Read();
            Assert.AreEqual("João", read.heroName);
            Assert.AreEqual(1440.5, read.elapsedMinutes);
            Assert.AreEqual(data.heroPosition, read.heroPosition);
            Assert.AreEqual(7, read.inventory[0].count);
            Assert.AreEqual("kale", read.garden[0].crop);
            CollectionAssert.AreEqual(data.story, read.story);
        }

        [Test]
        public void ArquivoDanificadoUsaACopiaAnterior()
        {
            SaveFile.Write(new SaveData { heroName = "Antigo" });
            SaveFile.Write(new SaveData { heroName = "Novo" });
            Assert.AreEqual("Novo", SaveFile.Read().heroName);
            File.WriteAllText(Path.Combine(folder, "save.json"), "{ quebrado");
            UnityEngine.TestTools.LogAssert.Expect(LogType.Warning, new System.Text.RegularExpressions.Regex("ilegível"));
            Assert.AreEqual("Antigo", SaveFile.Read().heroName);
        }

        [Test]
        public void RelacoesAntigasViramCoracoes()
        {
            SaveFile.Write(new SaveData { version = 1, relations = new[] { new RelationRecord { person = "a", points = 150 }, new RelationRecord { person = "b", points = 60 }, new RelationRecord { person = "c", points = 20 } } });
            var people = new Relationships();
            people.Load(SaveFile.Read().relations);
            Assert.AreEqual(RelationLevel.Close, people.LevelOf("a"));
            Assert.AreEqual(RelationLevel.Friend, people.LevelOf("b"));
            Assert.AreEqual(RelationLevel.Acquaintance, people.LevelOf("c"));

            SaveFile.Write(new SaveData { version = 2, relations = new[] { new RelationRecord { person = "d", points = 1300 } } });
            people.Load(SaveFile.Read().relations);
            Assert.AreEqual(5, people.Hearts("d"), "quem já tinha corações continua com eles");
        }

        [Test]
        public void JogoAntigoGanhaAsArmasIniciais()
        {
            SaveFile.Write(new SaveData { version = 3, inventory = new[] { new SaveData.Slot { item = "carrot", count = 7 }, default, default, default, default } });
            var bag = SaveFile.Read().inventory;
            Assert.AreEqual("carrot", bag[0].item);
            Assert.AreEqual("old_sword", bag[1].item);
            Assert.AreEqual("wooden_shield", bag[2].item);
            Assert.AreEqual("old_staff", bag[3].item);
        }

        [Test]
        public void GuardaDesgasteEQualidade()
        {
            SaveFile.Write(new SaveData { inventory = new[] { new SaveData.Slot { item = "old_sword", count = 1, wear = 37, level = 2 } } });
            var slot = SaveFile.Read().inventory[0];
            Assert.AreEqual(37, slot.wear);
            Assert.AreEqual(2, slot.level);
        }

        [TestCase(false, "Você está parado, Ana.")]
        [TestCase(true, "Você está parada, Ana.")]
        public void TextoSeAdaptaAoProtagonista(bool feminine, string expected) =>
            Assert.AreEqual(expected, Dialogue.TextTokens.Fill("Você está parad{o|a}, {nome}.", "Ana", feminine));

        [TestCase("  Ana  ", "Ana")]
        [TestCase("", GameSession.DefaultName)]
        [TestCase(null, GameSession.DefaultName)]
        [TestCase("<b>Zé</b>", "bZé/b")]
        [TestCase("NomeCompridoDemais", "NomeComprido")]
        public void NomeELimpo(string typed, string expected) => Assert.AreEqual(expected, GameSession.CleanName(typed));
    }
}
