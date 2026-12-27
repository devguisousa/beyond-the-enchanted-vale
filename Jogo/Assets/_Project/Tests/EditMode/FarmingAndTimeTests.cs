using EnchantedVale.Farming;
using EnchantedVale.Items;
using EnchantedVale.World;
using NUnit.Framework;
using UnityEngine;

namespace EnchantedVale.Tests
{
    public sealed class FarmingAndTimeTests
    {
        [Test]
        public void DiaViraAsSeisDaManha()
        {
            var clock = new GameClock(23f);
            Assert.AreEqual(1, clock.Day);
            Assert.AreEqual(0, clock.Advance(6 * 60), "às 5h ainda é o mesmo dia");
            Assert.AreEqual(1, clock.Advance(60));
            Assert.AreEqual(2, clock.Day);
            Assert.AreEqual(6f, clock.Hour, 0.001f);
        }

        [TestCase(8f)]
        [TestCase(23f)]
        [TestCase(3f)]
        public void DormirLevaAoAmanhecerSeguinte(float hour)
        {
            var clock = new GameClock(hour);
            clock.SkipToMorning();
            Assert.AreEqual(2, clock.Day);
            Assert.AreEqual(6f, clock.Hour, 0.001f);
        }

        [TestCase(12f, 0f)]
        [TestCase(18.75f, 0.5f)]
        [TestCase(23f, 1f)]
        [TestCase(2f, 1f)]
        public void EscuridaoAcompanhaAHora(float hour, float expected) =>
            Assert.AreEqual(expected, DayLighting.DarknessAt(hour), 0.001f);

        [Test]
        public void PlantaSoCresceRegada()
        {
            var crop = ScriptableObject.CreateInstance<CropData>();   // 3 dias
            var plot = new PlotState();
            Assert.IsTrue(plot.Plant(crop));
            Assert.IsFalse(plot.Plant(crop), "canteiro ocupado");

            plot.StartNewDay();
            Assert.AreEqual(0, plot.GrownDays, "sem água, não cresce");
            for (int i = 0; i < 3; i++)
            {
                Assert.IsNull(plot.TakeHarvest());
                Assert.IsTrue(plot.Water());
                Assert.IsFalse(plot.Water(), "já regada hoje");
                plot.StartNewDay();
            }
            Assert.IsTrue(plot.IsMature);
            Assert.AreSame(crop, plot.TakeHarvest());
            Assert.IsTrue(plot.IsEmpty);
        }

        [Test]
        public void InventarioEmpilhaEDizOQueNaoCoube()
        {
            var item = ScriptableObject.CreateInstance<ItemData>();   // pilha de 99
            var bag = new Inventory(2);
            Assert.AreEqual(0, bag.Add(item, 60));
            Assert.AreEqual(0, bag.Add(item, 60));
            Assert.AreEqual(99, bag[0].Count);
            Assert.AreEqual(21, bag[1].Count);
            Assert.IsFalse(bag.CanAdd(item, 79));
            Assert.AreEqual(1, bag.Add(item, 79));
            Assert.AreEqual(198, bag.CountOf(item));
        }

        [Test]
        public void MoverTrocaOuJunta()
        {
            var a = ScriptableObject.CreateInstance<ItemData>();
            var b = ScriptableObject.CreateInstance<ItemData>();
            var bag = new Inventory(3);
            bag.Add(a, 5);
            bag.Add(b, 7);
            bag.Move(0, 1);
            Assert.AreSame(b, bag[0].Item);
            Assert.AreSame(a, bag[1].Item);
            bag.Move(1, 2);
            bag.Add(a, 3);
            Assert.AreEqual(8, bag[2].Count);
            Assert.IsTrue(bag.RemoveAt(2, 8));
            Assert.IsTrue(bag[2].IsEmpty);
            Assert.IsFalse(bag.RemoveAt(2));
        }
    }
}
