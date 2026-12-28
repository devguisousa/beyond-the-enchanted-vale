using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Items;
using EnchantedVale.Progress;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class GrowthTests
    {
        static HeroGrowth At(int level, params int[] ranks)
        {
            var hero = new HeroGrowth();
            hero.Load(level, 0, ranks);
            return hero;
        }

        [Test]
        public void ComecaFracoECresce()
        {
            var hero = new HeroGrowth();
            Assert.AreEqual(40f, hero.MaxHealth);
            Assert.AreEqual(0, hero.Points);
            int leveled = 0;
            hero.LeveledUp += levels => leveled += levels;
            hero.Gain(hero.Needed - 1);
            Assert.AreEqual(1, hero.Level);
            hero.Gain(1);
            Assert.AreEqual(2, hero.Level);
            Assert.AreEqual(1, hero.Points);
            Assert.AreEqual(1, leveled);
            Assert.Greater(hero.MaxHealth, 40f);
        }

        [Test]
        public void MuitaExperienciaSobeVariosNiveisEPara()
        {
            var hero = new HeroGrowth();
            hero.Gain(HeroGrowth.NeededAt(1) + HeroGrowth.NeededAt(2) + 5);
            Assert.AreEqual(3, hero.Level);
            Assert.AreEqual(5, hero.Experience);
            hero.Gain(100_000_000);
            Assert.AreEqual(HeroGrowth.MaxLevel, hero.Level);
            hero.Gain(100);
            Assert.AreEqual(0, hero.Experience);
        }

        [Test]
        public void TalentosPedemPontosECaminho()
        {
            var hero = At(3 + TalentInfo.MaxRank);
            Assert.IsFalse(hero.Learn(Talent.KeenEye), "o segundo passo do caminho espera o primeiro");
            for (int i = 0; i < TalentInfo.MaxRank; i++) Assert.IsTrue(hero.Learn(Talent.FirmHand));
            Assert.IsFalse(hero.Learn(Talent.FirmHand), "já está completo");
            Assert.IsTrue(hero.Learn(Talent.KeenEye));
            Assert.AreEqual(1, hero.Points);
            Assert.IsTrue(hero.Learn(Talent.ThickSkin));
            Assert.AreEqual(0, hero.Points);
            Assert.IsFalse(hero.Learn(Talent.ThickSkin), "sem pontos, não aprende");
        }

        [Test]
        public void TalentoDeArmaNaoAjudaMagia()
        {
            var plain = At(8);
            var fighter = At(8, 3);
            Assert.Greater(fighter.DamageWith(ItemKind.Weapon), plain.DamageWith(ItemKind.Weapon));
            Assert.AreEqual(plain.DamageWith(ItemKind.Staff), fighter.DamageWith(ItemKind.Staff));
        }

        [Test]
        public void NinguemAprendeTudo() => Assert.Less(HeroGrowth.MaxLevel - 1, TalentInfo.All.Count * TalentInfo.MaxRank, "sobrar talento é o que faz a escolha valer");

        [Test]
        public void CadaNivelPedeMaisLutasQueOAnterior()
        {
            Assert.AreEqual(200, HeroGrowth.MaxLevel);
            // uma criatura do nível do herói também ensina mais a cada nível: a conta é em lutas, e não em pontos
            double Fights(int level) => HeroGrowth.NeededAt(level) / (12.0 * (1.0 + EnemyData.PowerPerLevel * (level - 1)));
            for (int level = 2; level < HeroGrowth.MaxLevel; level++) Assert.Greater(Fights(level), Fights(level - 1), $"nível {level}");
        }

        [Test]
        public void TodoGrauAcrescentaENenhumPassaDoTotal()
        {
            foreach (var talent in TalentInfo.All)
            {
                Assert.AreEqual(0f, talent.At(0));
                Assert.AreEqual(talent.Full, talent.At(TalentInfo.MaxRank), 0.001f);
                for (int rank = 1; rank <= TalentInfo.MaxRank; rank++)
                {
                    Assert.Greater(talent.At(rank), talent.At(rank - 1), talent.Name);
                    Assert.AreNotEqual(talent.Describe(rank - 1), talent.Describe(rank), $"{talent.Name}, grau {rank}: o texto deveria mudar");
                }
            }
            var top = At(200, Enumerable.Repeat(0, 12).Select((_, i) => i is 1 or 5 or 10 ? TalentInfo.MaxRank : 0).ToArray());
            Assert.Greater(top.BlowPace, 0.6f, "o golpe ainda precisa ser visto");
            Assert.Greater(top.SpellCost, 0.3f);
            Assert.Greater(top.DodgeCost, 0.3f);
        }

        [Test]
        public void ListaSegueAOrdemDoJogoSalvo()
        {
            for (int i = 0; i < TalentInfo.All.Count; i++) Assert.AreEqual((Talent)i, TalentInfo.All[i].Id);
        }

        [Test]
        public void CarregarCorrigeOQueNaoFecha()
        {
            var old = At(0);
            Assert.AreEqual(1, old.Level, "jogo salvo antes dos níveis");
            var broken = At(2, 3, 3, 3);
            Assert.AreEqual(1, broken.Points, "pontos demais voltam para o jogador");
            Assert.AreEqual(0, broken.Ranks.Sum());
        }

        [Test]
        public void CriaturaFracaEnsinaPouco()
        {
            Assert.AreEqual(12, At(3).WorthOf(12, 1));
            Assert.AreEqual(3, At(10).WorthOf(12, 1));
        }

        [Test]
        public void AumentarAVidaNaoCuraFerimento()
        {
            var vitals = new Vitals(40f, 60f);
            vitals.Hurt(30f);
            vitals.Resize(50f, 60f);
            Assert.AreEqual(20f, vitals.Health);
            Assert.AreEqual(50f, vitals.MaxHealth);
        }
    }
}
