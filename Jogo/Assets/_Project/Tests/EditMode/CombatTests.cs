using EnchantedVale.Combat;
using EnchantedVale.Saving;
using NUnit.Framework;

namespace EnchantedVale.Tests
{
    public sealed class CombatTests
    {
        [Test]
        public void EnergiaGastaDescansaEVolta()
        {
            var vitals = new Vitals();
            Assert.IsTrue(vitals.Spend(90f));
            Assert.IsFalse(vitals.Spend(20f), "sem energia, não gasta nada");
            Assert.AreEqual(10f, vitals.Energy);
            vitals.Tick(0.3f);
            Assert.AreEqual(10f, vitals.Energy, "ainda está recuperando o fôlego");
            vitals.Tick(0.4f);
            vitals.Tick(10f);
            Assert.AreEqual(Vitals.MaxEnergy, vitals.Energy);
        }

        [TestCase(false, true, 0.1f, false, 100f, GuardResult.None)]
        [TestCase(true, false, 0.1f, false, 100f, GuardResult.None)]
        [TestCase(true, true, 0.1f, false, 100f, GuardResult.Precise)]
        [TestCase(true, true, 0.1f, true, 100f, GuardResult.Impact)]
        [TestCase(true, true, 1f, false, 100f, GuardResult.Held)]
        [TestCase(true, true, 1f, true, 5f, GuardResult.Broken)]
        public void BloqueioDependeDoMomento(bool raised, bool facing, float seconds, bool heavy, float energy, GuardResult expected) =>
            Assert.AreEqual(expected, Guard.Resolve(raised, facing, seconds, heavy, 16f, energy));

        [Test]
        public void EspecialSoSaiComABarraCheia()
        {
            var gauge = new SpecialGauge();
            gauge.Add(SpecialGauge.Max - 1f);
            Assert.IsFalse(gauge.Use());
            Assert.AreEqual(SpecialGauge.Max - 1f, gauge.Value, "tentar cedo não gasta nada");
            gauge.Add(50f);
            Assert.AreEqual(SpecialGauge.Max, gauge.Value);
            Assert.IsTrue(gauge.Use());
            Assert.AreEqual(0f, gauge.Value);
        }

        [Test]
        public void BloqueioCertoAnulaEOContinuoReduz()
        {
            Assert.AreEqual(0f, Guard.DamageAfter(GuardResult.Precise, 20f));
            Assert.AreEqual(5f, Guard.DamageAfter(GuardResult.Held, 20f));
            Assert.AreEqual(20f, Guard.DamageAfter(GuardResult.Broken, 20f));
            Assert.Greater(Guard.StunSeconds(GuardResult.Impact), Guard.StunSeconds(GuardResult.Precise));
        }
    }
}
