using EnchantedVale.Settings;
using NUnit.Framework;
using UnityEngine.InputSystem;

namespace EnchantedVale.Tests
{
    public sealed class SettingsTests
    {
        [SetUp] public void SetUp() => GameSettings.Detach(true);
        [TearDown] public void TearDown() => GameSettings.Detach(false);

        [Test]
        public void TeclaUsadaPorOutraAcaoTrocaDeLugar()
        {
            Assert.IsTrue(KeyMap.Assign(Command.Strike, Key.K));
            Assert.AreEqual(Key.K, KeyMap.Of(Command.Strike));
            Assert.AreEqual(Key.J, KeyMap.Of(Command.Guard), "quem perdeu a tecla fica com a que sobrou");
            KeyMap.Reset();
            Assert.AreEqual(Key.J, KeyMap.Of(Command.Strike));
        }

        [Test]
        public void TeclaDeAndarNaoPodeSerUsada()
        {
            Assert.IsFalse(KeyMap.Assign(Command.Eat, Key.W));
            Assert.AreEqual(Key.F, KeyMap.Of(Command.Eat));
        }

        [Test]
        public void NivelGraficoAcompanhaAsOpcoes()
        {
            GameSettings.Graphics = GraphicsLevel.Medium;
            Assert.IsTrue(GameSettings.EffectLights);
            Assert.IsFalse(GameSettings.SpellTrails);
            GameSettings.GroundMarks = false;
            Assert.AreEqual(GraphicsLevel.Custom, GameSettings.Graphics);
            GameSettings.Graphics = GraphicsLevel.High;
            Assert.AreEqual(GraphicsLevel.High, GameSettings.Graphics);
        }

        [Test]
        public void PreferenciaVoltaDoDisco()
        {
            GameSettings.Detach(false);
            float before = GameSettings.MusicVolume;
            try
            {
                GameSettings.MusicVolume = 0.33f;
                GameSettings.Forget();
                Assert.AreEqual(0.33f, GameSettings.MusicVolume, 0.001f);
            }
            finally { GameSettings.MusicVolume = before; }
        }
    }
}
