using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Items;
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
            Assert.AreEqual(vitals.MaxEnergy, vitals.Energy);
        }

        /// <summary>O fôlego volta logo; o que a magia gastou, devagar. Comer ou beber adianta.</summary>
        [Test]
        public void MagiaCansaMaisQueEsquiva()
        {
            var vitals = new Vitals();
            Assert.IsTrue(vitals.Cast(50f));
            Assert.IsTrue(vitals.Spend(30f));
            Assert.AreEqual(20f, vitals.Energy);
            for (int i = 0; i < 40; i++) vitals.Tick(0.1f);
            Assert.That(vitals.Energy, Is.InRange(50f, 68f), "a esquiva voltou, e a magia mal começou");
            vitals.Recover(20f);
            Assert.Less(vitals.Fatigue, 25f);
            for (int i = 0; i < 150; i++) vitals.Tick(0.1f);
            Assert.AreEqual(vitals.MaxEnergy, vitals.Energy);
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

        [Test]
        public void MovimentosDasArmasCabemNaFolha()
        {
            foreach (WeaponStyle style in System.Enum.GetValues(typeof(WeaponStyle)))
                foreach (var move in WeaponMove.Of(style))
                {
                    Assert.AreEqual(WeaponMove.Frames, move.Rhythm.Length, style.ToString());
                    float total = 0f;
                    for (int i = 0; i < WeaponMove.Frames; i++) total += move.SecondsOf(i, 0.5f);
                    Assert.AreEqual(0.5f, total, 0.001f, "o ritmo só divide o tempo, não muda o total");
                    foreach (int hit in move.Hits) Assert.That(hit, Is.InRange(1, WeaponMove.Frames - 1));
                }
        }

        [TestCase(1f, 0f, 0)]
        [TestCase(0f, -1f, 4)]
        [TestCase(-1f, 0f, 8)]
        [TestCase(0f, 1f, 12)]
        [TestCase(1f, 0.05f, 0)]
        public void ProjetilApontaParaOndeVoa(float x, float y, int expected) => Assert.AreEqual(expected, Projectile.PartFor(new UnityEngine.Vector2(x, y), 16));

        [Test]
        public void EscudoMelhorDefendeMelhor()
        {
            for (int tier = 2; tier <= 4; tier++)
            {
                Assert.Less(Guard.DamageAfter(GuardResult.Held, 20f, tier), Guard.DamageAfter(GuardResult.Held, 20f, tier - 1));
                Assert.Less(Guard.EnergyCost(20f, tier), Guard.EnergyCost(20f, tier - 1));
            }
        }

        /// <summary>Lê as armas do jogo: degrau acima sempre bate mais do que o de baixo, comparando perto com perto e longe com longe.</summary>
        [Test]
        public void ArmaMaisForteDaMaisDano()
        {
            var arms = UnityEditor.AssetDatabase.FindAssets("t:ItemData", new[] { "Assets/_Project/ScriptableObjects/Items" })
                .Select(g => UnityEditor.AssetDatabase.LoadAssetAtPath<ItemData>(UnityEditor.AssetDatabase.GUIDToAssetPath(g))).Where(i => i.Damage > 0f).ToArray();
            Assert.GreaterOrEqual(arms.Length, 11);
            int RangeOf(ItemData a) => a.Kind == ItemKind.Staff ? 2 : a.Reach > 0f ? 0 : 1;
            foreach (var strong in arms)
            {
                Assert.GreaterOrEqual(strong.Tier, 1, strong.Id);
                Assert.AreEqual(strong.Kind == ItemKind.Weapon && strong.Tier > 1, strong.Endurance > 0, strong.Id + ": só o que se tem no começo não quebra");
                foreach (var weak in arms.Where(w => w.Tier < strong.Tier && RangeOf(w) == RangeOf(strong)))
                    Assert.Greater(strong.Damage / strong.SwingSeconds, weak.Damage / weak.SwingSeconds, $"{strong.Id} precisa bater mais que {weak.Id}");
                if (strong.Tier > 1) Assert.Greater(strong.Damage, arms.First(a => a.Id == "old_sword").Damage, strong.Id + ": até no golpe, passa da espada velha");
            }
        }

        [Test]
        public void QualidadeAumentaDanoEResistencia()
        {
            for (int level = 1; level <= Quality.Max; level++)
            {
                Assert.Greater(Quality.Damage(level), Quality.Damage(level - 1));
                Assert.Greater(Quality.Endurance(90, level), Quality.Endurance(90, level - 1));
            }
            Assert.AreEqual(Quality.Damage(Quality.Max), Quality.Damage(99), "um número estranho no jogo salvo não quebra nada");
        }
    }
}
