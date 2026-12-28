using EnchantedVale.UI;
using EnchantedVale.World;
using NUnit.Framework;
using UnityEngine;

namespace EnchantedVale.Tests
{
    public sealed class LifeTests
    {
        [Test]
        public void SombraAcompanhaOSol()
        {
            Assert.Less(SunShadows.SlantAt(7f), -0.7f);
            Assert.AreEqual(0f, SunShadows.SlantAt(12.5f), 0.01f, "ao meio-dia, o sol está em cima");
            Assert.Greater(SunShadows.SlantAt(18f), 0.7f);
            Assert.AreEqual(0f, SunShadows.SlantAt(23f));
            Assert.Less(SunShadows.WeightAt(23f), SunShadows.WeightAt(12f));
        }

        [Test]
        public void RaioDeSolSoNaHoraDele()
        {
            Assert.AreEqual(1f, SunBeam.StrengthAt(8f, 8f, 2.4f));
            Assert.AreEqual(0f, SunBeam.StrengthAt(12f, 8f, 2.4f));
        }

        [Test]
        public void CameraDaCenaTerminaNoHeroi()
        {
            var path = new[] { new Vector2(0f, 0f), new Vector2(10f, 0f) };
            var hero = new Vector2(10f, 5f);
            Assert.AreEqual(path[0], Cinema.PointAt(path, hero, 0f));
            Assert.AreEqual(new Vector2(7.5f, 0f), Cinema.PointAt(path, hero, 0.5f));
            Assert.AreEqual(hero, Cinema.PointAt(path, hero, 1f));
            Assert.AreEqual(0f, Cinema.AwayAt(0f), 0.001f);
            Assert.AreEqual(1f, Cinema.AwayAt(0.5f), 0.001f);
            Assert.AreEqual(0f, Cinema.AwayAt(1f), 0.001f);
        }
    }
}
