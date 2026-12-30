using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.IO;
using EnchantedVale.Characters;
using EnchantedVale.Core;
using EnchantedVale.Combat;
using EnchantedVale.Dialogue;
using EnchantedVale.Forge;
using EnchantedVale.Farming;
using EnchantedVale.Inner;
using EnchantedVale.Interaction;
using EnchantedVale.Items;
using EnchantedVale.NPCs;
using EnchantedVale.Menu;
using EnchantedVale.Player;
using EnchantedVale.Relations;
using EnchantedVale.Saving;
using EnchantedVale.Shop;
using EnchantedVale.Sound;
using EnchantedVale.Settings;
using EnchantedVale.Story;
using EnchantedVale.UI;
using EnchantedVale.World;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.UIElements;

namespace EnchantedVale.Tests
{
    /// <summary>Joga a cena de verdade, com teclado simulado.</summary>
    public sealed class ValleyRoadTests
    {
        const float MapHeight = 34f;

        Keyboard keyboard;
        PlayerController player;
        CharacterView view;

        [UnitySetUp]
        public IEnumerator SetUp()
        {
            // nada de tocar no jogo salvo nem nas preferências de quem está testando
            SaveFile.FolderOverride = Path.Combine(Path.GetTempPath(), "vale-test-" + Guid.NewGuid().ToString("N"));
            GameSettings.Detach(true);
            GameSettings.ActionAnimations = false;
            GameSettings.Scenes = false;
            // os testes antigos medem um golpe de cada vez
            Enemy.OnlyFirst = true;
            NpcController.StaysPut = true;
            GameSession.StartNew("Teste");
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
#if UNITY_EDITOR
            InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
#endif
            keyboard = InputSystem.AddDevice<Keyboard>("TestKeyboard");
            yield return LoadValley();
        }

        IEnumerator LoadValley()
        {
            yield return SceneManager.LoadSceneAsync("ValleyRoad");
            player = UnityEngine.Object.FindFirstObjectByType<PlayerController>();
            view = player.GetComponent<CharacterView>();
            yield return null;
        }

        [TearDown]
        public void TearDown()
        {
            InputSystem.RemoveDevice(keyboard);
            Enemy.OnlyFirst = false;
            Time.captureDeltaTime = 0f;
            NpcController.StaysPut = false;
            GameSettings.Detach(false);
            SaveFile.FolderOverride = null;
            Time.timeScale = 1f;
        }

        [UnityTest]
        public IEnumerator AndaCorreEPara()
        {
            Vector2 start = player.transform.position;
            Hold(Key.D);
            yield return new WaitForSeconds(0.6f);
            float walked = player.transform.position.x - start.x;
            Assert.AreEqual(Gait.Walk, view.Gait);
            Assert.AreEqual(FacingView.East, view.Facing.View);
            Assert.That(walked, Is.InRange(1.2f, 1.8f));

            float from = player.transform.position.x;
            Hold(Key.D, Key.LeftShift);
            yield return new WaitForSeconds(0.6f);
            Assert.AreEqual(Gait.Run, view.Gait);
            Assert.Greater(player.transform.position.x - from, walked * 1.4f);

            Hold();
            yield return new WaitForSeconds(0.4f);
            Assert.AreEqual(Gait.Idle, view.Gait);
        }

        [UnityTest]
        public IEnumerator ACasaBloqueiaOCaminho()
        {
            Hold(Key.W);
            yield return new WaitForSeconds(2.5f);
            Assert.AreEqual(FacingView.North, view.Facing.View);
            Assert.AreEqual(Gait.Idle, view.Gait, "encostado na parede, não deve andar no lugar");
            Assert.Less(player.transform.position.y, MapHeight - 18.8f, "não pode entrar na casa");
        }

        [UnityTest]
        public IEnumerator CameraSegueOHeroi()
        {
            Hold(Key.D, Key.LeftShift);
            yield return new WaitForSeconds(1f);
            Assert.AreEqual(player.transform.position.x, Camera.main.transform.position.x, 0.1f);
            // no canto do mapa, a câmera para antes da borda
            Hold();
            yield return Place(2f, 20f);
            Assert.AreEqual(10f, Camera.main.transform.position.x, 0.05f);
        }

        [UnityTest]
        public IEnumerator PlacaPodeSerLida()
        {
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            yield return Place(36.7f, 20.4f);
            yield return Tap(Key.E);
            Assert.IsTrue(box.IsOpen);
            StringAssert.StartsWith("Para a esquerda", box.Session.Line);
        }

        /// <summary>No modo Teste, a estrada do lago não tem cerca. Na história, quem cuida disso é NaHistoriaAEstradaDoLagoTemCerca.</summary>
        [UnityTest]
        public IEnumerator EstradaDoSulPassaNoTeste()
        {
            yield return Place(34.6f, 24f);
            Hold(Key.S);
            yield return new WaitForSeconds(2f);
            Assert.Less(player.transform.position.y, MapHeight - 25.6f);
        }

        [UnityTest]
        public IEnumerator PortaoDaPassagemParaOVilarejo()
        {
            yield return Place(47f, 10f);
            yield return WalkUntil(Key.W, () => player.transform.position.y > 100f);
            Assert.Greater(player.transform.position.y, 100f, "passar pelo portão deveria levar ao vilarejo");
            Assert.Greater(Camera.main.transform.position.y, 100f);

            yield return WaitUntilFree();
            yield return WalkUntil(Key.S, () => player.transform.position.y < 50f);
            Assert.AreEqual(47f, player.transform.position.x, 0.2f, "deveria voltar para a frente do portão");
            yield return WaitUntilFree();
            Assert.AreEqual(FacingView.South, view.Facing.View);
        }

        [UnityTest]
        public IEnumerator ArvoreFicaTransparenteComOHeroiAtras()
        {
            // um exemplar de cada tipo: as mudas são baixas, e as grandes, altas
            var kinds = UnityEngine.Object.FindObjectsByType<FadeWhenCovering>(FindObjectsSortMode.None).Where(f => f.name.StartsWith("arvore"))
                // sempre as mesmas: as mais perto de casa, longe das paredes e das passagens de região
                .OrderBy(f => (f.transform.position - player.transform.position).sqrMagnitude).GroupBy(f => f.name).Select(g => g.First()).ToArray();
            Assert.AreEqual(8, kinds.Length);
            int seen = 0;
            foreach (var tree in kinds)
            {
                var image = tree.GetComponent<SpriteRenderer>();
                var area = tree.GetComponents<Collider2D>().First(c => c.isTrigger).bounds;
                foreach (var spot in new[] { area.center, new Vector3(area.center.x, area.max.y), new Vector3(area.min.x, area.center.y), new Vector3(area.max.x, area.center.y) })
                {
                    player.Teleport(spot);
                    yield return new WaitForSeconds(0.3f);
                    // na borda do mapa, a parede empurra o herói: ali ninguém chega. No alto da copa, os pés só entram 0,065 na área
                    if (Vector2.Distance(player.transform.position, spot) > 0.05f) continue;
                    seen++;
                    Assert.AreEqual(0.42f, image.color.a, 0.01f, $"{tree.name} em {spot - tree.transform.position}");
                    for (int i = 0; i < 20; i++)
                    {
                        yield return null;
                        Assert.AreEqual(0.42f, image.color.a, 0.01f, tree.name + " não pode piscar com o herói parado");
                    }
                }
                Assert.Less(tree.transform.position.y, player.transform.position.y, tree.name + ": o herói é desenhado atrás");
                player.Teleport(new Vector2(area.center.x, area.max.y + 0.4f));
                yield return new WaitForSeconds(0.3f);
                Assert.AreEqual(1f, image.color.a, 0.01f, tree.name + " deveria voltar ao normal");
            }
            Assert.Greater(seen, 24, "quase todos os lugares precisam ser alcançáveis");
        }

        /// <summary>Em meio pixel, a placa de vídeo troca de coluna conforme a câmera anda: tracinhos correm pelo desenho.</summary>
        [UnityTest]
        public IEnumerator CenarioFicaAlinhadoAosPixels()
        {
            yield return null;
            var wrong = UnityEngine.Object.FindObjectsByType<SpriteRenderer>(FindObjectsSortMode.None)
                .Where(r => r.sprite != null && r.drawMode == SpriteDrawMode.Simple && r.GetComponentInParent<Rigidbody2D>() == null && r.GetComponent<Critter>() == null)
                .Where(r => Off(r.transform.position.x * 32f - r.sprite.pivot.x) || Off(r.transform.position.y * 32f - r.sprite.pivot.y))
                .Select(r => r.name).Distinct().ToArray();
            Assert.IsEmpty(wrong, string.Join(", ", wrong));

            static bool Off(float pixels) => Mathf.Abs(pixels - Mathf.Round(pixels)) > 0.02f;
        }

        // ---------------------------------------------------------------- combate
        IEnumerator EnterCave()
        {
            var inside = GameObject.Find("Cave Entrance Inside").transform.position;
            player.Teleport(inside, Vector2.up);
            yield return new WaitForFixedUpdate();
            yield return null;
        }

        void HoldItem(string id)
        {
            var bag = player.Inventory;
            int from = Enumerable.Range(0, bag.Items.Capacity).First(i => !bag.Items[i].IsEmpty && bag.Items[i].Item.Id == id);
            // o que está fora da barra rápida troca de lugar com o último espaço dela
            int slot = from < PlayerInventory.HotbarSize ? from : PlayerInventory.HotbarSize - 1;
            bag.Items.Move(from, slot);
            bag.Select(slot);
        }

        /// <summary>Leva o herói para perto de uma criatura, já olhando para ela.</summary>
        IEnumerator Approach(Enemy enemy, float distance)
        {
            player.Teleport((Vector2)enemy.transform.position + Vector2.left * distance, Vector2.right);
            yield return new WaitForFixedUpdate();
        }

        [UnityTest]
        public IEnumerator EspadaDerrotaSlimeEDeixaItem()
        {
            yield return SetHour(10f);
            yield return EnterCave();
            HoldItem("old_sword");
            var combat = player.GetComponent<HeroCombat>();
            var slime = Enemy.Alive.First(e => e is Slime);
            float full = slime.Health;
            yield return Approach(slime, 0.9f);
            yield return Tap(Key.J);
            Assert.IsTrue(combat.IsSwinging);
            Assert.AreEqual(combat.Vitals.MaxEnergy, combat.Vitals.Energy, "espada não gasta energia");
            float limit = Time.time + 1f;
            while (slime.Health >= full && Time.time < limit) yield return null;
            Assert.Less(slime.Health, full, "o golpe deveria acertar");
            for (int i = 0; i < 30 && !slime.IsDead; i++)
            {
                combat.Vitals.Restore();
                yield return Approach(slime, 0.8f);
                yield return Tap(Key.J);
                yield return new WaitForSeconds(0.45f);
            }
            Assert.IsTrue(slime.IsDead);
            Assert.IsFalse(Enemy.Alive.Contains(slime));
        }

        /// <summary>Cada criatura tem três ataques. Ficar parado custa vida; quem sai do aviso escapa.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator CadaCriaturaTemTresAtaques()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var combat = player.GetComponent<HeroCombat>();
            var kinds = new (string name, bool ruin, float second, float third, Func<Enemy, bool> isIt)[]
            {
                ("slime", false, 3.2f, 1.2f, e => e is Slime), ("fungo", false, 2.2f, 2.4f, e => e is LivingFungus), ("troll", true, 4f, 1.8f, e => e is Brute b && !b.name.StartsWith("Rooted")),
                ("enraizado", true, 2.8f, 2.8f, e => e.name.StartsWith("Rooted")), ("lobisomem", true, 2f, 3f, e => e is Werewolf), ("fantasma", true, 2f, 2.6f, e => e is Ghost),
            };
            foreach (var (name, ruin, second, third, isIt) in kinds)
                foreach (var attack in new[] { Attack.Second, Attack.Third })
                {
                    yield return SetHour(10f);
                    yield return ruin ? EnterRuin() : EnterCave();
                    var enemy = Enemy.Alive.First(isIt);
                    // só ela luta: as outras ficam longe demais para ver
                    foreach (var other in Enemy.Alive.Where(e => e != enemy).ToArray()) other.gameObject.SetActive(false);
                    combat.Vitals.Restore();
                    // acorda quem se disfarça
                    yield return Approach(enemy, 1.1f);
                    for (float wake = Time.time + 1.6f; Time.time < wake;) yield return null;
                    combat.Vitals.Restore();
                    enemy.Order = attack;
                    yield return Approach(enemy, attack == Attack.Second ? second : third);
                    float limit = Time.time + 9f, before = combat.Vitals.Health;
                    bool shown = false;
                    while (combat.Vitals.Health >= before && Time.time < limit)
                    {
                        if (enemy.Order == null && !shown && !string.IsNullOrEmpty(folder) && (UnityEngine.Object.FindFirstObjectByType<EnemyShot>() != null || UnityEngine.Object.FindFirstObjectByType<GroundHazard>() != null || UnityEngine.Object.FindFirstObjectByType<ScreamRing>() != null))
                        {
                            shown = true;
                            yield return new WaitForSeconds(0.22f);
                            yield return Shot(folder, $"ataque_{name}_{attack}");
                        }
                        // fica no alcance pedido até ela começar
                        if (enemy.Order != null) player.Teleport((Vector2)enemy.transform.position + Vector2.left * (attack == Attack.Second ? second : third), Vector2.right);
                        yield return null;
                    }
                    Assert.IsNull(enemy.Order, $"{name}: não usou {attack}");
                    Assert.Less(combat.Vitals.Health, before, $"{name}: {attack} deveria ferir quem fica parado");
                    if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, $"ataque_{name}_{attack}_acerto");
                    yield return new WaitForSeconds(1.5f);
                    yield return LoadValley();
                    combat = player.GetComponent<HeroCombat>();
                }
        }

        [UnityTest]
        public IEnumerator DaParaSairDaPedraEDasRaizes()
        {
            var combat = player.GetComponent<HeroCombat>();
            foreach (bool rooted in new[] { false, true })
            {
                yield return SetHour(10f);
                yield return EnterRuin();
                var enemy = Enemy.Alive.First(e => e is Brute && e.name.StartsWith("Rooted") == rooted);
                foreach (var other in Enemy.Alive.Where(e => e != enemy).ToArray()) other.gameObject.SetActive(false);
                yield return Approach(enemy, 1.5f);
                yield return new WaitForSeconds(1.4f);
                combat.Vitals.Restore();
                enemy.Order = Attack.Second;
                yield return Approach(enemy, 4f);
                float limit = Time.time + 6f;
                while (UnityEngine.Object.FindFirstObjectByType<EnemyShot>() == null && UnityEngine.Object.FindFirstObjectByType<GroundHazard>() == null && Time.time < limit) yield return null;
                float before = combat.Vitals.Health;
                // quem não para de andar não é pego
                for (float end = Time.time + 1.3f; Time.time < end;)
                {
                    player.Teleport((Vector2)player.transform.position + Vector2.down * (5f * Time.deltaTime));
                    yield return null;
                }
                Assert.AreEqual(before, combat.Vitals.Health, 0.01f, rooted ? "raízes" : "pedra");
                yield return LoadValley();
                combat = player.GetComponent<HeroCombat>();
            }
        }

        [UnityTest]
        public IEnumerator SozinhasElasVariamOsAtaques()
        {
            Enemy.OnlyFirst = false;
            yield return SetHour(10f);
            yield return EnterRuin();
            var combat = player.GetComponent<HeroCombat>();
            var troll = Enemy.Alive.First(e => e is Brute b && !b.name.StartsWith("Rooted"));
            foreach (var other in Enemy.Alive.Where(e => e != troll).ToArray()) other.gameObject.SetActive(false);
            combat.Shelter(9999f);
            var seen = new HashSet<string>();
            for (float limit = Time.time + 40f; Time.time < limit && seen.Count < 3;)
            {
                // ora longe, ora perto
                player.Teleport((Vector2)troll.transform.position + Vector2.left * (Time.time % 8f < 4f ? 4f : 1.4f), Vector2.right);
                foreach (var motion in new[] { "Warn", "Warn2", "Warn3" }) if (IsPlaying(troll, motion)) seen.Add(motion);
                yield return null;
            }
            CollectionAssert.AreEquivalent(new[] { "Warn", "Warn2", "Warn3" }, seen);
        }

        /// <summary>Se o quadro à mostra é de um movimento, pela posição na folha.</summary>
        static bool IsPlaying(Enemy enemy, string motion)
        {
            const System.Reflection.BindingFlags any = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance;
            var range = ((MotionRange[])typeof(Enemy).GetField("motions", any).GetValue(enemy))[(int)Enum.Parse(typeof(Combat.Motion), motion)];
            int frame = Array.IndexOf((Sprite[])typeof(Enemy).GetField("frames", any).GetValue(enemy), enemy.GetComponent<SpriteRenderer>().sprite);
            return frame >= range.first && frame < range.first + range.count;
        }

        [UnityTest]
        public IEnumerator BrasasSoltamTresEstilhacos()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return SetHour(10f);
            yield return EnterRuin();
            HoldItem("ember_grimoire");
            var combat = player.GetComponent<HeroCombat>();
            combat.Shelter(9999f);
            var rooted = Enemy.Alive.First(e => e.name.StartsWith("Rooted"));
            float far = 0f, near = 0f;
            foreach (float distance in new[] { 3.8f, 1.2f })
            {
                yield return Approach(rooted, distance);
                yield return new WaitForSeconds(0.5f);
                float health = rooted.Health;
                yield return Approach(rooted, distance);
                yield return Tap(Key.J);
                int most = 0;
                for (float limit = Time.time + 1.4f; Time.time < limit;)
                {
                    int flying = UnityEngine.Object.FindObjectsByType<Projectile>(FindObjectsSortMode.None).Length;
                    if (flying > most && flying == 3 && distance > 2f && !string.IsNullOrEmpty(folder)) yield return Shot(folder, "estilhacos");
                    most = Mathf.Max(most, flying);
                    yield return null;
                }
                if (distance > 2f) Assert.AreEqual(3, most, "são três pedaços");
                if (distance > 2f) far = health - rooted.Health;
                else near = health - rooted.Health;
            }
            Assert.Greater(far, 0f, "de longe, ao menos um acerta");
            Assert.Greater(near, far * 1.5f, "de perto, acertam mais");
        }

        [UnityTest]
        public IEnumerator FungoFingeQueECogumelo()
        {
            yield return SetHour(10f);
            yield return EnterCave();
            var fungus = (LivingFungus)Enemy.Alive.First(e => e is LivingFungus);
            Assert.IsTrue(fungus.IsAsleep);
            yield return Approach(fungus, 1.2f);
            yield return new WaitForSeconds(0.3f);
            Assert.IsFalse(fungus.IsAsleep, "com alguém perto, acorda");
            var combat = player.GetComponent<HeroCombat>();
            float limit = Time.time + 6f;
            while (combat.Vitals.Health >= combat.Vitals.MaxHealth && Time.time < limit) yield return null;
            Assert.Less(combat.Vitals.Health, combat.Vitals.MaxHealth, "os esporos deveriam acertar quem fica parado");
        }

        [UnityTest]
        public IEnumerator EscudoEEsquivaProtegem()
        {
            yield return EnterCave();
            var combat = player.GetComponent<HeroCombat>();
            Vector2 front = (Vector2)player.transform.position + Vector2.up;
            Hold(Key.K);
            yield return null;
            yield return null;
            Assert.IsTrue(combat.IsGuarding);
            Assert.Greater(combat.TakeHit(20f, front, heavy: false), 0f, "no momento certo, o inimigo fica aberto");
            Assert.AreEqual(combat.Vitals.MaxHealth, combat.Vitals.Health);
            Assert.IsTrue(combat.CanCounter);
            yield return new WaitForSeconds(0.5f);
            Assert.AreEqual(0f, combat.TakeHit(20f, front, heavy: false));
            Assert.AreEqual(combat.Vitals.MaxHealth - 5f, combat.Vitals.Health, 0.01f, "segurar o escudo só reduz");
            Hold();
            yield return new WaitForSeconds(0.4f);

            float x = player.transform.position.x;
            Hold(Key.D);
            yield return null;
            yield return null;
            Hold(Key.D, Key.Space);
            yield return null;
            yield return null;
            Assert.IsTrue(combat.IsSafe);
            combat.TakeHit(50f, front, heavy: true);
            Assert.AreEqual(combat.Vitals.MaxHealth - 5f, combat.Vitals.Health, 0.01f, "durante a esquiva, nada acerta");
            yield return new WaitForSeconds(0.3f);
            Hold();
            Assert.Greater(player.transform.position.x - x, 1.2f);
        }

        IEnumerator EnterRuin()
        {
            player.Teleport(GameObject.Find("Ruin Stairs Inside").transform.position, Vector2.up);
            yield return new WaitForFixedUpdate();
            yield return null;
        }

        [UnityTest]
        public IEnumerator SequenciaDeTresGolpes()
        {
            yield return EnterCave();
            HoldItem("old_sword");
            var combat = player.GetComponent<HeroCombat>();
            for (int i = 0; i < 40; i++) yield return Tap(Key.J);
            yield return new WaitForSeconds(2f);
            Assert.IsFalse(combat.IsSwinging, "a sequência termina no terceiro golpe");
            Assert.IsTrue(player.CanAct);
        }

        [UnityTest]
        public IEnumerator EspecialSoComABarraCheia()
        {
            yield return EnterCave();
            HoldItem("old_sword");
            var combat = player.GetComponent<HeroCombat>();
            Assert.IsFalse(combat.UseSpecial());
            var slime = Enemy.Alive.First(e => e is Slime);
            yield return Approach(slime, 2f);
            combat.Special.Add(SpecialGauge.Max);
            yield return Tap(Key.R);
            Assert.IsTrue(combat.IsSwinging);
            Assert.IsTrue(combat.IsSafe, "durante o especial, nada acerta o herói");
            yield return new WaitForSeconds(2.6f);
            Assert.IsTrue(slime.IsDead, "a queda alcança em volta");
            Assert.IsFalse(combat.Special.IsFull);
            Assert.IsTrue(player.CanAct);
        }

        [UnityTest]
        public IEnumerator MagiaDardoOrbeECirculo()
        {
            yield return EnterRuin();
            HoldItem("old_staff");
            var combat = player.GetComponent<HeroCombat>();
            var troll = (Brute)Enemy.Alive.First(e => e is Brute b && !b.IsDisguised);
            float health = troll.Health;
            yield return Approach(troll, 4f);
            yield return Tap(Key.J);
            float limit = Time.time + 2f;
            while (troll.Health >= health && Time.time < limit) yield return null;
            Assert.Less(troll.Health, health, "o dardo deveria acertar");

            health = troll.Health;
            combat.Vitals.Restore();
            yield return new WaitForSeconds(0.4f);
            yield return Approach(troll, 4.5f);
            Hold(Key.J);
            yield return new WaitForSeconds(0.9f);
            Assert.IsTrue(player.GetComponent<HeroMagic>().IsCharging);
            Hold();
            limit = Time.time + 2.5f;
            while (troll.Health > health - 20f && Time.time < limit) yield return null;
            Assert.LessOrEqual(troll.Health, health - 20f, "a orbe carregada bate mais forte");

            health = troll.Health;
            combat.Vitals.Restore();
            yield return new WaitForSeconds(0.4f);
            yield return Approach(troll, 2.5f);
            yield return Tap(Key.Q);
            yield return new WaitForSeconds(1.3f);
            Assert.Less(troll.Health, health, "o círculo acerta quem está dentro");
        }

        [UnityTest]
        public IEnumerator CriaturasGrandesAtacam()
        {
            player.Growth.Load(15, 0, null);
            yield return EnterRuin();
            var combat = player.GetComponent<HeroCombat>();
            Assert.IsTrue(Enemy.Alive.OfType<Brute>().Any(b => b.IsDisguised), "o enraizado finge ser árvore");
            foreach (var kind in new[] { typeof(Brute), typeof(Werewolf), typeof(Ghost) })
            {
                var enemy = Enemy.Alive.First(e => e.GetType() == kind);
                combat.Vitals.Restore();
                yield return new WaitForSeconds(1f);
                yield return Approach(enemy, 1.6f);
                float limit = Time.time + 9f;
                while (combat.Vitals.Health >= combat.Vitals.MaxHealth && Time.time < limit) yield return null;
                Assert.Less(combat.Vitals.Health, combat.Vitals.MaxHealth, kind.Name + " deveria acertar quem fica parado");
            }
        }

        [UnityTest]
        public IEnumerator MinerioQuebraEDeixaItem()
        {
            yield return EnterCave();
            HoldItem("old_sword");
            var rock = ResourceNode.Standing.First(n => n.name == "minerio_cobre");
            var combat = player.GetComponent<HeroCombat>();
            for (int i = 0; i < 8 && ResourceNode.Standing.Contains(rock); i++)
            {
                combat.Vitals.Restore();
                player.Teleport((Vector2)rock.transform.position + Vector2.left, Vector2.right);
                yield return new WaitForFixedUpdate();
                yield return Tap(Key.J);
                yield return new WaitForSeconds(0.5f);
            }
            Assert.IsFalse(ResourceNode.Standing.Contains(rock));
            player.Teleport(rock.transform.position);
            yield return new WaitForSeconds(0.8f);
            var ore = Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "copper_ore");
            Assert.Greater(player.Inventory.Items.CountOf(ore), 0);
        }

        [UnityTest]
        public IEnumerator SemVidaAcordaEmCasa()
        {
            yield return EnterCave();
            var combat = player.GetComponent<HeroCombat>();
            var clock = UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock;
            int day = clock.Day;
            combat.TakeHit(500f, (Vector2)player.transform.position + Vector2.up, heavy: false);
            Assert.IsTrue(player.IsLocked);
            yield return WaitUntilFree();
            Assert.AreEqual(day + 1, clock.Day);
            Assert.Less(player.transform.position.x, 130f, "deveria acordar em casa");
            Assert.AreEqual(combat.Vitals.MaxHealth, combat.Vitals.Health);
        }

        [UnityTest]
        public IEnumerator CadaArmaTemGolpeEEspecial()
        {
            player.Growth.Load(15, 0, null);
            yield return EnterRuin();
            var combat = player.GetComponent<HeroCombat>();
            foreach (var id in new[] { "old_sword", "twin_daggers", "hunting_spear", "war_hammer", "yew_bow", "iron_crossbow", "throwing_knives" })
            {
                HoldItem(id);
                var troll = (Brute)Enemy.Alive.First(e => e is Brute b && !b.IsDisguised);
                foreach (bool special in new[] { false, true })
                {
                    combat.Vitals.Restore();
                    yield return Approach(troll, 1.5f);
                    // o troll pode empurrar o herói bem na hora
                    for (float wait = Time.time + 2f; !combat.IsFree && Time.time < wait;) yield return null;
                    float health = troll.Health;
                    if (special) combat.Special.Add(SpecialGauge.Max);
                    yield return Tap(special ? Key.R : Key.J);
                    Assert.IsTrue(combat.IsSwinging, id);
                    float limit = Time.time + 4f;
                    while ((combat.IsSwinging || troll.Health >= health) && Time.time < limit) yield return null;
                    Assert.Less(troll.Health, health, id + (special ? ": o especial deveria acertar" : ": o golpe deveria acertar"));
                    Assert.IsFalse(combat.IsSwinging, id);
                    if (!troll.IsDead) continue;
                    // passa o tempo dela, para a criatura se refazer
                    yield return EnterCave();
                    Comeback.Clear();
                    yield return new WaitForSeconds(1.2f);
                    yield return EnterRuin();
                    Assert.IsFalse(troll.IsDead, "passado o tempo, ela volta");
                }
            }
        }

        [UnityTest]
        public IEnumerator MusicaSegueLugarHoraECombate()
        {
            var director = UnityEngine.Object.FindFirstObjectByType<MusicDirector>();
            yield return SetHour(10f);
            yield return PlaceInVillage(42f, 38.6f);
            yield return null;
            Assert.AreEqual("vila", director.NowPlaying);
            var unease = director.GetComponent<Unease>();
            Assert.IsFalse(unease.TryHaunt(), "de dia, nada estranho na vila");
            yield return SetHour(21f);
            yield return null;
            Assert.AreEqual("noite", director.NowPlaying);
            yield return SetHour(23f);
            yield return null;
            Assert.AreEqual("Deep_1", director.NowPlaying, "de madrugada não há música");
            Assert.IsTrue(unease.TryHaunt());
            yield return SetHour(10f);
            yield return EnterCave();
            yield return null;
            Assert.AreEqual("caverna", director.NowPlaying);
            HoldItem("old_sword");
            var slime = Enemy.Alive.First(e => e is Slime);
            yield return Approach(slime, 0.9f);
            yield return Tap(Key.J);
            yield return new WaitForSeconds(0.6f);
            Assert.AreEqual("combate", director.NowPlaying);
        }

        [Test]
        public void TodoEfeitoTemArquivo()
        {
            var library = Resources.FindObjectsOfTypeAll<SoundLibrary>().First();
            foreach (Sfx id in Enum.GetValues(typeof(Sfx)))
                if (id != Sfx.None) Assert.IsNotEmpty(library.Of(id), id.ToString());
        }

        [UnityTest]
        public IEnumerator VencerDaExperienciaENivel()
        {
            yield return EnterCave();
            var combat = player.GetComponent<HeroCombat>();
            float weak = combat.Vitals.MaxHealth;
            Assert.AreEqual(1, player.Growth.Level);
            var slime = Enemy.Alive.First(e => e is Slime);
            slime.TakeHit(999f, Vector2.zero);
            Assert.Greater(player.Growth.Experience, 0, "vencer ensina");
            combat.Vitals.Hurt(20f);
            player.Growth.Gain(player.Growth.Needed);
            Assert.AreEqual(2, player.Growth.Level);
            Assert.Greater(combat.Vitals.MaxHealth, weak);
            Assert.AreEqual(combat.Vitals.MaxHealth, combat.Vitals.Health, "subir de nível recupera tudo");

            HoldItem("old_sword");
            float edge = combat.Edge;
            yield return Tap(Key.Tab);
            var hud = UnityEngine.Object.FindFirstObjectByType<Hud>();
            Press(hud, "tab-hero");
            Press(hud, "talent-FirmHand");
            Press(hud, "talent-learn");
            Assert.AreEqual(0, player.Growth.Points);
            Assert.Greater(combat.Edge, edge, "o talento deixa o golpe mais forte");
            yield return Tap(Key.Tab);
            Assert.IsTrue(player.CanAct);
        }

        [UnityTest]
        public IEnumerator PassarinhoFogeECapimSeMexe()
        {
            yield return SetHour(10f);
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var bird = UnityEngine.Object.FindObjectsByType<Skittish>(FindObjectsSortMode.None).First(b => b.name == "Bird" && b.transform.position.x < 60f);
            Vector2 nest = bird.transform.position;
            yield return Place(nest.x - 2.8f, MapHeight - nest.y);
            yield return new WaitForSeconds(0.3f);
            Assert.IsFalse(bird.IsAway, "de longe, só fica atento");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "vida_passarinho");
            yield return Place(nest.x - 1.2f, MapHeight - nest.y);
            yield return new WaitForSeconds(0.6f);
            Assert.IsTrue(bird.IsAway);
            Assert.Greater(Vector2.Distance(bird.transform.position, nest), 1f, "deveria ter voado");

            var undergrowth = UnityEngine.Object.FindFirstObjectByType<Undergrowth>();
            var grass = UnityEngine.Object.FindObjectsByType<SpriteLoop>(FindObjectsSortMode.None).First(l => l.name == "capim1" && l.transform.position.x is > 10f and < 40f && l.transform.position.y is > 8f and < 16f);
            yield return Place(grass.transform.position.x - 0.8f, MapHeight - grass.transform.position.y);
            Assert.AreEqual(0, undergrowth.Stirred, "parado, não mexe");
            Hold(Key.D);
            bool stirred = false;
            for (float limit = Time.time + 0.8f; Time.time < limit; stirred |= undergrowth.Stirred > 0) yield return null;
            Hold();
            Assert.IsTrue(stirred, "passar pelo capim deveria mexer nele");
        }

        [UnityTest]
        public IEnumerator CogumeloDaGrutaAcendeEMorcegoFoge()
        {
            yield return EnterCave();
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var combat = player.GetComponent<HeroCombat>();
            combat.Shelter(60f);
            var plant = UnityEngine.Object.FindObjectsByType<NearGlow>(FindObjectsSortMode.None).OrderByDescending(n => Vector2.Distance(n.transform.position, player.transform.position)).First();
            Assert.AreEqual(0f, plant.Level, 0.01f, "longe, dorme");
            player.Teleport((Vector2)plant.transform.position + Vector2.down * 0.9f, Vector2.up);
            yield return new WaitForSeconds(0.9f);
            Assert.Greater(plant.Level, 0.8f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "vida_cogumelo");
            foreach (var (name, x, y) in new[] { ("entrada", 548f, 640f), ("salao", 548f, 470f), ("poca", 900f, 460f), ("esquerda", 200f, 450f), ("fundo", 548f, 200f) })
            {
                player.Teleport(new Vector2(220f + x / 32f, (800f - y) / 32f), Vector2.down);
                yield return new WaitForSeconds(0.9f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "gruta_" + name);
            }
            var bat = UnityEngine.Object.FindObjectsByType<Skittish>(FindObjectsSortMode.None).First(b => b.name == "Bat" && b.transform.position.x < 260f && !b.IsAway);
            player.Teleport((Vector2)bat.transform.position + Vector2.down * 1.6f, Vector2.up);
            yield return new WaitForSeconds(0.4f);
            Assert.IsTrue(bat.IsAway);
        }

        [UnityTest]
        public IEnumerator VizinhosConversamEntreSi()
        {
            var talk = UnityEngine.Object.FindFirstObjectByType<Smalltalk>();
            yield return SetHour(13f);
            for (float limit = Time.time + 8f; talk.Count == 0 && Time.time < limit;) yield return null;
            Assert.Greater(talk.Count, 0, "no almoço, Garrick e Thorne sentam juntos");
            var garrick = GameObject.Find("Garrick").GetComponent<NpcController>();
            Assert.AreEqual("Thorne", garrick.Partner.name);
            for (float limit = Time.time + 14f; garrick.Partner != null && Time.time < limit;) yield return null;
            Assert.IsNull(garrick.Partner, "a prosa acaba");
        }

        [UnityTest]
        public IEnumerator ChegadaMostraOLugarUmaVezSo()
        {
            GameSettings.Scenes = true;
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var cinema = UnityEngine.Object.FindFirstObjectByType<Cinema>();
            yield return PlaceInVillage(42f, 52f);
            yield return null;
            Assert.IsTrue(cinema.IsPlaying);
            Assert.IsFalse(player.CanAct);
            yield return new WaitForSeconds(3f);
            var bar = cinema.GetComponent<UIDocument>().rootVisualElement.Q("scene-top");
            Assert.AreEqual(0f, bar.worldBound.yMin, 0.5f, "a faixa de cima deveria ter fechado");
            Assert.Greater(Camera.main.transform.position.y - player.transform.position.y, 5f, "a câmera mostra a praça");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "cena_vila");
            yield return Tap(Key.Space);
            yield return new WaitForSeconds(0.4f);
            Assert.IsFalse(cinema.IsPlaying, "qualquer tecla pula");
            Assert.IsTrue(player.CanAct);
            yield return Place(12f, 21f);
            yield return PlaceInVillage(42f, 52f);
            yield return null;
            Assert.IsFalse(cinema.IsPlaying, "só na primeira vez");
            foreach (var (name, hour, x, y) in new[] { ("manha", 8f, 42f, 42f), ("meio_dia", 12.5f, 42f, 42f), ("tarde", 17.2f, 42f, 42f), ("noite", 21f, 42f, 42f), ("campo", 8f, 70f, 42f) })
            {
                yield return SetHour(hour);
                yield return PlaceInVillage(x, y);
                yield return new WaitForSeconds(1.2f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "vida_" + name);
            }
        }

        /// <summary>Encosta no portão e espera a outra região abrir.</summary>
        IEnumerator Cross(string here, string to)
        {
            var gate = RegionGate.Between(here, to);
            Assert.IsNotNull(gate, $"falta o portão de {here} para {to}");
            Vector2 edge = gate.transform.position;
            player.Teleport(edge);
            for (float limit = Time.time + 20f; Time.time < limit;)
            {
                yield return null;
                if (player.CanAct && Vector2.Distance(player.transform.position, edge) > 3f) break;
            }
            Assert.IsTrue(player.CanAct && Vector2.Distance(player.transform.position, edge) > 3f, $"{here} para {to}: não chegou");
            // o caminho de volta tem de estar logo ali
            Assert.Less(Vector2.Distance(player.transform.position, RegionGate.Between(to, here).transform.position), 6f);
        }

        [UnityTest, Timeout(600000)]
        public IEnumerator RegioesSeAbremELevamDeVolta()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var map = UnityEngine.Object.FindFirstObjectByType<WorldMap>();
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            player.GetComponent<HeroCombat>().Shelter(9999f);
            yield return SetHour(9f);
            yield return null;
            Assert.IsTrue(map.Knows("vale"));
            Assert.IsFalse(map.Knows("bosque"));
            string here = "vale";
            var opened = new HashSet<string>();
            foreach (var to in new[] { "bosque", "mata", "vila", "colinas", "campo", "colinas", "vila", "serra", "vila" })
            {
                yield return Cross(here, to);
                here = to;
                Assert.IsTrue(map.Knows(to), to);
                Assert.AreEqual(to == "vila" ? null : to, loader.Loaded);
                if (to == "vila" || !opened.Add(to)) continue;
                Vector2 door = player.transform.position;
                Assert.Greater(Enemy.Alive.Count(e => e.transform.position.x > 500f), 5, to + ": deveria ter criaturas");
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, $"regiao_{to}_1");
                var chest = UnityEngine.Object.FindObjectsByType<TreasureChest>(FindObjectsSortMode.None).First(c => c.transform.position.x > 500f);
                player.Teleport((Vector2)chest.transform.position + Vector2.down * 0.8f, Vector2.up);
                yield return new WaitForSeconds(0.3f);
                int coins = player.Inventory.Wallet.Coins;
                yield return Tap(Key.E);
                Assert.Greater(player.Inventory.Wallet.Coins, coins, to + ": o baú deveria abrir");
                foreach (var (sign, i) in UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).Where(d => d.transform.position.x > 500f).OrderBy(d => d.name).Take(4).Select((d, i) => (d, i)).ToArray())
                {
                    player.Teleport((Vector2)sign.transform.position + Vector2.down * 1.6f, Vector2.up);
                    yield return new WaitForSeconds(0.5f);
                    if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, $"regiao_{to}_{i + 2}");
                }
                player.Teleport(door);
                yield return new WaitForSeconds(0.2f);
            }
            yield return Tap(Key.M);
            Assert.IsTrue(map.IsOpen);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "mapa_mundo");
            yield return Tap(Key.M);
            yield return null;
            Assert.IsTrue(player.CanAct);
        }

        /// <summary>O tronco oco, o vau, a árvore que vira ponte, a carvoaria e o posto de caça: tudo se usa, e o riacho barra o resto.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator BosqueVivoDoComecoAoFim()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            stageDirector = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            player.GetComponent<HeroCombat>().Shelter(99999f);
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            Vector2 At(float x, float y) => stageDirector.TryPoint(FormattableString.Invariant($"b:{x * 32f},{y * 32f}"), out var point) ? point : throw new ArgumentException();
            T Only<T>(string name) where T : MonoBehaviour => UnityEngine.Object.FindObjectsByType<T>(FindObjectsSortMode.None).First(x => x.name.Contains(name));
            float FromTop() => (At(0f, 0f).y - player.transform.position.y);
            float FromLeft() => player.transform.position.x - At(0f, 0f).x;
            IEnumerator Settle(string region)
            {
                for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
                Assert.AreEqual(region, loader.Loaded);
                yield return new WaitForSeconds(0.4f);
            }
            IEnumerator Picture(string name, float x, float y)
            {
                if (string.IsNullOrEmpty(folder)) yield break;
                player.Teleport(At(x, y), Vector2.down);
                yield return new WaitForSeconds(0.5f);
                yield return Shot(folder, "bosque_vivo_" + name);
            }
            yield return SetHour(10f);
            yield return Cross("vale", "bosque");
            foreach (var enemy in Enemy.Alive.Where(e => e.transform.position.x > 500f).ToArray()) enemy.gameObject.SetActive(false);

            // por dentro do tronco
            player.Teleport(At(96.1f, 9.6f), Vector2.down);
            yield return WalkUntil(Key.S, () => FromTop() > 14f);
            Assert.Greater(FromTop(), 14f, "o tronco oco deixa passar");
            // o riacho barra, e o vau deixa passar
            player.Teleport(At(66f, 31.6f), Vector2.down);
            yield return WalkUntil(Key.S, () => FromTop() > 35.5f);
            Assert.Less(FromTop(), 34f, "a água funda barra");
            player.Teleport(At(60f, 30.6f), Vector2.down);
            yield return WalkUntil(Key.S, () => FromTop() > 35.5f);
            Assert.Greater(FromTop(), 35f, "no vau dá pé");
            player.Teleport(At(91.5f, 35.6f), Vector2.down);
            yield return WalkUntil(Key.S, () => FromTop() > 41f);
            Assert.Greater(FromTop(), 40.8f, "a ponte leva à serraria");

            // a árvore vira ponte, e só pelo lado da Mata
            player.Teleport(At(42f, 21.7f), Vector2.right);
            yield return WalkUntil(Key.D, () => FromLeft() > 47f);
            Assert.Less(FromLeft(), 44.5f, "sem a árvore, não passa");
            yield return Picture("arvore_em_pe", 40.4f, 23f);
            var push = Only<MachineLever>("Leaning Tree Push");
            Assert.IsTrue(WayFinder.IsFree((Vector2)push.transform.position + Vector2.down * 0.5f), "dá para chegar na árvore");
            player.Teleport((Vector2)push.transform.position + Vector2.down * 0.5f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            yield return Tap(Key.E);
            Assert.IsTrue(player.Story.Has("Bosque:tronco"));
            Assert.IsNull(push.HintFor(player));
            yield return new WaitForSeconds(0.3f);
            player.Teleport(At(42f, 21.5f), Vector2.right);
            yield return WalkUntil(Key.D, () => FromLeft() > 47.2f);
            Assert.Greater(FromLeft(), 47f, "a árvore deitada é a ponte");
            yield return Picture("arvore_ponte", 44.6f, 21.6f);

            // o posto de caça mostra a mata e devolve o controle
            var post = Only<Lookout>("Hunting Post");
            Vector2 below = (Vector2)post.transform.position + Vector2.down * 0.6f;
            Assert.IsTrue(WayFinder.IsFree(below), "dá para chegar na escada");
            player.Teleport(below, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "bosque_vivo_posto");
            post.Interact(player);
            yield return new WaitForSeconds(1.6f);
            Assert.IsFalse(player.CanAct);
            Assert.Greater(Vector2.Distance(Camera.main.transform.position, player.transform.position), 12f, "o olhar vai longe");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "bosque_vivo_vista");
            for (float limit = Time.time + 30f; !player.CanAct && Time.time < limit;) yield return null;
            Assert.IsTrue(player.CanAct);
            yield return null;
            Assert.Less(Vector2.Distance(Camera.main.transform.position, player.transform.position), 8f, "a câmera voltou");

            // maçã do pomar
            var apple = UnityEngine.Object.FindObjectsByType<ResourceNode>(FindObjectsSortMode.None).First(n => n.name == "chao_maca");
            player.Teleport((Vector2)apple.transform.position + Vector2.down * 0.5f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            yield return Tap(Key.E);
            yield return new WaitForSeconds(0.6f);
            Assert.AreEqual(1, Owned("apple"));

            foreach (var (name, x, y) in new[] { ("tronco", 96f, 14f), ("vau", 60f, 35.4f), ("ponte", 91.5f, 41.6f), ("margem", 79f, 44.6f), ("roda", 109f, 41f), ("carvoaria", 43.4f, 54.4f), ("pomar", 60f, 21.4f), ("nascente", 40f, 16f), ("fogueira", 28f, 43.6f), ("cedro", 109f, 75f), ("colina", 86f, 69.6f), ("bonecas", 55f, 76f) }) yield return Picture(name, x, y);
            yield return SetHour(21f);
            yield return Picture("carvoaria_noite", 43.4f, 54.4f);
            yield return Picture("riacho_noite", 60f, 35.4f);
            yield return SetHour(10f);

            // a cabana por dentro, e de volta
            var door = PlaceDoor.Between("bosque", "carvoaria", "frente");
            player.Teleport((Vector2)door.transform.position + Vector2.down * 0.6f, Vector2.up);
            door.Interact(player);
            yield return Settle("carvoaria");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "bosque_vivo_cabana");
            foreach (var spot in UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).Where(d => d.name.StartsWith("carvoaria_")))
                Assert.IsTrue(WayFinder.IsFree((Vector2)spot.transform.position + Vector2.down * 0.55f), spot.name + ": dá para chegar perto");
            PlaceDoor.Between("carvoaria", "bosque", "frente").Interact(player);
            yield return Settle("bosque");
            Assert.IsTrue(player.CanAct);
            Assert.IsTrue(WayFinder.IsFree(player.transform.position), "sai em chão livre");
        }

        /// <summary>O que muda sem ninguém olhar, as velas que se apagam e quem fica na beira da tela.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator OsLugaresAssustam()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            player.GetComponent<HeroCombat>().Shelter(9999f);
            string here = "vale";
            foreach (var to in new[] { "bosque", "mata", "vila", "colinas", "campo", "colinas", "vila", "serra" })
            {
                yield return SetHour(9f);
                yield return Cross(here, to);
                here = to;
                if (to == "vila" || to == "colinas" && player.Story.Has("Visto:colinas")) continue;
                player.Story.Add("Visto:" + to);
                Vector2 door = player.transform.position;
                var spots = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).Where(d => d.name.StartsWith(to + "_")).OrderBy(d => d.name).ToArray();
                Assert.Greater(spots.Length, 8, to + ": cada região precisa de muitos lugares para olhar");
                foreach (var spot in spots)
                {
                    player.Teleport((Vector2)spot.transform.position + Vector2.down * 0.7f, Vector2.up);
                    yield return new WaitForSeconds(0.25f);
                    if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "lugar_" + spot.name);
                }
                if (to == "bosque") continue; // acolhedor: as cenas que mudam sozinhas moram nas outras regiões
                var change = UnityEngine.Object.FindObjectsByType<ChangesUnseen>(FindObjectsSortMode.None).OrderByDescending(c => Vector2.Distance(c.transform.position, door)).First();
                player.Teleport((Vector2)change.transform.position + Vector2.down * 1.5f, Vector2.up);
                yield return new WaitForSeconds(0.3f);
                player.Teleport(door);
                yield return new WaitForSeconds(5f);
                Assert.IsTrue(change.HasChanged, to);
                yield return SetHour(22f);
                player.Teleport((Vector2)change.transform.position + Vector2.down * 1.5f, Vector2.up);
                var lurker = UnityEngine.Object.FindFirstObjectByType<Lurker>();
                Assert.IsTrue(lurker.IsHere || lurker.Appear(), to + ": sem lugar para o vulto");
                yield return new WaitForSeconds(2.6f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "vulto_" + to);
                player.Teleport((Vector2)lurker.transform.position + Vector2.right * 2f);
                yield return new WaitForSeconds(0.8f);
                Assert.IsFalse(lurker.IsHere, "de perto, não há ninguém");
                foreach (var candles in UnityEngine.Object.FindObjectsByType<BlowsOut>(FindObjectsSortMode.None).Take(1))
                {
                    player.Teleport((Vector2)candles.transform.position + Vector2.down * 5.5f, Vector2.up);
                    yield return new WaitForSeconds(0.3f);
                    Assert.IsFalse(candles.IsOut);
                    if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "velas_" + to);
                    player.Teleport((Vector2)candles.transform.position + Vector2.down * 1f, Vector2.up);
                    yield return new WaitForSeconds(0.3f);
                    Assert.IsTrue(candles.IsOut);
                }
                player.Teleport(door);
                yield return new WaitForSeconds(0.2f);
            }
        }

        /// <summary>Lago Fundo: a água barra, o trapiche leva, o lodo só aparece com a água baixa, a taverna acende de noite e uma capa some.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator LagoFundoDaAVolta()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            player.GetComponent<HeroCombat>().Shelter(9999f);
            stageDirector = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            Vector2 At(float column, float row) => stageDirector.TryPoint(FormattableString.Invariant($"l:{column * 32f},{row * 32f}"), out var point) ? point : throw new ArgumentException();
            yield return SetHour(9f);
            yield return Cross("vale", "lago");
            Assert.AreEqual("lago", Places.RegionOf(UnityEngine.Object.FindFirstObjectByType<MusicDirector>().PlaceAt(player.transform.position)));

            foreach (var (column, row, what) in new[] { (45f, 49.8f, "trapiche da vila"), (81f, 45.4f, "trapiche do rancho"), (60f, 32f, "trapiche do mirante"), (60f, 19f, "mirante"), (89f, 45.4f, "terra do rancho") })
                Assert.IsTrue(WayFinder.IsFree(At(column, row)), what);
            foreach (var (column, row, what) in new[] { (55f, 40f, "lago"), (62f, 66f, "lago, ao sul"), (45f, 53f, "ao lado do trapiche"), (58f, 49f, "caminho de lodo, com a água alta") })
                Assert.IsFalse(WayFinder.IsFree(At(column, row)), what);
            var shoal = GameObject.Find("Shoal").GetComponent<SpriteRenderer>();
            Assert.IsFalse(shoal.enabled && shoal.gameObject.activeInHierarchy && shoal.color.a > 0f, "o lodo começa escondido");

            var spots = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).Where(d => d.name.StartsWith("lago_")).OrderBy(d => d.name).ToArray();
            Assert.Greater(spots.Length, 20);
            foreach (var spot in spots)
            {
                bool reachable = Enumerable.Range(0, 48).Any(i => WayFinder.IsFree((Vector2)spot.transform.position + new Vector2(Mathf.Cos(i * Mathf.PI / 8f), Mathf.Sin(i * Mathf.PI / 8f)) * (0.4f + i / 16 * 0.35f)));
                Assert.IsTrue(reachable, spot.name + ": ninguém chega perto");
                if (string.IsNullOrEmpty(folder)) continue;
                player.Teleport((Vector2)spot.transform.position + Vector2.down * 0.7f, Vector2.up);
                yield return new WaitForSeconds(0.25f);
                yield return Shot(folder, "lugar_" + spot.name);
            }

            // a capa que falta
            var coats = UnityEngine.Object.FindObjectsByType<ChangesUnseen>(FindObjectsSortMode.None).First(c => Vector2.Distance(c.transform.position, At(33.8f, 50.4f)) < 4f);
            player.Teleport((Vector2)coats.transform.position + Vector2.down * 1.5f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            player.Teleport(At(60f, 19f)); // a volta pelos lugares já pode ter bastado: quem viu e se afastou, perdeu uma
            yield return new WaitForSeconds(5f);
            Assert.IsTrue(coats.HasChanged);

            // a taverna
            var tavern = GameObject.Find("Tavern Glow").GetComponent<NightGlow>();
            Assert.IsFalse(tavern.IsLit, "de dia, apagada");
            yield return SetHour(22f);
            player.Teleport((Vector2)tavern.transform.position + new Vector2(1.5f, -1.8f), Vector2.up);
            yield return new WaitForSeconds(0.6f);
            Assert.IsTrue(tavern.IsLit, "de noite, acesa");
            if (!string.IsNullOrEmpty(folder))
            {
                yield return Shot(folder, "noite_taverna");
                foreach (var (column, row, name) in new[] { (17f, 31f, "igreja"), (47f, 82f, "estatua"), (45f, 49.8f, "cais"), (97f, 42f, "rancho"), (80f, 70f, "farol"), (62f, 82.6f, "barcos") })
                {
                    player.Teleport(At(column, row), Vector2.up);
                    yield return new WaitForSeconds(0.4f);
                    yield return Shot(folder, "noite_" + name);
                }
            }

            // a água baixa: da vila ao rancho pela ilhota
            player.Story.Add("Porto:agua_baixa");
            yield return new WaitForSeconds(0.3f);
            foreach (var (column, row) in new[] { (52.4f, 50.2f), (58f, 49f), (62f, 47.4f), (66f, 47.6f), (71f, 46.5f), (76f, 45.8f) }) Assert.IsTrue(WayFinder.IsFree(At(column, row)), $"lodo em {column}, {row}");
            Assert.IsTrue(shoal.enabled && shoal.gameObject.activeInHierarchy);
            yield return SetHour(9f);
            player.Teleport(At(58f, 49f), Vector2.up);
            yield return new WaitForSeconds(0.3f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "agua_baixa");
            yield return Cross("lago", "vale");
        }

        /// <summary>O vilarejo escurece a cada capítulo, fora da vista, as regiões não mudam, e no fim tudo volta mais vivo.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator OVilarejoEscureceAosPoucos()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            GameSession.StartNew("Teste", story: true);
            yield return LoadValley();
            stageDirector = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            // só o clima: nenhuma cena entra no meio
            UnityEngine.Object.FindFirstObjectByType<QuestLog>().enabled = false;
            var mood = UnityEngine.Object.FindFirstObjectByType<VillageMood>();
            var music = UnityEngine.Object.FindFirstObjectByType<MusicDirector>();
            yield return SetHour(11f);
            IEnumerator Away()
            {
                player.Teleport(InScene("m:2283,1560"));
                yield return new WaitForSeconds(0.7f);
                Assert.AreEqual(0f, mood.Shown, "a região tem a própria cor");
                player.Teleport(InScene("a:42,44"), Vector2.up);
                yield return new WaitForSeconds(0.8f);
            }
            yield return Away();
            Assert.AreEqual(0f, mood.Shown, "começa com toda a cor");
            Assert.AreEqual(0, mood.DeadPlants);
            Assert.AreEqual(0, mood.BrokenLights);
            Assert.Greater(mood.Plants, 300);
            string daySong = music.NowPlaying;
            float before = 0f;
            int dead = 0, broken = 0;
            for (int chapter = 1; chapter <= 10; chapter++)
            {
                if (chapter > 1) player.Story.Add("Capitulo:" + chapter);
                yield return null;
                Assert.GreaterOrEqual(mood.Gloom, before, "capítulo " + chapter);
                Assert.Less(mood.Gloom - before, 0.35f, "aos poucos");
                before = mood.Gloom;
                yield return Away();
                Assert.GreaterOrEqual(mood.DeadPlants, dead);
                Assert.GreaterOrEqual(mood.BrokenLights, broken);
                Assert.Less(mood.DeadPlants - dead, mood.Plants * 0.4f, "nunca tudo de uma vez");
                (dead, broken) = (mood.DeadPlants, mood.BrokenLights);
                if (chapter == 5) Assert.AreEqual(daySong, music.NowPlaying, "até o 5, a música do dia");
                if (chapter == 6) Assert.AreNotEqual(daySong, music.NowPlaying, "do 6 em diante, o dia soa como noite");
                if (string.IsNullOrEmpty(folder) || chapter is not (1 or 4 or 6 or 8 or 10)) continue;
                yield return Shot(folder, $"vila_dia_{chapter:00}");
                if (chapter is not (1 or 6 or 10)) continue;
                yield return SetHour(21.5f);
                yield return new WaitForSeconds(0.4f);
                yield return Shot(folder, $"vila_noite_{chapter:00}");
                yield return SetHour(11f);
            }
            Assert.AreEqual(1f, mood.Gloom);
            Assert.Greater(dead, mood.Plants * 0.7f, "no fundo, quase tudo secou");
            Assert.Greater(broken, 5);
            player.Story.Add(VillageMood.Healed);
            yield return new WaitForSeconds(0.5f);
            Assert.Greater(mood.Shown, 0.9f, "no mesmo lugar, volta devagar");
            yield return Away();
            Assert.AreEqual(-1f, mood.Shown, 0.01f, "no fim, mais viva do que era");
            Assert.AreEqual(0, mood.DeadPlants, "tudo rebrotou");
            Assert.AreEqual(0, mood.BrokenLights);
            Assert.AreEqual(daySong, music.NowPlaying);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "vila_curada");
        }

        [UnityTest]
        public IEnumerator NaHistoriaAEstradaDoLagoTemCerca()
        {
            GameSession.StartNew("Teste", story: true);
            yield return LoadValley();
            Vector2 fence = new(1107f / 32f, (1088f - 819f) / 32f + 0.1f);
            Assert.IsFalse(WayFinder.IsFree(fence), "a cerca fecha o desvio");
            player.Story.Add("Abre:lago");
            yield return new WaitForSeconds(0.2f);
            Assert.IsTrue(WayFinder.IsFree(fence), "aberta pela história");
            yield return Cross("vale", "lago");
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator SalvarEmUmaRegiaoVoltaParaEla()
        {
            player.GetComponent<HeroCombat>().Shelter(9999f);
            yield return Cross("vale", "bosque");
            var node = ResourceNode.Standing.First(n => n.transform.position.x > 500f);
            string id = node.Id;
            for (int i = 0; i < 12 && !node.IsBroken; i++) node.Strike(2);
            Vector2 place = player.transform.position;
            var saved = UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture();
            Assert.AreEqual("bosque", saved.place);
            GameSession.Continue(saved);
            yield return LoadValley();
            for (float limit = Time.time + 20f; !player.CanAct && Time.time < limit;) yield return null;
            Assert.IsTrue(player.CanAct);
            Assert.AreEqual("bosque", UnityEngine.Object.FindFirstObjectByType<RegionLoader>().Loaded);
            Assert.Less(Vector2.Distance(place, player.transform.position), 0.5f);
            Assert.IsFalse(ResourceNode.Standing.Any(n => n.Id == id), "o veio quebrado continua quebrado");
            // quem desmaia acorda em casa, e a região fica para trás
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position);
            yield return new WaitForSeconds(1.5f);
            Assert.IsNull(UnityEngine.Object.FindFirstObjectByType<RegionLoader>().Loaded);
        }

        [UnityTest]
        public IEnumerator NaHistoriaAsRegioesEsperam()
        {
            GameSession.StartNew("Teste", story: true);
            yield return LoadValley();
            player.Teleport(RegionGate.Between("vale", "bosque").transform.position);
            yield return new WaitForSeconds(0.8f);
            Assert.IsTrue(player.CanAct);
            Assert.IsNull(UnityEngine.Object.FindFirstObjectByType<RegionLoader>().Loaded);
        }

        /// <summary>Só magia, arco e besta gastam.</summary>
        [Test]
        public void SoArcoEBestaGastamEnergia()
        {
            foreach (var weapon in Resources.FindObjectsOfTypeAll<ItemData>().Where(i => i.Kind == ItemKind.Weapon))
                if (weapon.Style is WeaponStyle.Bow or WeaponStyle.Crossbow) Assert.That(weapon.EnergyCost, Is.InRange(1f, 6f), weapon.DisplayName);
                else Assert.AreEqual(0f, weapon.EnergyCost, weapon.DisplayName);
        }

        /// <summary>Joga uma cena do começo ao fim, adiantando as falas.</summary>
        IEnumerator Watch(SceneDirector director, string folder, string name, params string[] picture)
        {
            string last = null;
            for (float limit = Time.time + 150f; director.IsPlaying && Time.time < limit;)
            {
                if (director.IsAsking)
                {
                    if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, name + "_escolha");
                    yield return Tap(Key.Digit2);
                }
                else if (director.Line.Length > 0 && director.Line != last)
                {
                    last = director.Line;
                    int index = Array.FindIndex(picture, p => last.Contains(p));
                    if (index >= 0 && !string.IsNullOrEmpty(folder))
                    {
                        yield return new WaitForSeconds(1.6f);
                        yield return Shot(folder, $"{name}_{index}");
                    }
                }
                else if (director.Line.Length > 0) yield return Tap(Key.E);
                else yield return null;
            }
            Assert.IsFalse(director.IsPlaying, name + " não terminou");
        }

        [UnityTest, Timeout(400000)]
        public IEnumerator ChegadaEPrimeiraNoiteContamHistoria()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            GameSettings.Scenes = true;
            GameSession.StartNew("Ana", "woman", story: true);
            GameSession.IsBrandNew = true;
            yield return LoadValley();
            yield return null;
            yield return null;
            var director = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            Assert.IsTrue(director.IsPlaying);
            Assert.IsFalse(player.CanAct);
            yield return Watch(director, folder, "chegada", "Tem a das pedras", "ela tinha telhado", "alguém na janela", "duas camas");
            Assert.AreEqual("cuidado", director.AnswerTo("lencois"), "o jogo lembra a resposta");
            Assert.IsTrue(player.CanAct);
            var home = new Rect(100f, 25f, 13f, 9f);
            Assert.IsTrue(home.Contains(player.transform.position) || player.transform.position.x is > 100f and < 113f, "termina dentro de casa");
            Assert.IsFalse(GameObject.Find("Lina").GetComponent<NpcController>().IsPuppet, "a Lina volta à rotina");

            var chair = GameObject.Find("cadeira").transform;
            Vector3 before = chair.position;
            yield return PlaceInRoom(80f, 150f);
            UnityEngine.Object.FindFirstObjectByType<Bed>().Interact(player);
            Assert.IsTrue(director.IsPlaying);
            yield return Watch(director, folder, "noite", "não te acordar", "Volta pra cama");
            Assert.Greater(Vector3.Distance(before, chair.position), 3f, "a cadeira mudou de lugar, e ninguém comenta");
            for (float limit = Time.time + 8f; !player.CanAct && Time.time < limit;) yield return null;
            Assert.AreEqual(2, UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock.Day);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "noite_manha");
        }

        /// <summary>A primeira vez no vilarejo, na história: gente que se aproxima, retratos e uma pergunta que faz todos se calarem.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator ChegadaAoVilarejoApresentaAsPessoas()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            GameSession.StartNew("Ana", "woman", story: true);
            yield return LoadValley();
            GameSettings.Scenes = true;
            yield return SetHour(10f);
            yield return null;
            var director = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            var lina = GameObject.Find("Lina").transform;
            Vector2 home = lina.position;
            player.Teleport(GameObject.Find("Village Arrival").transform.position, Vector2.up);
            for (float limit = Time.time + 5f; !director.IsPlaying && Time.time < limit;) yield return null;
            Assert.IsTrue(director.IsPlaying, "a primeira vez no vilarejo é uma cena");
            yield return Watch(director, folder, "vilarejo", "Um monte de gente", "Eles tão olhando", "Vem mais pra cá", "Tenho de tudo", "Amanhã eu busco", "Sei com QUATRO", "filhos de quem", "Vocês voltaram", "tem SAPO");
            Assert.IsTrue(player.CanAct, "o controle volta para o jogador");
            Assert.AreEqual("calado", director.AnswerTo("de_quem"));
            Assert.Less(Vector2.Distance(home, lina.position), 6f, "a Lina volta para casa, onde passeia");
            foreach (var name in new[] { "Dalva", "Cecilia", "Garrick", "Miguel", "Clara", "Ambrose" }) Assert.IsFalse(GameObject.Find(name).GetComponent<NpcController>().IsPuppet, name);
            // cada um volta a pé para a própria vida
            yield return new WaitForSeconds(16f);
            var garrick = GameObject.Find("Garrick").transform;
            Assert.Greater(garrick.position.x, 50f, "o Garrick volta para a ferraria");
            player.Teleport((Vector2)player.transform.position + Vector2.down * 1f);
            yield return null;
            Assert.IsFalse(director.IsPlaying, "a cena acontece uma vez só");
        }

        // ---------------------------------------------------------------- missões
        QuestLog quests;
        SceneDirector stageDirector;

        IEnumerator BeginStory()
        {
            GameSession.StartNew("Ana", "woman", story: true);
            yield return LoadValley();
            quests = UnityEngine.Object.FindFirstObjectByType<QuestLog>();
            stageDirector = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            yield return SetHour(10f);
            yield return null;
        }

        string GoalNow(string quest) => quests.GoalOf(quests.Book.Quests.First(q => q.Id == quest));

        /// <summary>Fala, bate ou examina, e passa a cena ou o texto até o fim.</summary>
        IEnumerator Use(string name, string shot = null, string line = null)
        {
            var trigger = GameObject.Find(name).GetComponent<DialogueTrigger>();
            player.Teleport((Vector2)trigger.transform.position + Vector2.down * 0.8f, Vector2.up);
            yield return null;
            trigger.Interact(player);
            yield return Finish(shot, line);
        }

        IEnumerator Finish(string shot = null, string line = null)
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            if (shot != null && !string.IsNullOrEmpty(folder))
            {
                for (float limit = Time.time + 40f; stageDirector.IsPlaying && !stageDirector.Line.Contains(line) && Time.time < limit;) yield return Tap(stageDirector.IsAsking ? Key.Digit1 : Key.E);
                Assert.IsTrue(stageDirector.IsPlaying, "a fala não apareceu: " + line);
                yield return new WaitForSeconds(1.2f);
                yield return Shot(folder, shot);
            }
            // cena: só espera. Apertar E no fim dela puxaria conversa de novo, e a da Cecília abre a loja
            if (stageDirector.IsPlaying) yield return Tap(Key.Escape);
            var choices = stageDirector.GetComponent<UIDocument>().rootVisualElement.Q("choices");
            var title = stageDirector.GetComponent<UIDocument>().rootVisualElement.Q("scene-title");
            bool sawTitle = false;
            for (float limit = Time.time + 20f; stageDirector.IsPlaying && Time.time < limit;)
            {
                if (!sawTitle && title.ClassListContains("showing") && !string.IsNullOrEmpty(folder))
                {
                    sawTitle = true;
                    yield return new WaitForSeconds(1.2f);
                    yield return Shot(folder, "titulo");
                }
                // pular a cena não pula a decisão: responde a primeira e segue pulando
                if (choices.resolvedStyle.display == DisplayStyle.Flex)
                {
                    yield return Tap(Key.Digit1);
                    yield return Tap(Key.Escape);
                }
                yield return null;
            }
            yield return null;
            for (int i = 0; i < 4; i++) yield return null;
            if (stageDirector.IsPlaying) yield break; // outra cena emendou nesta
            for (float limit = Time.time + 12f; !player.CanAct && Time.time < limit;) yield return Tap(Key.E);
            Assert.IsTrue(player.CanAct, "o controle deveria voltar");
        }

        IEnumerator SleepAtHome()
        {
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            int day = time.Clock.Day;
            GameObject.Find("Hero Bed").GetComponent<Bed>().Interact(player);
            for (float limit = Time.time + 12f; (time.Clock.Day == day || !player.CanAct) && Time.time < limit;) yield return null;
            Assert.AreEqual(day + 1, time.Clock.Day);
            yield return null;
        }

        int Owned(string item)
        {
            var bag = player.Inventory.Items;
            return Enumerable.Range(0, bag.Capacity).Where(i => !bag[i].IsEmpty && bag[i].Item.Id == item).Sum(i => bag[i].Count);
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator PrimeirasMissoesDoComecoAoFim()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            bool shots = !string.IsNullOrEmpty(folder);
            yield return BeginStory();

            // 1. A casa do pai
            StringAssert.Contains("foto", GoalNow("casa"));
            Assert.IsNull(GoalNow("terra"), "a horta é assunto para amanhã");
            yield return Use("barril_pai");
            Assert.AreEqual(0, Owned("watering_can"), "no primeiro dia, é só um barril");
            yield return Use("foto");
            StringAssert.Contains("Descansar", GoalNow("casa"));
            yield return SleepAtHome();
            Assert.IsNull(GoalNow("casa"), "acabou");
            var shown = UnityEngine.Object.FindFirstObjectByType<Hud>().GetComponent<UIDocument>().rootVisualElement.Q<Label>("goal");
            for (float limit = Time.time + 3f; Time.time < limit;)
            {
                Assert.IsFalse(shown.ClassListContains("showing") && shown.text.Contains("Descansar"), "o objetivo cumprido não pode voltar à tela");
                yield return null;
            }
            yield return SetHour(10f);

            // 3. Terra boa, em paralelo com o vilarejo
            StringAssert.Contains("regar", GoalNow("terra"));
            yield return Use("barril_pai", "missao_barril", "no fundo");
            Assert.AreEqual(1, Owned("watering_can"));
            StringAssert.Contains("Plantar", GoalNow("terra"));
            if (shots)
            {
                yield return new WaitForSeconds(1.5f);
                yield return Shot(folder, "missao_objetivo");
            }
            yield return Use("barril_pai");
            Assert.AreEqual(1, Owned("watering_can"), "só um regador");

            // 2. Boas-vindas
            StringAssert.Contains("vilarejo", GoalNow("boas_vindas"));
            player.Teleport(GameObject.Find("Village Arrival").transform.position, Vector2.up);
            yield return new WaitForSeconds(0.6f);
            StringAssert.Contains("Cecília", GoalNow("boas_vindas"));
            yield return Use("porta_chale");
            Assert.IsFalse(player.Story.Has("Cena:pao_bento"), "sem pão, a porta é só uma porta");
            yield return Use("Cecilia", "missao_cecilia", "número de porta");
            Assert.AreEqual(3, Owned("bread"));
            StringAssert.Contains("(0/3)", GoalNow("boas_vindas"));
            yield return Use("porta_clinica", "missao_clinica", "não precisa gritar");
            yield return Use("porta_chale", "missao_chale", "o galo cantou");
            StringAssert.Contains("(2/3)", GoalNow("boas_vindas"));
            yield return Use("porta_chale2", "missao_chale2", "passei pano");
            Assert.AreEqual(0, Owned("bread"));
            int coins = player.Inventory.Wallet.Coins;
            yield return Use("Cecilia", "missao_cecilia_fim", "perdi");
            Assert.AreEqual(coins + 30, player.Inventory.Wallet.Coins);
            Assert.AreEqual(3, Owned("tomato_seeds"));
            Assert.IsNull(GoalNow("boas_vindas"));

            // 4. Goteira: o Thorne só vem no dia seguinte
            var outside = GameObject.Find("House Outside Arrival").transform.position;
            player.Teleport(outside, Vector2.down);
            yield return new WaitForSeconds(0.5f);
            Assert.IsFalse(stageDirector.IsPlaying);
            yield return SleepAtHome();
            yield return SetHour(9f);
            Vector2 workshop = GameObject.Find("Thorne").transform.position;
            player.Teleport(outside, Vector2.down);
            for (float limit = Time.time + 4f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
            Assert.IsTrue(stageDirector.IsPlaying, "o Thorne vem até a casa");
            yield return Finish("missao_thorne", "contar o de hoje");
            Assert.Greater(GameObject.Find("Thorne").transform.position.y, 100f, "ele volta para o vilarejo");
            StringAssert.Contains("(0/6)", GoalNow("goteira"));

            var ground = ResourceNode.All.Where(n => n.HintFor(player) == "Pegar").ToArray();
            Assert.GreaterOrEqual(ground.Length, 15);
            var stuck = ground.Where(p => Physics2D.OverlapCircleAll(p.Position, 0.2f).Any(c => !c.isTrigger && c.GetComponentInParent<Rigidbody2D>() == null)).Select(p => p.Id).ToArray();
            Assert.IsEmpty(stuck, "dentro de alguma coisa: " + string.Join(", ", stuck));
            foreach (var piece in ground)
            {
                if (shots && piece == ground[0])
                {
                    player.Teleport(piece.Position + Vector2.down * 0.6f, Vector2.up);
                    yield return new WaitForSeconds(0.5f);
                    yield return Shot(folder, "missao_galho");
                }
                if (Owned("wood") >= 6 && Owned("stone") >= 6) break;
                piece.Interact(player);
                Assert.IsNull(piece.HintFor(player), "já foi apanhado");
            }
            foreach (var piece in ground) if (piece.HintFor(player) != null) piece.Interact(player);
            Assert.GreaterOrEqual(Owned("wood"), 6);
            Assert.GreaterOrEqual(Owned("stone"), 6);
            yield return null;
            StringAssert.Contains("(6/6)", GoalNow("goteira"));
            int wood = Owned("wood");
            yield return Use("Thorne", "missao_material", "palito");
            Assert.AreEqual(wood - 6, Owned("wood"));

            // salvar e carregar no meio não perde nada
            var saved = UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture();
            CollectionAssert.Contains(saved.story, "Cena:telhado_pago");

            yield return Use("bau_pai");
            Assert.AreEqual(0, Owned("old_sword"), "o baú está trancado");
            yield return SleepAtHome();
            yield return SetHour(9f);
            player.Teleport(outside, Vector2.down);
            for (float limit = Time.time + 4f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
            yield return Finish("missao_chave", "De porta não é");
            StringAssert.Contains("baú", GoalNow("goteira"));
            if (shots)
            {
                yield return Tap(Key.Tab);
                Press(UnityEngine.Object.FindFirstObjectByType<Hud>(), "tab-diary");
                yield return new WaitForSeconds(0.3f);
                yield return Shot(folder, "missao_diario");
                yield return Tap(Key.Tab);
            }
            yield return Use("bau_pai", "missao_bau", "riscou um dos rostos");
            Assert.AreEqual(1, Owned("old_sword"));
            Assert.AreEqual(1, Owned("wooden_shield"));
            Assert.AreEqual(string.Empty, stageDirector.Picture);
            Assert.IsNull(GoalNow("goteira"));
            yield return Use("bau_pai");
            Assert.AreEqual(1, Owned("old_sword"), "o baú só dá uma vez");
        }

        /// <summary>Espera a próxima cena e passa por ela.</summary>
        IEnumerator Scene(string why, string shot = null, string line = null)
        {
            for (float limit = Time.time + 6f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
            Assert.IsTrue(stageDirector.IsPlaying, why);
            yield return Finish(shot, line);
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator CenasAbremAsMissoesEAHorta()
        {
            yield return BeginStory();
            yield return Use("foto", "cena_foto", "rir com dente");
            Assert.IsTrue(player.Story.Has("FatherPhoto"));
            yield return SleepAtHome();
            yield return SetHour(9f);
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Scene("a manhã começa com a Lina no portão", "cena_manha", "HORTA");
            player.Story.Add("Plantou");
            yield return Scene("a primeira semente", "cena_semente", "sentar aqui");
            player.Story.Add("Colheu");
            yield return Scene("a primeira colheita", "cena_colheita", "Já foi");
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator DepoisDaPonteDoComecoAoFim()
        {
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:goteira", "Cena:chave", "Cena:bau" }) player.Story.Add(mark);
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return SleepAtHome();
            yield return SetHour(9f);
            Assert.IsNull(GoalNow("ponte"));
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Scene("o Rowan vem até a casa", "ponte_rowan", "Eu tenho juízo");
            StringAssert.Contains("Garrick", GoalNow("ponte"));
            Assert.Greater(GameObject.Find("Rowan").transform.position.y, 100f, "ele volta para o vilarejo");

            yield return SetHour(9f);
            yield return Use("Garrick", "ponte_garrick", "quebrar pedra");
            StringAssert.Contains("gruta", GoalNow("ponte"));
            stageDirector.TryPoint("a:36,15.5", out var bridge);
            player.Teleport(bridge, Vector2.up);
            yield return Scene("a Lina veio atrás", "ponte_lina", "Isso aqui é uma ponte");
            stageDirector.TryPoint("a:36,8.2", out var across);
            Assert.Less(Vector2.Distance(across, player.transform.position), 1.5f, "a cena termina do outro lado");
            Assert.IsNotNull(stageDirector.AnswerTo("lina_ponte"));

            stageDirector.TryPoint("g:544,690", out var entrance);
            player.Teleport(entrance, Vector2.up);
            yield return Scene("a gruta se apresenta", "ponte_gruta", "deve ser a gosma");
            StringAssert.Contains("(0/4)", GoalNow("ponte"));
            stageDirector.TryPoint("g:540,470", out var hall);
            player.Teleport(hall, Vector2.up);
            yield return Scene("a cantiga", "ponte_cantiga", "ficar quieta");
            var horse = GameObject.Find("cavalinho");
            yield return Use("cavalinho", "ponte_cavalinho", "Alguém raspou");
            Assert.AreEqual(1, Owned("wooden_horse"));
            Assert.IsFalse(horse.activeSelf, "ninguém pega o mesmo cavalinho duas vezes");

            StringAssert.Contains("Levar", GoalNow("ponte"));
            UnityEngine.Object.FindFirstObjectByType<SaveManager>().Deliver("copper_ore", 5);
            int coins = player.Inventory.Wallet.Coins;
            yield return Use("Garrick", "ponte_roda", "Criança perde tudo");
            Assert.AreEqual(1, Owned("copper_ore"));
            Assert.AreEqual(coins + 40, player.Inventory.Wallet.Coins);
            Assert.IsNull(GoalNow("ponte"));
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator ONomeNoBrinquedoDoComecoAoFim()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:goteira", "Cena:chave", "Cena:bau", "Cena:roda", "Cena:roda_garrick", "Cena:ponte", "Cena:gruta_dentro", "Cena:cantiga", "Cena:brinquedo", "Cavalinho", "Cena:roda_pronta" }) player.Story.Add(mark);
            UnityEngine.Object.FindFirstObjectByType<SaveManager>().Deliver("wooden_horse", 1);
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return SleepAtHome();
            stageDirector.TryPoint("c:80,180", out var bed);
            player.Teleport(bed, Vector2.right);
            yield return Scene("a Lina brinca com o cavalinho", "nome_lina", "Olha a cor dele");
            StringAssert.Contains("(0/3)", GoalNow("nome"));

            yield return SetHour(10f);
            yield return Use("Ambrose", "nome_ambrose", "Não preciso olhar");
            yield return Use("Dalva", "nome_dalva", "Era do seu pai");
            yield return Use("Sebastiao", "nome_sebastiao", "Quem o quê");
            StringAssert.Contains("Escrever", GoalNow("nome"));
            yield return Tap(Key.Tab);
            var hud = UnityEngine.Object.FindFirstObjectByType<Hud>();
            Press(hud, "tab-diary");
            yield return new WaitForSeconds(0.3f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "nome_diario");
            Press(hud, "believe-2");
            yield return null;
            Assert.IsTrue(player.Story.Has("Escolha:acredita=sebastiao"));
            Assert.IsNull(hud.GetComponent<UIDocument>().rootVisualElement.Q("believe-1"), "respondeu uma vez só");
            yield return Tap(Key.Tab);
            StringAssert.Contains("Lina", GoalNow("nome"));
            yield return Use("Lina", "nome_fim", "Pra onde ele vai");
            Assert.AreEqual("dalva", stageDirector.AnswerTo("cavalinho"));
            Assert.AreEqual(0, Owned("wooden_horse"));
            Assert.IsNull(GoalNow("nome"));
        }

        [UnityTest, Timeout(400000)]
        public IEnumerator FebreBoatosEACasaNaMata()
        {
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:goteira", "Cena:chave", "Cena:bau", "Cena:roda", "Cena:roda_garrick", "Cena:ponte", "Cena:brinquedo", "Cavalinho", "Cena:roda_pronta", "Cena:nome_comeco", "Acredita", "Cena:nome_fim", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim" }) player.Story.Add(mark);
            player.GetComponent<HeroCombat>().Shelter(9999f);
            var miguel = GameObject.Find("Miguel");
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return SleepAtHome();
            yield return SetHour(9f);
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Scene("a Clara vem correndo", "febre_clara", "nunca não pula");
            Assert.IsFalse(miguel.activeSelf, "doente, ele não está na praça");
            StringAssert.Contains("clínica", GoalNow("febre"));
            yield return Use("porta_clinica", "febre_clinica", "Só uma pessoa planta");

            stageDirector.TryPoint("a:5,35.4", out var exit);
            Assert.IsFalse(player.Story.Has("Abre:mata"));
            yield return SetHour(10f);
            yield return Use("Edith", "febre_edith", "neblina chama");
            yield return Use("Thorne", "febre_thorne", "E tá boa");
            yield return Use("Cecilia", "febre_cecilia", "só tem tomate");
            player.Teleport(exit, Vector2.left);
            yield return Scene("o Otávio espera na saída", "febre_otavio", "Parou no quarenta");
            Assert.IsTrue(player.Story.Has("Abre:mata"));

            player.Teleport(RegionGate.Between("vila", "mata").transform.position);
            for (float limit = Time.time + 20f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
            yield return Scene("a mata está quieta", "mata_entrada", "Ficou quieto");
            Assert.IsFalse(Enemy.Alive.Any(e => { stageDirector.TryPoint("m:2283,1560", out var path); return Vector2.Distance(e.transform.position, path) < 5f; }), "na primeira visita, a trilha está livre");
            yield return SetHour(10f);
            stageDirector.TryPoint("m:1760,1000", out var yard);
            player.Teleport(yard, Vector2.up);
            yield return Scene("o encontro com a Morgana", "mata_encontro", "O que conta alto");
            Assert.AreEqual("cerca", stageDirector.AnswerTo("preco"));
            StringAssert.Contains("galhos (0/4)", GoalNow("casa_mata"));
            foreach (var piece in ResourceNode.All.Where(n => n.Id.StartsWith("wood") && n.Position.x > 500f).ToArray()) piece.Interact(player);
            Assert.GreaterOrEqual(Owned("wood"), 4);
            yield return Use("Morgana", "mata_preco", "melhor do que era");
            Assert.AreEqual(1, Owned("frost_flower"));
            StringAssert.Contains("Marina", GoalNow("casa_mata"));

            player.Teleport(RegionGate.Between("mata", "vila").transform.position);
            for (float limit = Time.time + 20f; (!player.CanAct || player.transform.position.x > 500f) && Time.time < limit;) yield return null;
            Assert.Less(player.transform.position.x, 200f, "voltar para o vilarejo sempre pode");
            yield return Use("porta_clinica", "febre_cura", "ELE TÁ CONTANDO");
            Assert.IsTrue(miguel.activeSelf, "ele voltou");
            Assert.AreEqual(0, Owned("frost_flower"));
            foreach (var quest in new[] { "febre", "dizem", "casa_mata" }) Assert.IsNull(GoalNow(quest), quest);
        }

        [UnityTest, Timeout(400000)]
        public IEnumerator FestaDaColheitaAteAsOito()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:goteira", "Cena:roda", "Cena:febre", "Cena:clinica", "Cena:trilha", "Cena:encontro", "Erva", "Cena:cura", "Cena:pao_marina", "MiguelFirstMeeting" }) player.Story.Add(mark);
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            Assert.IsNull(GameObject.Find("Bonfire"), "a praça ainda não está enfeitada");
            yield return SleepAtHome();
            yield return SetHour(9f);
            Assert.IsNotNull(GameObject.Find("Bonfire"));
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Scene("o Miguel vem convidar", "festa_convite", "mais tarde que tem");
            yield return SetHour(16.5f);
            stageDirector.TryPoint("a:42,46", out var square);
            player.Teleport(square, Vector2.up);
            yield return Scene("a festa começa", "festa_abertura", "monte de meia");
            yield return new WaitForSeconds(0.5f);
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            float hour = time.Clock.Hour;
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "festa_praca");
            yield return new WaitForSeconds(1.5f);
            Assert.AreEqual(hour, time.Clock.Hour, 0.001f, "na festa, o relógio espera");
            Assert.Less(Vector2.Distance(GameObject.Find("Garrick").transform.position, GameObject.Find("Hazel").transform.position), 2f, "cada um no seu lugar");

            RopeGame.PlaysItself = true;
            var miguel = GameObject.Find("Miguel").GetComponent<DialogueTrigger>();
            player.Teleport((Vector2)miguel.transform.position + Vector2.down * 0.8f, Vector2.up);
            yield return null;
            miguel.Interact(player);
            for (float limit = Time.time + 60f; !player.Story.Has("Corda:bom") && Time.time < limit;)
            {
                if (stageDirector.Line == "7" && !string.IsNullOrEmpty(folder)) yield return Shot(folder, "festa_corda");
                yield return stageDirector.Line.Contains("Aperta E") || stageDirector.Line.Contains("contar alto") ? Tap(Key.Enter) : null;
            }
            RopeGame.PlaysItself = false;
            Assert.IsTrue(player.Story.Has("Corda:bom"));
            yield return Finish();
            Assert.AreEqual(2, Owned("pumpkin_seeds"));
            yield return Use("Maelis", "festa_torta", "Nem parece que");
            StringAssert.Contains("(2/3)", GoalNow("festa"));
            yield return Use("Sebastiao", "festa_sebastiao", "não dava cinco");
            yield return Scene("a Lina e o viajante", "festa_viajante", "nome bom");
            yield return Scene("oito horas", "festa_oito", "Ninguém deu tchau");
            Assert.IsNull(GoalNow("festa"));
            Assert.IsFalse(time.IsHeld, "o relógio volta a andar");
            Assert.Less(Vector2.Distance(player.transform.position, GameObject.Find("Lina").transform.position), 3f, "os dois chegam em casa");
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator OBalancoFechaOCapitulo()
        {
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:goteira", "Cena:roda", "Cena:febre", "Cena:clinica", "Cena:trilha", "Cena:cura", "Cena:pao_marina", "Cena:festa_convite", "Cena:festa", "Cena:festa_corda", "Cena:festa_torta", "Cena:festa_sebastiao", "Cena:viajante", "Cena:oito_horas" }) player.Story.Add(mark);
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            yield return SetHour(21f);
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return null;
            int day = time.Clock.Day;
            GameObject.Find("Hero Bed").GetComponent<Bed>().Interact(player);
            yield return Scene("a cama vazia", "balanco_cama", "porta tá aberta");
            Assert.AreEqual(day, time.Clock.Day, "ainda é a mesma noite");
            Assert.AreEqual(3f, time.Clock.Hour, 0.05f);
            yield return new WaitForSeconds(0.5f);
            Assert.IsTrue(time.IsHeld);
            GameObject.Find("Hero Bed").GetComponent<Bed>().Interact(player);
            yield return null;
            Assert.IsTrue(player.CanAct, "sem a Lina, não dá para dormir");
            StringAssert.Contains("Lina", GoalNow("balanco"));

            stageDirector.TryPoint("a:42,46", out var square);
            player.Teleport(square, Vector2.up);
            yield return Scene("de longe, ela fala com alguém", "balanco_praca", "a sua vez");
            stageDirector.TryPoint("a:36,43.6", out var swing);
            player.Teleport(swing, Vector2.left);
            yield return Scene("o balanço", "balanco_lina", "tiraram");
            Assert.IsNull(GoalNow("balanco"));
            Assert.AreEqual(day + 1, time.Clock.Day);
            Assert.IsNotNull(stageDirector.AnswerTo("segredo"));
            Assert.IsTrue(player.Story.Has("Capitulo:2"));
            Assert.IsFalse(time.IsHeld);
            Assert.Less(Vector2.Distance(player.transform.position, GameObject.Find("Lina").transform.position), 4f, "os dois em casa");
        }

        [UnityTest]
        public IEnumerator AFichaMostraOQueFoiVivido()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            var hud = UnityEngine.Object.FindFirstObjectByType<Hud>();
            var root = hud.GetComponent<UIDocument>().rootVisualElement;
            yield return null;
            Assert.IsFalse(root.Q("tab-people").ClassListContains("news"));
            foreach (var person in new[] { "LinaFirstMeeting", "DalvaFirstMeeting", "CeciliaFirstMeeting", "GarrickFirstMeeting", "RowanFirstMeeting", "MiguelFirstMeeting", "MaelisFirstMeeting", "ThorneFirstMeeting", "SebastiaoFirstMeeting", "MorganaFirstMeeting" }) player.Relations.Talk(person, 1);
            player.Relations.Ensure("DalvaFirstMeeting", RelationLevel.Friend);
            player.Relations.Ensure("LinaFirstMeeting", RelationLevel.Close);
            foreach (var mark in new[] { "FatherPhoto", "Lugar:vila", "Cena:pao_pedido", "Cena:pao_fim", "Cena:roda_garrick", "Cena:roda", "Cena:cura", "Corda:bom", "Cena:pao_maelis", "Cena:festa_torta", "Cena:telhado_pago", "Cena:chave", "Cena:nome_dalva", "Cena:nome_sebastiao", "Cena:encontro", "Cena:nome_comeco" }) player.Story.Add(mark);
            yield return null;
            yield return null;
            Assert.IsTrue(root.Q("tab-people").ClassListContains("news"), "lembrança nova avisa na aba");
            yield return Tap(Key.Tab);
            Press(hud, "tab-people");
            yield return null;
            Press(hud, "person-DalvaFirstMeeting");
            yield return new WaitForSeconds(0.3f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "ficha");
            Assert.AreEqual(2, root.Query(className: "memory").ToList().Count);
            Assert.AreEqual("Amizade", root.Q("person-DalvaFirstMeeting").Q<Label>(className: "person-level").text);
            Assert.AreEqual(0, root.Query(className: "heart").ToList().Count, "sem corações");
            Assert.AreEqual("Dalva", root.Q("person-card").Q<Label>(className: "person-card-title").text);
            Assert.IsNull(root.Q("person-BentoFirstMeeting"), "quem não se conhece não aparece");
            StringAssert.Contains("não sei", root.Q("person-card").Q<Label>(className: "person-card-seam").text);
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator ColchaParaOFrio()
        {
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:goteira", "Cena:telhado_pago", "Cena:chave", "Cena:bau", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim" }) player.Story.Add(mark);
            yield return Use("Dalva", "colcha_pedido", "Pano sem história");
            StringAssert.Contains("(0/5)", GoalNow("colcha"));
            foreach (var (who, line) in new[] { ("Hazel", "Cada um faz"), ("Teresa", "ser de nada"), ("Maelis", "finjo melhor"), ("Bento", "RETALHO"), ("Eleanor", "não tá mais lá") }) yield return Use(who, "retalho_" + who.ToLowerInvariant(), line);
            Assert.AreEqual(5, Owned("cloth_scrap"));
            yield return Use("Dalva", "colcha_costura", "eu não esqueço");
            Assert.AreEqual(0, Owned("cloth_scrap"));
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return SleepAtHome();
            yield return SetHour(10f);
            yield return Use("Dalva", "colcha_fim", "deixo em branco");
            Assert.IsNull(GoalNow("colcha"));
        }

        /// <summary>Joga o capítulo 1 em sequência, sem pôr marca nenhuma: prova que uma missão leva à outra.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloUmInteiroSemAtalhos()
        {
            yield return BeginStory();
            player.GetComponent<HeroCombat>().Shelter(99999f);
            var bag = UnityEngine.Object.FindFirstObjectByType<SaveManager>();

            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            IEnumerator Go(string place, string scene)
            {
                player.Teleport(At(place), Vector2.up);
                for (float limit = Time.time + 8f; !player.Story.Has("Cena:" + scene) && Time.time < limit;) yield return null;
                Assert.IsTrue(player.Story.Has("Cena:" + scene), "não começou: " + scene);
                yield return Finish();
            }
            IEnumerator Talk(string who, string scene)
            {
                // outra cena pode estar esperando por ali: passa por ela antes
                for (int i = 0; i < 4 && !player.Story.Has("Cena:" + scene); i++) yield return Use(who);
                Assert.IsTrue(player.Story.Has("Cena:" + scene), who + " não levou a " + scene);
                while (stageDirector.IsPlaying) yield return Finish();
            }
            IEnumerator NextMorning(string scene)
            {
                player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
                yield return null;
                yield return SleepAtHome();
                yield return SetHour(9f);
                if (scene == null) yield break;
                player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
                for (float limit = Time.time + 8f; !player.Story.Has("Cena:" + scene) && Time.time < limit;) yield return null;
                Assert.IsTrue(player.Story.Has("Cena:" + scene), "a manhã não trouxe " + scene);
                while (stageDirector.IsPlaying) yield return Finish();
            }

            yield return Use("foto");
            yield return NextMorning("manha");
            yield return Use("barril_pai");
            player.Teleport(GameObject.Find("Village Arrival").transform.position, Vector2.up);
            yield return new WaitForSeconds(0.6f);
            yield return Talk("Cecilia", "pao_pedido");
            yield return Talk("porta_clinica", "pao_marina");
            yield return Talk("porta_chale", "pao_bento");
            yield return Talk("porta_chale2", "pao_maelis");
            yield return Talk("Cecilia", "pao_fim");
            yield return NextMorning("goteira");
            foreach (var piece in ResourceNode.All.Where(n => n.HintFor(player) == "Pegar").ToArray()) piece.Interact(player);
            yield return Talk("Thorne", "telhado_pago");
            yield return NextMorning("chave");
            yield return Talk("bau_pai", "bau");
            yield return NextMorning("roda");
            yield return Talk("Garrick", "roda_garrick");
            yield return Go("a:36,15.5", "ponte");
            yield return Go("g:544,690", "gruta_dentro");
            yield return Go("g:540,470", "cantiga");
            yield return Talk("cavalinho", "brinquedo");
            bag.Deliver("copper_ore", 4);
            yield return SetHour(10f);
            yield return Talk("Garrick", "roda_pronta");
            yield return NextMorning(null);
            yield return Go("c:80,180", "nome_comeco");
            yield return Talk("Ambrose", "nome_ambrose");
            yield return Talk("Sebastiao", "nome_sebastiao");
            yield return Talk("Dalva", "nome_dalva");
            quests.Answer(quests.Book.Quests.First(q => q.Id == "nome").Steps[1], "dalva");
            yield return Talk("Lina", "nome_fim");
            yield return NextMorning("febre");
            yield return Talk("porta_clinica", "clinica");
            yield return SetHour(10f);
            yield return Talk("Edith", "dizem_edith");
            yield return Talk("Thorne", "dizem_thorne");
            yield return Talk("Cecilia", "dizem_cecilia");
            yield return Go("a:5,35.4", "trilha");
            player.Teleport(RegionGate.Between("vila", "mata").transform.position);
            for (float limit = Time.time + 20f; !player.Story.Has("Cena:mata_entrada") && Time.time < limit;) yield return null;
            yield return Finish();
            yield return SetHour(10f);
            yield return Go("m:1760,1000", "encontro");
            bag.Deliver("wood", 4);
            yield return Talk("Morgana", "preco_cerca");
            player.Teleport(RegionGate.Between("mata", "vila").transform.position);
            for (float limit = Time.time + 20f; (!player.CanAct || player.transform.position.x > 500f) && Time.time < limit;) yield return null;
            yield return Talk("porta_clinica", "cura");
            yield return NextMorning("festa_convite");
            yield return SetHour(16.5f);
            yield return Go("a:42,46", "festa");
            yield return Talk("Miguel", "festa_corda");
            yield return Talk("Maelis", "festa_torta");
            yield return Use("Sebastiao");
            for (float limit = Time.time + 60f; !player.Story.Has("Cena:oito_horas") && Time.time < limit;) yield return stageDirector.IsPlaying ? Finish() : null;
            while (stageDirector.IsPlaying) yield return Finish();
            GameObject.Find("Hero Bed").GetComponent<Bed>().Interact(player);
            yield return null;
            Assert.IsTrue(player.Story.Has("Cena:cama_vazia"));
            yield return Finish();
            yield return Go("a:42,46", "praca_noite");
            yield return Go("a:36,43.6", "balanco_lina");
            Assert.IsTrue(player.Story.Has("Capitulo:2"));
            foreach (var quest in quests.Book.Quests.Where(q => q.Id is not ("terra" or "colcha"))) Assert.IsNull(quests.GoalOf(quest), "ficou aberta: " + quest.Title);
        }

        [UnityTest]
        public IEnumerator GestosMudamConformeAPessoaEOMomento()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            var marina = GameObject.Find("Marina");
            var gestures = marina.GetComponent<GestureReceiver>();
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            Assert.IsNull(gestures.HintFor(player), "ninguém abraça quem não conhece");
            player.Relations.Talk("MarinaFirstMeeting", 1);
            yield return null;
            int answers = 0;
            bool accepted = false;
            gestures.Received += (_, welcome) => { answers++; accepted = welcome; };
            player.Teleport((Vector2)marina.transform.position + Vector2.down * 0.8f, Vector2.up);
            for (float limit = Time.time + 2f; player.GetComponent<PlayerInteractor>().GestureHint == null && Time.time < limit;) yield return null;
            yield return Tap(Key.C);
            yield return new WaitForSeconds(0.3f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "gesto_escolha");
            yield return Tap(Key.Digit3);
            yield return new WaitForSeconds(0.5f);
            Assert.IsTrue(box.IsOpen, "ela responde");
            for (int i = 0; i < 12 && !player.CanAct; i++) yield return Tap(Key.E);
            Assert.AreEqual(1, answers);
            Assert.IsFalse(accepted, "abraço pede intimidade");
            // com o filho doente, ela aceita
            player.Story.Add("Cena:febre");
            gestures.Give(player, Gesture.Hug);
            yield return null;
            for (int i = 0; i < 12 && !player.CanAct; i++) yield return Tap(Key.E);
            Assert.AreEqual(2, answers);
            Assert.IsTrue(accepted);
            Assert.IsTrue(player.CanAct);
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator PaiEFilhoEAEncomendaPerdida()
        {
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:goteira", "Cena:chave", "Cena:bau", "Cena:roda", "Cena:roda_garrick", "Cena:ponte", "Cena:brinquedo", "Cavalinho", "Cena:roda_pronta", "Cena:pao_pedido", "Cena:pao_fim" }) player.Story.Add(mark);
            Assert.IsNull(GameObject.Find("encomenda"), "ninguém perdeu caixa ainda");
            yield return Use("Rowan", "recado_rowan", "Aí ele martela");
            yield return Use("Garrick", "recado_garrick", "Fala.");
            Assert.AreEqual("seco", stageDirector.AnswerTo("recado_ida"));
            yield return Use("Rowan", "recado_volta", "O que ele falou");
            yield return Use("Cecilia", "caixa_pedido", "não abre");
            yield return Use("encomenda", "caixa_achada", "Menos a boneca");
            Assert.AreEqual(1, Owned("parcel"));
            Assert.IsNull(GameObject.Find("encomenda"));
            yield return Use("Cecilia", "caixa_fim", "Todo ano");
            Assert.AreEqual(0, Owned("parcel"));
            Assert.IsNull(GoalNow("caixa"));
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return SleepAtHome();
            for (int i = 0; i < 5; i++) yield return null;
            if (stageDirector.IsPlaying) yield return Finish(); // a Lina e o cavalinho, ao acordar
            yield return SetHour(9f);
            stageDirector.TryPoint("a:57,37", out var forge);
            player.Teleport(forge, Vector2.up);
            yield return Scene("os dois na bigorna", "recado_fim", "Olha daqui");
            Assert.IsNull(GoalNow("recado"));
            Assert.AreEqual(1, Owned("iron_bar"));
        }

        /// <summary>Uma resposta volta no dia seguinte, uma vez. Outra magoa: a pessoa esfria, e só cuidado a traz de volta.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator RespostasVoltamEMagoasSeConsertam()
        {
            const string Marina = "MarinaFirstMeeting", Garrick = "GarrickFirstMeeting";
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", Marina, Garrick }) player.Story.Add(mark);
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            player.Relations.Ensure(Marina, RelationLevel.Close);
            player.Story.Add("Escolha:casaco=casaco");
            Assert.IsNull(DialogueTrigger.News(Garrick), "no mesmo dia, ninguém comenta");
            time.SleepUntilMorning();
            yield return SetHour(10f);
            yield return null;
            if (stageDirector.IsPlaying) yield return Finish();
            StringAssert.Contains("casaco", DialogueTrigger.News(Garrick)[0]);
            Assert.IsNull(DialogueTrigger.News(Garrick));

            player.Story.Add("Escolha:assinou=sair");
            Assert.AreEqual(RelationLevel.Acquaintance, player.Relations.LevelOf(Marina));
            StringAssert.Contains("Obrigada", DialogueTrigger.News(Marina)[0]);
            StringAssert.Contains("Obrigada", DialogueTrigger.News(Marina)[0], "magoada, responde sempre assim");
            Assert.IsTrue(UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture().relations.First(q => q.person == Marina).hurt, "vai para o jogo salvo");
            if (!string.IsNullOrEmpty(folder))
            {
                var hud = UnityEngine.Object.FindFirstObjectByType<Hud>();
                yield return Tap(KeyMap.Of(Command.Bag));
                Press(hud, "tab-people");
                yield return null;
                Press(hud, "person-" + Marina);
                yield return new WaitForSeconds(0.4f);
                yield return Shot(folder, "ficha_distante");
                yield return Tap(Key.Escape);
            }
            for (int day = 1; day <= Relationships.CareToMend; day++) player.Relations.KeepCompany(Marina, 40 + day);
            Assert.AreEqual(RelationLevel.Close, player.Relations.LevelOf(Marina));
            StringAssert.Contains("Eu também não conseguia", DialogueTrigger.News(Marina)[0]);
            Assert.IsNull(DialogueTrigger.News(Marina), "perdoou, e não se fala mais nisso hoje");

            player.Relations.Ensure("AmbroseFirstMeeting", RelationLevel.Friend);
            player.Story.Add("Escolha:reuniao=acusar");
            Assert.IsTrue(player.Relations.IsHurt("AmbroseFirstMeeting"));
            player.Story.Add("Cena:nom_praca");
            Assert.AreEqual(RelationLevel.Friend, player.Relations.LevelOf("AmbroseFirstMeeting"), "a história resolveu");
            StringAssert.Contains("quarenta anos", DialogueTrigger.News("AmbroseFirstMeeting")[0]);

            player.Story.Add("Escolha:raiva=duas");
            time.SleepUntilMorning();
            player.Story.Add("LinaLevada");
            Assert.IsNull(DialogueTrigger.News("OtavioFirstMeeting"), "sem a Lina, ninguém puxa assunto pequeno");
        }

        /// <summary>Quem viveu coisas diferentes tem um pesadelo diferente e acorda com outra coisa fora do lugar. Uma por dia, e ela some sozinha.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator AMenteDecideOPesadeloEACasa([Values("medo", "culpa", "solidao", "lina")] string way)
        {
            const string Marina = "MarinaFirstMeeting";
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:primeira_noite", "Cena:cap2_manha", "Cena:cap3_manha", Marina }) player.Story.Add(mark);
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            var life = UnityEngine.Object.FindFirstObjectByType<InnerLife>();
            var mind = player.Mind;
            Vector2 home = GameObject.Find("House Inside Arrival").transform.position;
            void Suffer()
            {
                if (way != "medo") return;
                mind.Met(10); // acompanhado, para sobrar só o susto
                for (int i = 0; i < 3; i++) mind.Fainted();
            }
            yield return null;
            Assert.IsNull(mind.Strongest, "no começo, ele está em paz");
            Assert.IsFalse(mind.AllowsSound);
            player.Teleport(home, Vector2.up);
            Suffer();
            yield return SleepAtHome();
            Assert.IsEmpty(life.WrongAtHome, "no capítulo 1, nada amanhece errado");

            player.Story.Add("Capitulo:2");
            if (way == "culpa")
            {
                player.Relations.Ensure(Marina, RelationLevel.Friend);
                foreach (var mark in new[] { "Capitulo:3", "Escolha:contar=esconder", "Escolha:contei=calei", "Escolha:assinou=sair" }) player.Story.Add(mark);
            }
            if (way == "lina") foreach (var mark in new[] { "LinaLevada", "LinaSumiu", "Cena:xic_dalva" }) player.Story.Add(mark);
            if (way is "solidao" or "lina") for (int i = 0; i < 4; i++) time.SleepUntilMorning();
            Suffer();
            yield return null;
            yield return null;
            Assert.AreEqual(way switch { "medo" => Feeling.Fear, "culpa" => Feeling.Guilt, _ => Feeling.Loneliness }, mind.Strongest);

            GameSettings.Scenes = true; // o pesadelo respeita a mesma opção da primeira noite
            yield return SetHour(22f);
            int day = time.Clock.Day;
            GameObject.Find("Hero Bed").GetComponent<Bed>().Interact(player);
            var scenes = way switch
            {
                "medo" => new[] { ("Está trancada.", "porta"), ("alguém na sua cama", "cama"), ("falando dormindo", "acorda") },
                "culpa" => new[] { ("Ninguém se vira", "costas"), ("Então não olha", "vozes"), ("Fala a ruim", "acorda") },
                "solidao" => new[] { ("não tem ninguém", "vazio"), ("Mais perto", "eco"), ("Eu respondi todas", "acorda") },
                _ => new[] { ("cheira a sopa", "sopa"), ("você acorda", "voz"), ("está arrumada", "acorda") }
            };
            yield return WatchScene(folder, "pesadelo_" + way, Key.Digit1, scenes.Select(s => (s.Item1, $"pesadelo_{way}_{s.Item2}")).ToArray());
            Assert.AreEqual(day + 1, time.Clock.Day, "depois do pesadelo, a noite passa");
            foreach (var npc in Residents()) Assert.AreEqual(!npc.IsInside, npc.GetComponent<SpriteRenderer>().enabled, npc.name + " volta depois do sonho");
            Assert.IsFalse(mind.AllowsChange, "o pesadelo é o detalhe do dia");
            Assert.IsEmpty(life.WrongAtHome);
            Assert.AreEqual(day + 1, UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture().mind.strangeDay, "vai para o jogo salvo");

            for (int night = 0; night < 3 && life.WrongAtHome.Length == 0; night++)
            {
                Suffer();
                yield return SleepAtHome();
            }
            Assert.AreEqual(way switch { "medo" => "Chair By The Bed", "culpa" => "Turned Photo", _ => "Third Plate" }, life.WrongAtHome);
            Assert.IsFalse(mind.AllowsSound, "um por dia");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "casa_" + way);
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return new WaitForSeconds(1.2f);
            if (stageDirector.IsPlaying) yield return Finish();
            Assert.IsEmpty(life.WrongAtHome, "saiu, e tudo volta ao lugar");
            Assert.IsNotNull(GameObject.Find("cadeira"));
            Assert.IsNotNull(GameObject.Find("foto"));

            yield return SetHour(10f);
            for (float limit = Time.time + 170f; life.Thinking.Length == 0 && Time.time < limit;)
            {
                yield return null;
                if (stageDirector.IsPlaying) yield return Finish();
            }
            Assert.IsNotEmpty(life.Thinking);
            yield return new WaitForSeconds(1.2f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "pensamento_" + way);
            if (way == "culpa")
            {
                for (float limit = Time.time + 15f; life.Thinking.Length > 0 && Time.time < limit;) yield return null;
                var trigger = GameObject.Find("Marina").GetComponent<DialogueTrigger>();
                // chegar perto pode abrir uma cena da história: ela vem antes da conversa
                for (int i = 0; i < 3; i++)
                {
                    player.Teleport((Vector2)trigger.transform.position + Vector2.down * 0.8f, Vector2.up);
                    yield return new WaitForSeconds(0.8f);
                    if (stageDirector.IsPlaying) yield return Finish();
                }
                trigger.Interact(player);
                yield return new WaitForSeconds(1.2f);
                StringAssert.Contains("nunca mais", life.Thinking, "a voz que mente aparece na conversa");
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "pensamento_conversa");
            }
            if (way != "medo") yield break;
            Suffer();
            time.SleepUntilMorning();
            time.SleepUntilMorning();
            Suffer();
            yield return SetHour(23f);
            yield return PlaceInVillage(42f, 38.6f);
            Assert.IsTrue(mind.AllowsSound);
            for (float limit = Time.time + 130f; mind.AllowsSound && Time.time < limit;) yield return null;
            Assert.IsFalse(mind.AllowsSound || mind.AllowsLurker, "ouviu uma vez, e hoje não há mais nada");
        }

        /// <summary>As galinhas do Bento, pelas quatro saídas: contar ao pai, guardar segredo, pôr uma tranca e não fazer nada.</summary>
        [UnityTest, Timeout(300000)]
        public IEnumerator AsGalinhasDoBento([Values("contar", "segredo", "tranca", "nada")] string way)
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:cap3_volta", "Cena:pes_thorne", "BentoFirstMeeting", "TomasFirstMeeting", "RosaFirstMeeting", "ThorneFirstMeeting" }) player.Story.Add(mark);
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            var boy = GameObject.Find("Tomas").GetComponent<NpcController>();
            ItemData Of(string id) => Resources.FindObjectsOfTypeAll<ItemData>().First(i => i.Id == id);
            int Rate(string item) => ShopWindow.Rate(Of(item));
            IEnumerator Nights(int count)
            {
                for (int i = 0; i < count; i++) time.SleepUntilMorning();
                yield return SetHour(10f);
                yield return null;
                if (stageDirector.IsPlaying) yield return Finish();
            }
            Assert.IsNull(GameObject.Find("Hideout"));
            yield return Nights(2);
            Assert.IsTrue(player.Story.Has("Acontece:galinhas:falta"));
            Assert.AreEqual(20, Rate("carrot"));
            Assert.AreEqual(0, Rate("pumpkin"));
            Assert.IsNotNull(GameObject.Find("Hideout"));
            Assert.AreEqual("A Pipoca tá bem.", DialogueTrigger.News("TomasFirstMeeting")[0]);
            Assert.IsNull(DialogueTrigger.News("TomasFirstMeeting"), "o assunto sai uma vez por dia");
            var saved = UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture();
            Assert.IsTrue(saved.story.Contains("Acontece:galinhas:falta") && saved.story.Any(m => m.StartsWith("Dia:galinhas=")), "vai para o jogo salvo");

            if (way == "nada")
            {
                yield return Nights(3);
                Assert.AreEqual(45, Rate("carrot"));
                yield return new WaitForSeconds(0.5f);
                Assert.IsTrue(boy.IsInside, "o Bento não deixa o Tomás sair");
                yield return Nights(3);
                Assert.IsTrue(player.Story.Has("Acontece:galinhas:perda"));
                Assert.IsNull(GameObject.Find("ninho"), "o Bento já desmanchou o esconderijo");
                yield return Use("Bento", "galinhas_perda", "não com ele");
                Assert.IsTrue(player.Story.Has("GalinhasPerdidas"));
                Assert.IsNull(GoalNow("galinhas"));
                yield return new WaitForSeconds(0.5f);
                Assert.IsFalse(boy.IsInside);
                yield return Nights(4);
                Assert.AreEqual(0, Rate("carrot"));
                Assert.IsFalse(player.Story.Has("Acontece:galinhas:alivio"), "ninguém resolveu");
                yield break;
            }

            yield return Use("Bento", "galinhas_pedido", "não deu sete");
            Assert.IsNotNull(GoalNow("galinhas"));
            yield return Use("galinheiro", "galinhas_rastro", "cadarço");
            if (way == "tranca")
            {
                player.Inventory.Items.Add(Of("wood"), 3);
                yield return Use("Thorne", "galinhas_tranca", "das duas");
                Assert.AreEqual(0, Owned("wood"));
            }
            else
            {
                var trigger = GameObject.Find("ninho").GetComponent<DialogueTrigger>();
                player.Teleport((Vector2)trigger.transform.position + Vector2.down * 0.8f, Vector2.up);
                yield return new WaitForSeconds(0.4f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "galinhas_esconderijo");
                trigger.Interact(player);
                if (way == "segredo")
                {
                    yield return Tap(Key.Escape);
                    for (float limit = Time.time + 20f; !stageDirector.IsAsking && Time.time < limit;) yield return null;
                    yield return Tap(Key.Digit2);
                    yield return Finish();
                    Assert.AreEqual("segredo", stageDirector.AnswerTo("gal_segredo"));
                }
                else yield return Finish("galinhas_ninho", "os pequenos");
            }
            Assert.AreEqual(0, Rate("carrot"), "resolvido, o preço volta");
            Assert.AreEqual(way == "contar", player.Story.Has("BentoSabe"));
            Assert.AreEqual(way == "contar", player.Story.Has("GalinhasVoltam"), "as outras saídas esperam a manhã");
            yield return Nights(1);
            Assert.IsNull(GameObject.Find("Hideout"));
            Assert.AreEqual(-15, Rate("carrot"));
            if (way != "contar") yield return Use("Bento", "galinhas_fim", "SETE");
            Assert.IsNull(GoalNow("galinhas"));
            yield return Nights(4);
            Assert.AreEqual(0, Rate("carrot"));
            Assert.IsFalse(player.Story.Has("Acontece:galinhas:medo"));
        }

        [UnityTest, Timeout(200000)]
        public IEnumerator ALinaPassaODiaNoVilarejo()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            NpcController.StaysPut = false;
            yield return BeginStory();
            var lina = GameObject.Find("Lina").transform;
            stageDirector.TryPoint("a:42,41", out var square);
            stageDirector.TryPoint("a:34.4,42.3", out var swing);
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila" }) player.Story.Add(mark);
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position);
            yield return new WaitForSeconds(0.5f);
            Assert.Greater(Vector2.Distance(lina.position, square), 40f, "antes das boas-vindas, ela fica em casa");

            // dentro de casa com ela, nada de sumir na frente do jogador
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return null;
            player.Story.Add("Cena:pao_fim");
            yield return new WaitForSeconds(0.5f);
            Assert.Less(Vector2.Distance(lina.position, player.transform.position), 10f, "à vista, ela não some");
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position);
            yield return new WaitForSeconds(0.5f);
            foreach (float hour in new[] { 10.5f, 12.5f, 15f })
            {
                yield return SetHour(hour);
                yield return new WaitForSeconds(0.3f);
                Assert.Less(Vector2.Distance(lina.position, square), 20f, "no vilarejo às " + hour);
                Assert.Greater(Vector2.Distance(lina.position, swing), 4f, "longe do balanço");
            }
            yield return SetHour(10.5f);
            player.Teleport(square + Vector2.down * 2f, Vector2.up);
            yield return new WaitForSeconds(8f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "lina_praca");
            Assert.Less(Vector2.Distance(lina.position, square), 20f);

            player.Teleport(GameObject.Find("House Outside Arrival").transform.position);
            yield return SetHour(18f);
            for (float limit = Time.time + 25f; Vector2.Distance(lina.position, square) < 40f && Time.time < limit;) yield return null;
            Assert.Less(Vector2.Distance(lina.position, GameObject.Find("House Inside Arrival").transform.position), 10f, "de noite, em casa");

            yield return SetHour(10.5f);
            yield return new WaitForSeconds(0.5f);
            Assert.Less(Vector2.Distance(lina.position, square), 20f);
            player.Story.Add("LinaLevada");
            yield return new WaitForSeconds(0.5f);
            Assert.Greater(Vector2.Distance(lina.position, square), 40f, "levada, ela não anda pelo vilarejo");
        }

        /// <summary>Procurar com calma: um minuto depois, cada criança continua onde se escondeu. O Miguel escorregava para longe.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator QuemSeEscondeFicaNoLugar()
        {
            NpcController.StaysPut = false;
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim" }) player.Story.Add(mark);
            yield return SetHour(15f);
            // a 60 quadros por segundo, como em uma tela comum: mais rápido que isso, o defeito não aparece
            Time.captureDeltaTime = 1f / 60f;
            yield return Use("Miguel");
            yield return new WaitForSeconds(0.3f);
            stageDirector.TryPoint("a:42,50", out var away);
            player.Teleport(away, Vector2.up);
            var children = new[] { "Clara", "Miguel", "Wren", "Tomas" }.Select(n => GameObject.Find(n).transform).ToArray();
            var places = children.Select(c => (Vector2)c.position).ToArray();
            for (float limit = Time.time + 60f; Time.time < limit;) yield return null;
            Time.captureDeltaTime = 0f;
            for (int i = 0; i < children.Length; i++) Assert.Less(Vector2.Distance(places[i], children[i].position), 0.1f, children[i].name + " saiu do esconderijo");
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator PegaPegaNaPraca()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim" }) player.Story.Add(mark);
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            yield return SetHour(15f);
            yield return Use("Miguel", "pega_pedido", "Lá não vale");
            StringAssert.Contains("(0/4)", GoalNow("esconde"));
            yield return new WaitForSeconds(0.3f);
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            Assert.IsTrue(time.IsHeld, "a brincadeira não acaba por causa da hora");
            foreach (var child in new[] { "Clara", "Miguel", "Wren", "Tomas" })
                Assert.Greater(Vector2.Distance(GameObject.Find(child).transform.position, At("a:34.4,42.3")), 8f, child + " não se esconde perto do balanço");
            foreach (var (shot, place) in new[] { ("pega_esconde_norte", "a:47,37.6"), ("pega_esconde_sul", "a:45,45.8"), ("pega_esconde_oeste", "a:39.4,36.6"), ("pega_esconde_leste", "a:51.6,36") })
            {
                player.Teleport(At(place), Vector2.up);
                yield return new WaitForSeconds(3.4f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, shot);
                Assert.IsTrue(player.CanAct, "de longe, ninguém foi achado");
            }
            yield return Use("Rowan", "pega_rowan", "Aqui ninguém");

            IEnumerator Find(string place, string scene, string shot, string line)
            {
                player.Teleport(At(place), Vector2.up);
                yield return Scene(scene, shot, line);
                Assert.IsTrue(player.Story.Has("Cena:" + scene));
            }
            yield return Find("a:52,31.6", "esconde_wren", "pega_wren", "ninguém me chama");
            yield return Find("a:47.5,43.2", "esconde_tomas", "pega_tomas", "ido embora");
            yield return new WaitForSeconds(0.3f);
            Assert.Less(Vector2.Distance(GameObject.Find("Tomas").transform.position, At("a:44.2,41.7")), 0.2f, "quem foi achado espera na praça");
            StringAssert.Contains("(2/4)", GoalNow("esconde"));

            // o Miguel foge de verdade, e o jogador tem os controles de volta
            var miguel = GameObject.Find("Miguel").transform;
            player.Teleport(At("a:37.8,33.1"), Vector2.left);
            for (float limit = Time.time + 6f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
            for (float limit = Time.time + 40f; !player.CanAct && Time.time < limit;) yield return Tap(Key.E);
            Assert.IsTrue(player.CanAct && stageDirector.IsPlaying, "a perseguição começou");
            Vector2 from = miguel.position;
            yield return new WaitForSeconds(0.9f);
            Assert.Greater(Vector2.Distance(from, miguel.position), 2f, "ele corre");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "pega_corrida");
            yield return Tap(Key.Escape);
            Assert.IsTrue(UnityEngine.Object.FindFirstObjectByType<PauseMenu>().IsOpen, "Esc abre a pausa, e não pula a corrida");
            from = miguel.position;
            for (int i = 0; i < 10; i++) yield return null;
            Assert.AreEqual(0f, Vector2.Distance(from, miguel.position), 0.001f, "na pausa, ninguém corre");
            yield return Tap(Key.Escape);
            yield return null;
            Assert.IsFalse(player.Story.Has("MiguelPego"));
            for (int i = 0; i <= ChaseGame.Slips; i++)
            {
                Assert.IsFalse(player.Story.Has("MiguelPego"), "ele escapa por um triz antes");
                player.Teleport(miguel.position, Vector2.up);
                yield return new WaitForSeconds(1f);
            }
            Assert.IsTrue(player.Story.Has("MiguelPego"));
            yield return Finish("pega_pego", "não tem cadarço");

            yield return Find("a:50.2,40", "esconde_clara", "pega_clara", "duas vezes");
            yield return Scene("acabou a brincadeira", "pega_fim", "Ainda tá");
            Assert.IsNull(GoalNow("esconde"));
            Assert.AreEqual(2, Owned("carrot"));
            yield return new WaitForSeconds(0.3f);
            Assert.IsFalse(time.IsHeld, "o relógio volta a andar");
            Assert.IsTrue(player.CanAct);
        }

        /// <summary>A câmera segue o herói sem ele pular de pixel, a 60 quadros por segundo, como em uma tela comum.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator ACameraDaCenaNaoTreme()
        {
            yield return BeginStory();
            StageScene("[andar]\n@poe heroi v:27,21 oeste\n@segue heroi\n@anda heroi v:20,21.6 1.5\n");
            var probe = new GameObject("Probe").AddComponent<ShakeProbe>();
            probe.Subject = player.transform;
            Time.captureFramerate = 60;
            stageDirector.Play("andar");
            for (float limit = Time.time + 8f; stageDirector.IsPlaying && Time.time < limit;) yield return null;
            Time.captureFramerate = 0;
            Debug.Log($"[Tremor] {probe.Shakes} em {probe.Frames} quadros");
            Assert.Greater(probe.Frames, 100, "a câmera andou com o herói");
            Assert.LessOrEqual(probe.Shakes, 2, $"tremores em {probe.Frames} quadros");
        }

        /// <summary>Troca o roteiro por um de teste.</summary>
        void StageScene(string script) => typeof(SceneDirector).GetField("scenes", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).SetValue(stageDirector, SceneScript.Parse(script));

        /// <summary>Quem estava andando quando a cena ou a escolha começou para ali mesmo.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator QuemConversaNaoVaiEmbora()
        {
            NpcController.StaysPut = false;
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:roda_pronta", "GarrickFirstMeeting", "Cena:recado_pedido" }) player.Story.Add(mark);
            Time.captureDeltaTime = 1f / 60f;
            var garrick = GameObject.Find("Garrick").GetComponent<NpcController>();
            var body = garrick.GetComponent<Rigidbody2D>();
            player.Relations.Talk("GarrickFirstMeeting", 1);

            // no meio de uma cena
            player.Teleport(body.position + Vector2.down * 0.8f, Vector2.up);
            yield return null;
            body.linearVelocity = Vector2.right;
            garrick.Talker.Interact(player);
            Assert.IsTrue(stageDirector.IsPlaying);
            var place = body.position;
            for (int i = 0; i < 180; i++) yield return null;
            Assert.Less(Vector2.Distance(place, body.position), 0.1f, "não sai andando no meio da fala");
            yield return Finish();

            // escolhendo um gesto
            player.Teleport(body.position + Vector2.down * 0.8f, Vector2.up);
            yield return null;
            body.linearVelocity = Vector2.right;
            garrick.GetComponent<GestureReceiver>().Ask(player);
            yield return null; yield return null;
            place = body.position;
            for (int i = 0; i < 120; i++) yield return null;
            Assert.IsTrue(player.IsLocked);
            Assert.Less(Vector2.Distance(place, body.position), 0.1f, "espera o gesto");
            Time.captureDeltaTime = 0f;
        }

        [UnityTest, Timeout(200000)]
        public IEnumerator QuemFalaVemAteOHeroi()
        {
            yield return BeginStory();
            StageScene("[prosa]\ngarrick: Ei, espera.\n");
            var garrick = GameObject.Find("Garrick").transform;
            player.Teleport((Vector2)garrick.position + new Vector2(-5f, -1f), Vector2.up);
            yield return null;
            stageDirector.Play("prosa");
            for (float limit = Time.time + 8f; stageDirector.Line.Length == 0 && Time.time < limit;) yield return null;
            Assert.IsNotEmpty(stageDirector.Line);
            Assert.Less(Vector2.Distance(garrick.position, player.transform.position), 1.8f, "falou de longe");
            yield return Finish();
        }

        /// <summary>Um dia de vila com pressa: todos saem para alguma coisa, e ninguém atravessa parede.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator MoradoresSaemParaResolverCoisas()
        {
            yield return BeginStory();
            NpcController.StaysPut = false;
            yield return SetHour(8.6f);
            var everyone = UnityEngine.Object.FindObjectsByType<NpcController>(FindObjectsSortMode.None);
            var went = new HashSet<string>();
            var walls = new Dictionary<string, int>();
            Time.timeScale = 6f;
            for (float limit = Time.time + 150f; Time.time < limit;)
            {
                foreach (var npc in everyone)
                {
                    if (!npc.IsOnErrand) continue;
                    went.Add(npc.name);
                    if (npc.IsInside || !npc.IsTravelling) continue;
                    var wall = Physics2D.OverlapPointAll(npc.transform.position).FirstOrDefault(c => !c.isTrigger && c.GetComponentInParent<CharacterView>() == null);
                    if (wall != null) walls[npc.name + " em " + wall.name + " " + (Vector2)npc.transform.position] = 1;
                }
                yield return null;
            }
            Time.timeScale = 1f;
            Debug.Log($"[Vida] {went.Count} saíram: {string.Join(", ", went)}. Paredes: {string.Join("; ", walls.Keys.Take(8))}");
            Assert.Greater(went.Count, 12);
            Assert.IsEmpty(walls.Keys.Take(8));
        }

        /// <summary>Ao meio-dia a Dalva almoça em casa: a cena dela espera, em vez de acontecer sem ela.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator CenaSoComecaComQuemParticipa()
        {
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "Cena:goteira", "Cena:telhado_pago" }) player.Story.Add(mark);
            yield return SetHour(13f);
            stageDirector.TryPoint("a:39.6,41.2", out var square);
            player.Teleport(square, Vector2.up);
            yield return new WaitForSeconds(1f);
            Assert.IsFalse(stageDirector.IsCastHere("colcha_pedido"), "a Dalva está em casa");
            yield return SetHour(15f);
            yield return new WaitForSeconds(0.3f);
            Assert.IsTrue(stageDirector.IsCastHere("colcha_pedido"), "agora ela está na praça");
        }

        /// <summary>Com um morador parado bem na marca, o herói chega do mesmo jeito.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator MoradorNaMarcaNaoTravaACena()
        {
            yield return BeginStory();
            stageDirector.TryPoint("a:35.6,43.4", out var mark);
            stageDirector.TryPoint("a:37.4,43.8", out var start);
            var garrick = GameObject.Find("Garrick").GetComponent<NpcController>();
            garrick.StepOut();
            garrick.IsPuppet = true; // não abre espaço: o pior caso
            garrick.transform.position = garrick.GetComponent<Rigidbody2D>().position = mark;
            player.Teleport(start, Vector2.left);
            yield return new WaitForSeconds(0.2f);
            stageDirector.Play("balanco_lina");
            for (float limit = Time.time + 8f; !stageDirector.Line.StartsWith("Lina") && Time.time < limit;) yield return null;
            StringAssert.StartsWith("Lina", stageDirector.Line, "a cena passou da caminhada");
            Assert.Less(Vector2.Distance(player.transform.position, mark), 0.05f);
            yield return Finish();
            Assert.IsTrue(player.CanAct);
            Assert.AreEqual(RigidbodyType2D.Dynamic, player.GetComponent<Rigidbody2D>().bodyType, "fora de cena, volta a esbarrar nas coisas");
        }

        [UnityTest, Timeout(60000)]
        public IEnumerator MoradorNaPortaNaoEscondeAMissao()
        {
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "MarinaFirstMeeting" }) player.Story.Add(mark);
            var door = GameObject.Find("porta_clinica").GetComponent<DialogueTrigger>();
            var place = (Vector2)door.transform.position;
            var marina = GameObject.Find("Marina").GetComponent<NpcController>();
            marina.StepOut();
            marina.IsPuppet = true;
            marina.transform.position = marina.GetComponent<Rigidbody2D>().position = place + new Vector2(0.25f, -0.35f);
            player.Teleport(place + Vector2.down * 1.05f, Vector2.up);
            yield return new WaitForSeconds(0.2f);
            Assert.AreEqual(door.Position, player.GetComponent<PlayerInteractor>().TargetPosition, "a porta da missão vem antes de quem está ao lado");
            player.Story.Add("Cena:pao_marina");
            yield return null; yield return null;
            Assert.AreNotEqual(door.Position, player.GetComponent<PlayerInteractor>().TargetPosition, "sem missão, vale quem está mais perto");
        }

        [UnityTest, Timeout(60000)]
        public IEnumerator MoradorNoCaminhoDeixaPassar()
        {
            yield return BeginStory();
            stageDirector.TryPoint("a:42,48", out var place);
            var garrick = GameObject.Find("Garrick").GetComponent<NpcController>();
            garrick.StepOut();
            garrick.IsPuppet = true;
            garrick.transform.position = garrick.GetComponent<Rigidbody2D>().position = place;
            player.Teleport(place + Vector2.down * 1f, Vector2.up);
            yield return null;
            float limit = Time.time + 4f;
            yield return WalkUntil(Key.W, () => player.transform.position.y > place.y + 1.2f || Time.time > limit);
            Assert.Greater(player.transform.position.y, place.y + 1.1f, "forçando, atravessa");
            Assert.Less(Mathf.Abs(player.transform.position.x - place.x), 0.3f, "em linha reta, sem contornar");
            yield return new WaitForSeconds(0.2f);
            Assert.IsFalse(Physics2D.GetIgnoreCollision(garrick.GetComponent<Collider2D>(), player.GetComponent<Collider2D>()), "depois, volta a esbarrar");
        }

        [UnityTest, Timeout(200000)]
        public IEnumerator QuemNaoEDaCenaAbreEspaco()
        {
            yield return BeginStory();
            yield return SetHour(16.4f);
            stageDirector.TryPoint("v:27.5,21", out var mark);
            var garrick = GameObject.Find("Garrick").GetComponent<NpcController>();
            garrick.StepOut();
            garrick.transform.position = mark;
            garrick.GetComponent<Rigidbody2D>().position = mark;
            stageDirector.Play("chegada");
            yield return new WaitForSeconds(3f);
            Assert.IsTrue(garrick.IsExtra);
            Assert.Greater(Vector2.Distance(garrick.transform.position, mark), 0.75f, "saiu do meio da cena");
            var place = garrick.transform.position;
            yield return new WaitForSeconds(1f);
            Assert.Less(Vector2.Distance(garrick.transform.position, place), 0.05f, "e espera parado");
            yield return Finish();
            Assert.IsFalse(garrick.IsExtra, "depois, a vida segue");
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator CapituloDoisODiaSeguinte([Values("contar", "guardar")] string secret)
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            bool told = secret == "contar";
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:oito_horas", "Cena:balanco_lina", "GarrickFirstMeeting", "RowanFirstMeeting" }) player.Story.Add(mark);
            var loose = GameObject.Find("balanco");
            Assert.IsNotNull(loose);
            player.Story.Add("Escolha:segredo=" + secret);
            player.Story.Add("Capitulo:2");
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Scene("alguém vem falar da porta", "cap2_" + secret, told ? "Duas é melhor" : "fecha direitinho");
            Assert.AreEqual(told ? 0 : 2, Owned("bread"));
            StringAssert.Contains("Garrick", GoalNow("dia_seguinte"));
            yield return Use("Garrick", "cap2_garrick", "semana que vocês");
            Assert.AreEqual(1, Owned("door_lock"));
            yield return new WaitForSeconds(0.3f);
            Assert.IsFalse(loose.activeSelf, "o balanço foi amarrado");
            Assert.IsNotNull(GameObject.Find("balanco_preso"));
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            Assert.IsFalse(time.IsHeld, "o Rowan espera, mas o dia segue");
            stageDirector.TryPoint("a:34.6,44.6", out var swing);
            Assert.Less(Vector2.Distance(GameObject.Find("Rowan").transform.position, swing), 2.5f);
            player.Teleport(swing, Vector2.up);
            yield return Scene("o Rowan e o nó", "cap2_rowan_" + secret, "Eu sei");
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Scene("a tranca nova", "cap2_tranca", "não é ninguém");
            Assert.AreEqual(0, Owned("door_lock"));
            Assert.AreEqual("duas", stageDirector.AnswerTo("voltas"));
            Assert.IsNull(GoalNow("dia_seguinte"));
            Assert.IsTrue(player.CanAct);
        }

        /// <summary>A capela da porta da frente à sala escondida, com a chave, os vitrais, a água e o atalho.</summary>
        [UnityTest, Timeout(600000)]
        public IEnumerator CapelaAfundadaDoComecoAoFim()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Abre:mata", "Cena:mata_entrada", "Cena:cura" }) player.Story.Add(mark);
            player.GetComponent<HeroCombat>().Shelter(99999f);
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            IEnumerator Settle(string region)
            {
                for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
                Assert.AreEqual(region, loader.Loaded);
                yield return new WaitForSeconds(0.4f);
            }
            void Touch(MonoBehaviour thing)
            {
                player.Teleport((Vector2)thing.transform.position + Vector2.down * 0.6f, Vector2.up);
                ((IInteractable)thing).Interact(player);
            }
            T Only<T>(string name = null) where T : MonoBehaviour => UnityEngine.Object.FindObjectsByType<T>(FindObjectsSortMode.None).First(x => name == null || x.name.Contains(name));

            player.Teleport(RegionGate.Between("vila", "mata").transform.position);
            yield return Settle("mata");
            Assert.IsNull(Only<PlaceDoor>("torre").HintFor(player), "o buraco da torre não abre por fora");
            PlaceDoor.Between("mata", "capela", "frente").Interact(player); // a Mata tem duas portas da frente
            yield return Settle("capela");
            yield return Scene("a capela escuta", "capela_entrada", "andar devagar");
            StringAssert.Contains("porta trancada", GoalNow("capela"));
            if (!string.IsNullOrEmpty(folder)) { player.Teleport(At("k:320,640"), Vector2.up); yield return new WaitForSeconds(0.5f); yield return Shot(folder, "capela_nave"); }

            // trancada até achar a chave, ao lado do Sineiro
            var door = Only<LockedDoor>();
            Touch(door);
            Assert.IsFalse(player.Story.Has("Capela:sacristia"));
            var ringer = (BellRinger)Enemy.Alive.First(e => e is BellRinger);
            var key = UnityEngine.Object.FindObjectsByType<TreasureChest>(FindObjectsSortMode.None).First(c => c.HintFor(player) == "Pegar");
            player.Teleport((Vector2)key.transform.position + Vector2.down * 0.5f, Vector2.up);
            yield return new WaitForSeconds(0.8f);
            Assert.IsTrue(ringer.IsAsleep, "parado, ninguém o acorda");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "capela_torre");
            key.Interact(player);
            Assert.AreEqual(1, Owned("chapel_key"));
            Touch(door);
            Assert.IsTrue(player.Story.Has("Capela:sacristia"));
            Assert.AreEqual(0, Owned("chapel_key"));
            yield return Use("capela_livro", "capela_livro", "trigo, depois a água");
            StringAssert.Contains("vitrais", GoalNow("capela"));

            // na ordem errada, tudo se fecha, e a torre ouve
            Touch(Only<StainedGlass>("fogo"));
            yield return new WaitForSeconds(1.2f);
            Assert.IsFalse(Only<StainedGlass>("fogo").IsOpen);
            Assert.IsFalse(ringer.IsAsleep, "o barulho o acordou");
            if (!string.IsNullOrEmpty(folder)) { yield return new WaitForSeconds(1.2f); player.Teleport((Vector2)ringer.transform.position + Vector2.down * 2.6f, Vector2.up); yield return new WaitForSeconds(0.4f); yield return Shot(folder, "capela_sineiro"); }
            ringer.TakeHit(9999f, Vector2.zero);
            foreach (var pane in new[] { "trigo", "agua", "fogo" })
            {
                Touch(Only<StainedGlass>(pane));
                yield return new WaitForSeconds(0.2f);
            }
            yield return new WaitForSeconds(3.4f);
            Assert.IsTrue(player.Story.Has("Capela:altar"));
            if (!string.IsNullOrEmpty(folder)) { player.Teleport(At("k:320,560"), Vector2.up); yield return new WaitForSeconds(0.4f); yield return Shot(folder, "capela_vitrais"); }
            Touch(Only<InnerStairs>("Crypt"));
            for (float limit = Time.time + 6f; (!player.CanAct || player.transform.position.x < At("k:1052,500").x) && Time.time < limit;) yield return null;
            Assert.Greater(player.transform.position.x, At("k:1052,500").x, "desceu para a cripta");
            yield return new WaitForSeconds(0.6f);

            // água alta: o Afogado espera embaixo, e o corredor está fechado
            var shore = At("k:1242,176");
            var drowned = (Drowned)Enemy.Alive.Where(e => e is Drowned).OrderBy(e => Vector2.Distance(e.transform.position, shore)).First();
            Assert.IsTrue(drowned.IsLurking && !drowned.CanBeHit, "debaixo d'água, nada o alcança");
            player.Teleport(shore, Vector2.down);
            yield return new WaitForSeconds(0.55f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "capela_afogado");
            yield return new WaitForSeconds(1f);
            Assert.IsFalse(drowned.IsLurking, $"subiu: distância {Vector2.Distance(player.transform.position, drowned.transform.position):0.0}, visão {drowned.Kind.Sight}, pausado {drowned.IsPaused}, vivo {!drowned.IsDead}, ativo {drowned.isActiveAndEnabled}, posição {drowned.transform.position}, herói {player.transform.position}, caça {drowned.IsChasing}");
            Assert.IsTrue(WaterLevel.IsHigh);
            player.Teleport(At("k:1662,232"), Vector2.right);
            yield return WalkUntil(Key.D, () => player.transform.position.x > At("k:1768,232").x);
            Assert.Less(player.transform.position.x, At("k:1702,232").x, "a água fecha o corredor");
            Touch(Only<WaterLevel>());
            yield return new WaitForSeconds(2.4f);
            Assert.IsFalse(WaterLevel.IsHigh);
            if (!string.IsNullOrEmpty(folder)) { player.Teleport(At("k:1372,420"), Vector2.up); yield return new WaitForSeconds(0.4f); yield return Shot(folder, "capela_seca"); }
            player.Teleport(At("k:1662,232"), Vector2.right);
            yield return WalkUntil(Key.D, () => player.transform.position.x > At("k:1772,232").x);
            Assert.Greater(player.transform.position.x, At("k:1768,232").x, "sem água, dá para passar");
            yield return Use("capela_nichos", "capela_fim", "ninguém debaixo");
            Assert.IsNull(GoalNow("capela"));

            // sair pelo buraco da torre, e daí em diante ele serve dos dois lados
            var saved = UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture();
            Assert.AreEqual("capela", saved.place);
            Only<PlaceDoor>("torre").Interact(player);
            yield return Settle("mata");
            Assert.IsNotNull(Only<PlaceDoor>("torre").HintFor(player), "o atalho ficou aberto");
            Assert.IsTrue(player.CanAct);

            GameSession.Continue(saved);
            yield return LoadValley();
            for (float limit = Time.time + 25f; !player.CanAct && Time.time < limit;) yield return null;
            Assert.AreEqual("capela", UnityEngine.Object.FindFirstObjectByType<RegionLoader>().Loaded);
            yield return new WaitForSeconds(0.3f);
            Assert.IsFalse(WaterLevel.IsHigh, "o jogo salvo lembra a água");
            Assert.IsNull(Only<LockedDoor>().HintFor(player), "e a porta aberta");
        }

        /// <summary>O capítulo 3 em sequência: a busca, a serraria com a máquina ligada, a capela e a volta.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloTresDaCadeiraVaziaAoVoltoJa([Values("casa", "fica")] string ending)
        {
            var folder = ending == "casa" ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Abre:mata", "Cena:mata_entrada", "Cena:cura", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim", "Cena:capela_entrada", "Capela:altar", "Capela:agua_baixa", "Capela:sacristia", "Arrancou", "Capitulo:3" }) player.Story.Add(mark);
            player.GetComponent<HeroCombat>().Shelter(99999f);
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            T Only<T>(string name = null) where T : MonoBehaviour => UnityEngine.Object.FindObjectsByType<T>(FindObjectsSortMode.None).First(x => name == null || x.name.Contains(name));
            IEnumerator Settle(string region)
            {
                for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
                Assert.AreEqual(region, loader.Loaded);
                yield return new WaitForSeconds(0.4f);
            }
            void Touch(MonoBehaviour thing)
            {
                player.Teleport((Vector2)thing.transform.position + Vector2.down * 0.6f, Vector2.up);
                ((IInteractable)thing).Interact(player);
            }
            IEnumerator Climb(string stairs, string beyond, bool right)
            {
                Touch(Only<InnerStairs>(stairs));
                for (float limit = Time.time + 6f; (!player.CanAct || (player.transform.position.x > At(beyond).x) != right) && Time.time < limit;) yield return null;
                Assert.AreEqual(right, player.transform.position.x > At(beyond).x, stairs);
                yield return new WaitForSeconds(0.3f);
            }

            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Scene("a Nyra traz a notícia", ending == "casa" ? "cap3_nyra" : null, "não tem prima");
            yield return new WaitForSeconds(0.4f);
            var edith = GameObject.Find("Edith").transform;
            Assert.Greater(edith.position.x, 500f, "ela não está no vilarejo");
            Assert.Greater(GameObject.Find("Rowan").transform.position.x, 100f, "o Rowan já saiu para procurar");
            yield return Use("Ambrose");
            yield return Use("Dalva");
            yield return Use("Sebastiao", ending == "casa" ? "cap3_sebastiao" : null, "não perguntei nada");
            yield return SetHour(10f);
            yield return Use("Thorne", ending == "casa" ? "cap3_busca" : null, "estrada do sul");
            Assert.IsTrue(player.Story.Has("Abre:bosque"));

            player.Teleport(RegionGate.Between("vale", "bosque").transform.position);
            yield return Settle("bosque");
            yield return Scene("o Rowan e o xale", ending == "casa" ? "cap3_xale" : null, "medo da MATA");
            PlaceDoor.Between("bosque", "serraria", "frente").Interact(player); // o Bosque tem duas portas da frente
            yield return Settle("serraria");
            yield return Scene("a serraria", ending == "casa" ? "cap3_serraria" : null, "buraco no meio");
            if (folder != null) { player.Teleport(At("s:330,340"), Vector2.up); yield return new WaitForSeconds(0.6f); yield return Shot(folder, "serraria_salao"); }

            // a máquina só anda na ordem: manivela, comporta, alavanca
            var saw = Only<MachineLever>("Saw");
            Touch(saw);
            Assert.IsFalse(player.Story.Has("Serraria:carrinho"), "sem água, a alavanca não tem força");
            yield return Climb("Wheel Hatch", "s:1400,100", true);
            var sluice = Only<MachineLever>("Sluice");
            Touch(sluice);
            Assert.IsFalse(player.Story.Has("Serraria:agua"), "falta a manivela");
            if (folder != null) { yield return new WaitForSeconds(3f); player.Teleport(At("s:1760,190"), Vector2.down); yield return new WaitForSeconds(0.4f); yield return Shot(folder, "serraria_roda_parada"); }
            yield return Climb("Hall Hatch", "s:1400,100", false);
            var crank = UnityEngine.Object.FindObjectsByType<TreasureChest>(FindObjectsSortMode.None).First(c => c.HintFor(player) == "Pegar");
            player.Teleport((Vector2)crank.transform.position + Vector2.right * 0.6f, Vector2.left);
            crank.Interact(player);
            Assert.AreEqual(1, Owned("crank"));
            yield return new WaitForSeconds(1.4f);
            if (folder != null) yield return Shot(folder, "serraria_fera");
            yield return Climb("Wheel Hatch", "s:1400,100", true);
            Touch(sluice);
            Assert.IsTrue(player.Story.Has("Serraria:agua"));
            Assert.AreEqual(0, Owned("crank"));
            if (folder != null) { player.Teleport(At("s:1760,190"), Vector2.down); yield return new WaitForSeconds(0.6f); yield return Shot(folder, "serraria_roda"); }
            yield return Climb("Hall Hatch", "s:1400,100", false);
            foreach (var beast in Enemy.Alive.Where(e => e is BranchBeast).ToArray()) beast.TakeHit(9999f, Vector2.zero);
            player.Teleport(At("s:360,288"), Vector2.right);
            yield return WalkUntil(Key.D, () => player.transform.position.x > At("s:500,288").x);
            Assert.Less(player.transform.position.x, At("s:420,288").x, "sem a tora, o vão não deixa passar");
            Touch(saw);
            yield return new WaitForSeconds(3.6f);
            if (folder != null) { player.Teleport(At("s:360,340"), Vector2.up); yield return new WaitForSeconds(0.4f); yield return Shot(folder, "serraria_ponte"); }
            player.Teleport(At("s:360,288"), Vector2.right);
            yield return WalkUntil(Key.D, () => player.transform.position.x > At("s:510,288").x);
            Assert.Greater(player.transform.position.x, At("s:500,288").x, "a tora virou ponte");
            yield return Climb("Loft Ladder", "s:2700,100", true);
            yield return Use("serraria_mesa", ending == "casa" ? "cap3_pai" : null, "Nasceu ontem");
            if (folder != null) yield return Shot(folder, "serraria_sotao");
            Only<PlaceDoor>("janela").Interact(player);
            yield return Settle("bosque");
            Assert.IsNotNull(Only<PlaceDoor>("janela").HintFor(player), "a corda ficou");

            // a capela já foi explorada: é descer e achar a Edith
            RegionLoader.Travel("mata", "capela", "frente");
            yield return Settle("capela");
            yield return Scene("a capela, com o mapa do pai", null, null);
            player.Teleport(At("k:1848,300"), Vector2.up);
            yield return new WaitForSeconds(0.2f);
            for (float limit = Time.time + 6f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
            Assert.IsTrue(player.Story.Has("Cena:cap3_edith"), "ela está na sala das velas");
            if (folder != null)
            {
                for (float limit = Time.time + 60f; !stageDirector.Line.Contains("pior do que eu") && Time.time < limit;) yield return Tap(Key.E);
                yield return new WaitForSeconds(1.2f);
                yield return Shot(folder, "cap3_edith");
            }
            for (float limit = Time.time + 120f; !stageDirector.IsAsking && Time.time < limit;) yield return Tap(Key.E);
            yield return Tap(ending == "casa" ? Key.Digit1 : Key.Digit2);
            yield return Finish();
            Assert.AreEqual(ending, stageDirector.AnswerTo("edith"));
            Assert.IsNull(GoalNow("marcos"));

            PlaceDoor.Between("capela", "mata", "frente").Interact(player); // a clínica do vilarejo também tem porta da frente
            yield return Settle("mata");
            player.Teleport(RegionGate.Between("mata", "vila").transform.position);
            for (float limit = Time.time + 25f; (loader.Loaded != null || loader.IsBusy) && Time.time < limit;) yield return null;
            yield return Scene("o Ambrose espera", "cap3_volta_" + ending, "mesma cara");
            Assert.IsTrue(player.Story.Has("Capitulo:4"));
            foreach (var id in new[] { "cadeira", "busca", "serraria", "marcos", "volto" }) Assert.IsNull(GoalNow(id), id);
            yield return new WaitForSeconds(0.6f);
            Assert.Less(edith.position.x, 200f, "ela voltou para o vilarejo");
            Assert.IsTrue(player.CanAct);
        }

        /// <summary>O baú de casa guarda, a mochila solta e joga fora, e tudo isso volta com o jogo salvo.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator BauGuardaEMochilaSoltaEJogaFora()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var hud = UnityEngine.Object.FindFirstObjectByType<Hud>();
            var root = hud.GetComponent<UIDocument>().rootVisualElement;
            var bag = player.Inventory.Items;
            var saves = UnityEngine.Object.FindFirstObjectByType<SaveManager>();
            void Click(VisualElement target, int button = 0)
            {
                using var down = PointerDownEvent.GetPooled(new Event { type = EventType.MouseDown, button = button, mousePosition = target.worldBound.center });
                down.target = target;
                target.SendEvent(down);
            }
            VisualElement BagSlot(int i) => root.Q("bag-grid")[i];
            int SlotOf(string id) => Enumerable.Range(0, bag.Capacity).First(i => !bag[i].IsEmpty && bag[i].Item.Id == id);

            // guardar: a espada gasta continua gasta, e o botão direito passa um só
            var chest = UnityEngine.Object.FindFirstObjectByType<HomeChest>();
            player.Teleport((Vector2)chest.transform.position + Vector2.down * 0.7f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            Assert.AreEqual("Guardar", chest.HintFor(player));
            bag.WearOut(SlotOf("old_sword"), 3);
            int worn = bag[SlotOf("old_sword")].Wear, seeds = Owned("carrot_seeds");
            chest.Interact(player);
            yield return null;
            yield return null;
            Assert.IsTrue(player.IsLocked);
            Click(root.Q("storage-bag-" + SlotOf("old_sword")));
            Click(root.Q("storage-bag-" + SlotOf("carrot_seeds")), 1);
            Assert.AreEqual(0, Owned("old_sword"));
            Assert.AreEqual(seeds - 1, Owned("carrot_seeds"));
            Assert.AreEqual(worn, chest.Items[0].Wear);
            Assert.AreEqual(1, chest.Items[1].Count);
            if (folder != null) { yield return new WaitForSeconds(0.3f); yield return Shot(folder, "bau_janela"); }
            Click(root.Q("storage-chest-1"));
            Assert.AreEqual(seeds, Owned("carrot_seeds"));
            yield return Tap(Key.Escape);
            Assert.IsFalse(player.IsLocked);

            // o que é da história não se larga
            yield return Tap(Key.Tab);
            Click(BagSlot(SlotOf("watering_can")));
            Assert.AreEqual(DisplayStyle.None, root.Q("bag-drop").style.display.value);
            Click(BagSlot(SlotOf("watering_can")));

            // soltar três: caem no chão e só voltam depois que o herói se afasta
            Click(BagSlot(SlotOf("carrot_seeds")));
            Press(hud, "discard-more");
            Press(hud, "discard-more");
            yield return null;
            if (folder != null) { yield return new WaitForSeconds(0.2f); yield return Shot(folder, "mochila_soltar"); }
            Press(hud, "bag-drop");
            Assert.AreEqual(seeds - 3, Owned("carrot_seeds"));
            Assert.AreEqual(3, Loot.Left.Single().Stack.Count);

            // lixo: o primeiro clique só pergunta
            Press(hud, "bag-trash");
            Assert.AreEqual(seeds - 3, Owned("carrot_seeds"));
            Press(hud, "bag-trash");
            Assert.AreEqual(seeds - 4, Owned("carrot_seeds"));
            yield return Tap(Key.Tab);
            yield return new WaitForSeconds(0.8f);
            Assert.AreEqual(seeds - 4, Owned("carrot_seeds"), "ainda está em cima do que soltou");

            var data = JsonUtility.FromJson<SaveData>(JsonUtility.ToJson(saves.Capture()));
            Assert.AreEqual("old_sword", data.chest[0].item);
            Assert.AreEqual(worn, data.chest[0].wear);
            Assert.AreEqual(3, data.left.Single().slot.count);

            var spot = Loot.Left.Single().Place;
            if (folder != null) yield return Shot(folder, "item_no_chao");
            player.Teleport(spot + Vector2.down * 1.6f, Vector2.up);
            yield return new WaitForSeconds(0.2f);
            player.Teleport(spot + Vector2.down * 0.3f, Vector2.up);
            yield return new WaitForSeconds(0.2f);
            Assert.AreEqual(seeds - 1, Owned("carrot_seeds"));
            Assert.IsEmpty(Loot.Left);
        }

        /// <summary>O Thorne faz o baú com o material, e o herói põe, usa, salva e recolhe.</summary>
        [UnityTest, Timeout(300000)]
        public IEnumerator ThorneFazBauQueSeColoca()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Cena:telhado_pago", "ThorneFirstMeeting" }) player.Story.Add(mark);
            var catalog = Resources.FindObjectsOfTypeAll<ItemData>();
            ItemData Of(string id) => catalog.First(i => i.Id == id);
            var bag = player.Inventory.Items;
            IEnumerator Order(string line)
            {
                stageDirector.Play("bau_encomenda");
                for (float limit = Time.time + 20f; !stageDirector.IsAsking && Time.time < limit;) yield return Tap(Key.E);
                yield return Tap(Key.Digit1);
                yield return Finish(null, line);
            }
            yield return SetHour(10f);
            player.Teleport((Vector2)GameObject.Find("Thorne").transform.position + Vector2.down * 0.9f, Vector2.up);
            yield return null;
            yield return Order("Junta e volta");
            Assert.AreEqual(0, Owned("wooden_chest"));
            bag.Add(Of("wood"), 9);
            yield return Order("Falta o cobre");
            bag.Add(Of("copper_bar"), 2);
            yield return Order("Não range");
            Assert.AreEqual(1, Owned("wooden_chest"));
            Assert.AreEqual(1, Owned("wood"));
            Assert.AreEqual(0, Owned("copper_bar"));

            // fora de casa e do terreno não pode; na sala, só onde cabe
            var placed = UnityEngine.Object.FindFirstObjectByType<PlacedChests>();
            int slot = Enumerable.Range(0, bag.Capacity).First(i => !bag[i].IsEmpty && bag[i].Item.Id == "wooden_chest");
            bag.Move(slot, 7);
            player.Inventory.Select(7);
            Assert.IsFalse(placed.Place(), "no vilarejo não");
            Assert.IsTrue(stageDirector.TryPoint("c:100,232", out var room));
            player.Teleport(room, Vector2.left);
            yield return new WaitForSeconds(0.3f);
            yield return Tap(Key.F);
            Assert.AreEqual(1, placed.All.Count);
            Assert.AreEqual(0, Owned("wooden_chest"));
            var chest = placed.All[0];
            chest.Items.Add(Of("wood"), 5);
            Assert.IsFalse(placed.PickUp(chest), "com coisa dentro, não sai do lugar");
            var data = JsonUtility.FromJson<SaveData>(JsonUtility.ToJson(UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture()));
            Assert.AreEqual("wood", data.boxes.Single().slots[0].item);
            Assert.AreEqual(5, data.boxes[0].slots[0].count);
            yield return new WaitForSeconds(0.3f);
            if (folder != null) yield return Shot(folder, "bau_colocado");
            chest.Interact(player);
            yield return null;
            yield return null;
            if (folder != null) yield return Shot(folder, "bau_colocado_aberto");
            chest.Items.RemoveAt(0, 5);
            yield return Tap(Key.Escape);
            chest.Interact(player);
            yield return null;
            Press(UnityEngine.Object.FindFirstObjectByType<StorageWindow>(), "storage-pick");
            yield return null;
            Assert.IsEmpty(placed.All);
            Assert.AreEqual(1, Owned("wooden_chest"));
            Assert.IsFalse(player.IsLocked);
        }

        /// <summary>Toda fala de cena abre o retrato, com a expressão pedida, e a caixa sai da frente quando alguém anda.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator CenasMostramRetratoComExpressao()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            var stage = stageDirector.GetComponent<UIDocument>().rootVisualElement.Q("stage");
            var seen = new HashSet<string>();
            foreach (var scene in new[] { "recado_fim", "cap3_ambrose", "esconde_pedido", "colcha_fim" })
            {
                stageDirector.Play(scene);
                for (float limit = Time.time + 90f; stageDirector.IsPlaying && Time.time < limit;)
                {
                    if (stageDirector.IsAsking) { yield return Tap(Key.Digit1); continue; }
                    if (stageDirector.Line.Length > 0)
                    {
                        Assert.AreEqual(DisplayStyle.Flex, stage.resolvedStyle.display, "a fala aparece na caixa");
                        if (stageDirector.Portrait != null && seen.Add(stageDirector.Portrait.name) && folder != null)
                        {
                            yield return new WaitForSeconds(0.5f);
                            yield return Shot(folder, "retrato_" + stageDirector.Portrait.name);
                        }
                    }
                    yield return Tap(Key.E);
                }
                yield return new WaitForSeconds(0.6f);
                Assert.IsFalse(stageDirector.IsPlaying, scene);
                Assert.AreEqual(DisplayStyle.None, stage.resolvedStyle.display, scene);
                // o último E pode ter puxado conversa com quem ficou ao lado
                for (int i = 0; i < 20 && !player.CanAct; i++) yield return Tap(Key.E);
            }
            foreach (var name in new[] { "rowan", "garrick", "garrick_fechada", "ambrose", "ambrose_fechada", "miguel", "dalva_fechada", "dalva_feliz" }) CollectionAssert.Contains(seen, name);
        }

        /// <summary>O capítulo 4 em sequência: o favor, o segredo, a luz, o quarto que anda, a irmã, o fogo e a voz que some.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloQuatroDoFavorAVozQueSome([Values("ouvir", "quebrar")] string jar)
        {
            var folder = jar == "ouvir" ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Abre:mata", "Cena:mata_entrada", "Cena:trilha", "Cena:encontro", "Erva", "Cena:cura", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim", "Capitulo:4" }) player.Story.Add(mark);
            var combat = player.GetComponent<HeroCombat>();
            combat.Shelter(99999f);
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            var light = player.GetComponent<HeroLight>();
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            T Only<T>(string name = null) where T : MonoBehaviour => UnityEngine.Object.FindObjectsByType<T>(FindObjectsSortMode.None).First(x => name == null || x.name.Contains(name));
            IEnumerator Settle(string region)
            {
                for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
                Assert.AreEqual(region, loader.Loaded);
                yield return new WaitForSeconds(0.4f);
            }
            IEnumerator Free()
            {
                for (float limit = Time.time + 8f; !player.CanAct && Time.time < limit;) yield return null;
                yield return new WaitForSeconds(0.2f);
            }
            IEnumerator Shine()
            {
                combat.Vitals.Restore();
                for (float limit = Time.time + 12f; light.IsOn && Time.time < limit;) yield return null;
                yield return Tap(Key.V);
                Assert.IsTrue(light.IsOn, "a luz acende com V");
                yield return new WaitForSeconds(0.9f);
            }

            Assert.IsFalse(light.Knows, "ninguém ensinou ainda");
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Scene("a Morgana espera na cerca", ending(folder, "cap4_cerca"), "Vim cobrar a uma");
            player.Teleport(RegionGate.Between("vila", "mata").transform.position);
            yield return Settle("mata");
            player.Teleport(At("m:1728,960"), Vector2.up);
            yield return Scene("a prateleira vazia", ending(folder, "cap4_prateleira"), "Dezessete pessoas");
            player.Teleport(RegionGate.Between("mata", "vila").transform.position);
            for (float limit = Time.time + 25f; (loader.Loaded != null || loader.IsBusy) && Time.time < limit;) yield return null;
            yield return SetHour(10f);
            yield return Use("Garrick");
            yield return Use("Marina");
            yield return Use("Cecilia", ending(folder, "cap4_broa"), "BROA");
            RegionLoader.Travel("vila", "mata");
            yield return Settle("mata");
            stageDirector.Play("cap4_preco");
            for (float limit = Time.time + 90f; !stageDirector.IsAsking && Time.time < limit;) yield return Tap(Key.E);
            yield return Tap(Key.Digit2);
            yield return Finish();
            player.Story.Add("Cena:cap4_preco");
            Assert.AreEqual("lina", stageDirector.AnswerTo("segredo"));
            Assert.IsTrue(light.Knows);

            // sem a luz, só pedra
            player.Teleport(At("m:384,2572"), Vector2.up);
            yield return new WaitForSeconds(0.6f);
            Assert.IsFalse(player.Story.Has("Casas:porta"));
            var gate = PlaceDoor.Between("mata", "casas", "frente");
            Assert.IsNull(gate.HintFor(player));
            yield return Shine();
            Assert.IsTrue(player.Story.Has("Casas:porta"), "a luz mostrou a porta");
            if (folder != null) yield return Shot(folder, "cap4_porta");
            yield return Scene("a letra de criança", null, "da minha irmã");
            Assert.IsNotNull(gate.HintFor(player));
            gate.Interact(player);
            yield return Settle("casas");
            yield return Scene("o átrio", ending(folder, "cap4_atrio"), "Elas cuidam");

            // o quarto que anda: a folha muda de porta três vezes
            var rooms = Only<CureRooms>();
            CureDoor Door(int i) => UnityEngine.Object.FindObjectsByType<CureDoor>(FindObjectsSortMode.None).First(d => d.Door == i);
            CureDoor Exit(string room) => UnityEngine.Object.FindObjectsByType<CureDoor>(FindObjectsSortMode.None).First(d => d.Door < 0 && d.Room == room);
            Door(1).Interact(player);
            yield return Free();
            player.Teleport(At("h:1246,1240"), Vector2.up);
            if (folder != null) { yield return Shine(); yield return Shot(folder, "casas_botica"); }
            yield return Use("casas_frasco");
            for (float limit = Time.time + 20f; !stageDirector.IsAsking && stageDirector.IsPlaying && Time.time < limit;) yield return Tap(Key.E);
            if (stageDirector.IsAsking) yield return Tap(jar == "ouvir" ? Key.Digit1 : Key.Digit2);
            yield return Finish();
            Assert.IsNotNull(stageDirector.AnswerTo("frasco"));
            Exit("botica").Interact(player);
            yield return Free();
            var seen = new HashSet<int>();
            for (int turn = 1; turn <= 3; turn++)
            {
                int right = rooms.RightDoor;
                Assert.IsTrue(seen.Add(right), "ele trocou de porta");
                player.Teleport((Vector2)Door(right).transform.position + Vector2.down * 0.6f, Vector2.up);
                yield return Shine();
                Assert.IsTrue(UnityEngine.Object.FindObjectsByType<Revealed>(FindObjectsSortMode.None).Any(r => r.name == "marca_folha" && r.IsClear), "a folha aparece");
                if (folder != null && turn == 1) yield return Shot(folder, "casas_corredor");
                Door(right).Interact(player);
                yield return Free();
                Assert.AreEqual(turn, rooms.Found);
                if (folder != null && turn == 3) { yield return Shine(); yield return Shot(folder, "casas_vazias"); }
                Exit("vazias").Interact(player);
                yield return Free();
            }
            Assert.Greater(player.transform.position.x, At("h:3000,1300").x, "a saída deu no jardim");
            // um passo para dentro do jardim
            player.Teleport(At("h:3160,1300"), Vector2.up);
            yield return Scene("a irmã", ending(folder, "cap4_irma"), "Você emagreceu");
            Assert.AreEqual(1, Owned("ember_grimoire"));

            // as raízes só saem com fogo
            var way = Only<InnerStairs>("Garden Exit");
            Assert.IsNull(way.HintFor(player));
            if (folder != null) { player.Teleport(At("h:3150,1280"), Vector2.down); yield return new WaitForSeconds(0.4f); yield return Shot(folder, "casas_raizes"); }
            Burnable.Touch(DamageKind.Water, At("h:3104,1368"), 1f);
            yield return new WaitForSeconds(0.3f);
            Assert.IsFalse(player.Story.Has("Casas:raizes"));
            var bag = player.Inventory.Items;
            int book = Enumerable.Range(0, bag.Capacity).First(i => !bag[i].IsEmpty && bag[i].Item.Id == "ember_grimoire");
            bag.Move(book, 0);
            player.Inventory.Select(0);
            player.Teleport(At("h:3104,1270"), Vector2.down);
            combat.Vitals.Restore();
            yield return new WaitForSeconds(0.3f);
            yield return Tap(Key.J);
            for (float limit = Time.time + 6f; !player.Story.Has("Casas:raizes") && Time.time < limit;) yield return null;
            Assert.IsTrue(player.Story.Has("Casas:raizes"), "o fogo abriu o caminho");
            yield return Scene("a saída", null, "A gente volta");
            Assert.IsNotNull(way.HintFor(player));
            way.Interact(player);
            yield return Free();
            gate = PlaceDoor.Between("casas", "mata", "frente");
            gate.Interact(player);
            yield return Settle("mata");
            player.Teleport(At("m:1728,960"), Vector2.up);
            yield return Scene("a voz que some", ending(folder, "cap4_fim"), "A boca dela continua");
            Assert.IsTrue(player.Story.Has("Capitulo:5"));
            foreach (var id in new[] { "favor", "frascos", "pegada", "casas", "lado", "ninguem_fala" }) Assert.IsNull(GoalNow(id), id);

            static string ending(string where, string shot) => where == null ? null : shot;
        }

        /// <summary>Capítulo 5, missões 1 e 2: a folha por baixo da porta e os três pedaços da pedra redonda.</summary>
        [UnityTest, Timeout(400000)]
        public IEnumerator CapituloCincoDaFolhaAosTresPedacos([Values("casa", "fica")] string edith)
        {
            var folder = edith == "casa" ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            string Pic(string name) => folder == null ? null : name;
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim", "Cena:cap2_livro", "Cena:cap3_volta", "Escolha:edith=" + edith, "Capitulo:5" }) player.Story.Add(mark);
            StringAssert.Contains("Descansar", GoalNow("folha"));
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            int day = time.Clock.Day;
            GameObject.Find("Hero Bed").GetComponent<Bed>().Interact(player);
            yield return Scene("a folha por baixo da porta", Pic("cap5_folha"), "bonita de verdade");
            for (float limit = Time.time + 12f; !player.CanAct && Time.time < limit;) yield return null;
            Assert.AreEqual(day + 1, time.Clock.Day, "dormiu depois da cena");
            Assert.IsNull(GoalNow("folha"));

            yield return SetHour(15f);
            yield return Use("Ambrose");
            Assert.AreEqual(0, Owned("key_piece"), "o Ambrose é o último");
            yield return Use("Maelis", Pic("cap5_maelis"), "dois pedaços");
            Assert.AreEqual(1, Owned("key_piece"));
            Assert.IsNotNull(stageDirector.AnswerTo("nyra"));
            yield return Use("Edith", Pic("cap5_edith"), edith == "casa" ? "porta de casa" : "aonde você vai");
            Assert.AreEqual(2, Owned("key_piece"));
            StringAssert.Contains("Ambrose", GoalNow("pedacos"));
            yield return Use("Ambrose", Pic("cap5_ambrose"), "olhando da ponte");
            Assert.AreEqual(3, Owned("key_piece"));
            Assert.IsNull(GoalNow("pedacos"));
        }

        /// <summary>Capítulo 5, missão 4: o aro da pedra, o martelo a dois, o gancho torto e o que o Garrick consegue dizer.</summary>
        [UnityTest, Timeout(600000)]
        public IEnumerator DiaDeFerraria([Values("falar", "balde", "primeira")] string pride)
        {
            var folder = pride == "falar" ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            string Pic(string name) => folder == null ? null : name;
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim", "Cena:cap2_livro", "Cena:cap3_volto", "Cena:cap4_fim", "Capitulo:5", "Cena:cap5_folha", "Cena:cap5_maelis", "Cena:cap5_edith", "Cena:cap5_ambrose", "Cena:sopa_ideia", "Cena:sopa_dalva", "Cena:sopa_bento", "Cena:sopa_cecilia", "Cena:sopa_panela", "GarrickFirstMeeting", "RowanFirstMeeting", "HazelFirstMeeting" }) player.Story.Add(mark);
            player.Inventory.Items.Add(Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "key_piece"), 3);
            var hook = UnityEngine.Object.FindObjectsByType<SpriteRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None).First(r => r.name == "Rowan Hook");
            Assert.IsFalse(hook.gameObject.activeInHierarchy && hook.enabled, "o gancho ainda não existe");
            yield return SetHour(9.5f);
            StringAssert.Contains("Garrick", GoalNow("ferraria"));
            yield return Use("Garrick", Pic("ferraria_pedido"), "De porta eu entendo");
            Assert.AreEqual(0, Owned("key_piece"));
            StringAssert.Contains("Rowan", GoalNow("ferraria"));
            yield return Use("Rowan", Pic("ferraria_rowan"), "vive no chão");

            HammerGame.PlaysItself = true;
            var smith = GameObject.Find("Garrick").GetComponent<DialogueTrigger>();
            player.Teleport((Vector2)smith.transform.position + Vector2.down * 0.8f, Vector2.up);
            yield return null;
            smith.Interact(player);
            var key = pride switch { "falar" => Key.Digit1, "balde" => Key.Digit2, _ => Key.Digit3 };
            var wanted = new Queue<(string line, string shot)>(new[] { ("5", "ferraria_martelo"), ("a mão dele fecha", "ferraria_gancho"), ("mais bonita", "ferraria_orgulho"), ("A lã fica", "ferraria_la") });
            for (float limit = Time.time + 240f; (stageDirector.IsPlaying || !player.CanAct) && Time.time < limit;)
            {
                if (wanted.Count > 0 && (wanted.Peek().line == "5" ? stageDirector.Line == "5" : stageDirector.Line.Contains(wanted.Peek().line)))
                {
                    var (_, shot) = wanted.Dequeue();
                    // no martelo, a foto é do anel da batida seguinte, ainda se fechando
                    yield return new WaitForSeconds(shot == "ferraria_martelo" ? 0.75f : 1f);
                    if (shot != "ferraria_la") Assert.IsFalse(hook.gameObject.activeInHierarchy && hook.enabled, "o gancho só aparece quando a Hazel pendura a lã");
                    if (folder != null) yield return Shot(folder, shot);
                }
                if (stageDirector.IsAsking) yield return Tap(key);
                else if (int.TryParse(stageDirector.Line, out int _)) yield return null;
                else yield return Tap(Key.Enter);
            }
            HammerGame.PlaysItself = false;
            Assert.IsEmpty(wanted.Select(w => w.line), "faltou uma fala");
            Assert.IsTrue(player.Story.Has("Martelo:bom"), "bateu no tempo");
            Assert.AreEqual(pride, stageDirector.AnswerTo("orgulho"));
            Assert.AreEqual(1, Owned("round_key"));
            Assert.IsNull(GoalNow("ferraria"));
            Assert.IsTrue(hook.gameObject.activeInHierarchy && hook.enabled, "o gancho ficou na parede");
            if (folder != null) yield return Shot(folder, "ferraria_parede");
        }

        /// <summary>Capítulo 5, missão 5: a pedra no círculo, os anéis, a tinta que não mente, o piso que cede, os sinos e o fecho.</summary>
        [UnityTest, Timeout(600000)]
        public IEnumerator OsJardinsDePedra([Values("ouvir", "quebrar")] string jar)
        {
            var folder = jar == "ouvir" ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Abre:mata", "Cena:pao_fim", "Cena:cap2_livro", "Cena:cap3_volto", "Cena:cap4_fim", "Capitulo:5", "Cena:cap5_folha", "Cena:cap5_maelis", "Cena:cap5_edith", "Cena:cap5_ambrose", "Cena:sopa_ideia", "Cena:sopa_dalva", "Cena:sopa_bento", "Cena:sopa_cecilia", "Cena:sopa_panela", "Cena:ferraria_pedido", "Cena:ferraria_rowan", "Cena:ferraria_dia", "GarrickFirstMeeting", "RowanFirstMeeting", "HazelFirstMeeting", "Escolha:frasco=" + jar }) player.Story.Add(mark);
            player.Inventory.Items.Add(Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "round_key"), 1);
            player.GetComponent<HeroCombat>().Shelter(99999f);
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            Vector2 At(float x, float y) => stageDirector.TryPoint(FormattableString.Invariant($"j:{x},{y}"), out var point) ? point : throw new ArgumentException();
            Vector2 Ring(float r, float angle) => At(704f + r * Mathf.Cos(angle * Mathf.Deg2Rad), 700f + r * Mathf.Sin(angle * Mathf.Deg2Rad));
            T Only<T>(string name) where T : MonoBehaviour => UnityEngine.Object.FindObjectsByType<T>(FindObjectsSortMode.None).First(x => x.name.Contains(name));
            IEnumerator Settle(string region)
            {
                for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
                Assert.AreEqual(region, loader.Loaded);
                yield return new WaitForSeconds(0.4f);
            }
            IEnumerator Watch(string scene, params (string line, string shot)[] shots)
            {
                for (float limit = Time.time + 8f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
                var wanted = new Queue<(string line, string shot)>(shots);
                for (float limit = Time.time + 150f; (stageDirector.IsPlaying || !player.CanAct) && Time.time < limit;)
                {
                    if (wanted.Count > 0 && stageDirector.Line.Contains(wanted.Peek().line))
                    {
                        var (_, shot) = wanted.Dequeue();
                        yield return new WaitForSeconds(1f);
                        if (folder != null) yield return Shot(folder, shot);
                    }
                    yield return Tap(stageDirector.IsAsking ? Key.Digit1 : Key.Enter);
                }
                Assert.IsTrue(player.Story.Has("Cena:" + scene), scene);
                Assert.IsEmpty(wanted.Select(w => w.line), scene + ": faltou uma fala");
            }

            yield return SetHour(9.5f);
            StringAssert.Contains("Garrick", GoalNow("jardins"));
            yield return Use("Garrick", folder == null ? null : "jardins_chamar", "DUAS marmitas");
            player.Teleport(RegionGate.Between("vila", "mata").transform.position);
            yield return Settle("mata");
            foreach (var enemy in Enemy.Alive.Where(e => e.transform.position.x > 500f).ToArray()) enemy.gameObject.SetActive(false);
            Assert.IsNull(PlaceDoor.Between("mata", "jardins", "frente").HintFor(player), "a escada ainda não existe");
            var slot = Only<MachineLever>("Garden Slot");
            Assert.IsTrue(WayFinder.IsFree((Vector2)slot.transform.position + Vector2.down * 0.5f), "dá para chegar ao altar");
            player.Teleport((Vector2)slot.transform.position + Vector2.down * 0.5f, Vector2.up);
            Assert.Less(Vector2.Distance(GameObject.Find("Garrick").transform.position, player.transform.position), 5f, "o Garrick espera nas pedras");
            slot.Interact(player);
            Assert.AreEqual(0, Owned("round_key"));
            yield return Watch("jardins_porta", ("passa óleo", "jardins_escada"));
            PlaceDoor.Between("mata", "jardins", "frente").Interact(player);
            yield return Settle("jardins");
            foreach (var enemy in Enemy.Alive.Where(e => e.transform.position.x > 500f).ToArray()) enemy.gameObject.SetActive(false);
            yield return Watch("jardins_boa_tarde", ("Educação", "jardins_boa_tarde"));

            // o caminho inteiro é ligado, e a porta do sul fica fechada
            var south = Only<MachineLever>("South Door Lever");
            Assert.IsFalse(WayFinder.IsFree(At(704f, 1118f)), "a porta do sul barra");
            foreach (var (from, to) in new[] { (Ring(478f, 90f), Ring(478f, 20f)), (Ring(478f, 20f), Ring(478f, 290f)), (Ring(478f, 290f), Ring(478f, 200f)), (Ring(478f, 200f), Ring(478f, 137f)), (Ring(478f, 137f), Ring(282f, 137f)), (Ring(282f, 137f), Ring(282f, 215f)), (Ring(282f, 215f), Ring(282f, 285f)), (Ring(314f, 285f), Ring(314f, 340f)), (Ring(282f, 345f), Ring(282f, 47f)), (Ring(282f, 47f), Ring(100f, 47f)), (Ring(282f, 47f), Ring(282f, 88f)) })
            {
                var here = Free(from);
                var way = WayFinder.Route(here, Free(to));
                foreach (var point in way)
                {
                    for (float k = 0f; k <= 1f; k += 0.1f) Assert.IsTrue(WayFinder.IsFree(Vector2.Lerp(here, point, k)), $"o caminho fecha perto de {Vector2.Lerp(here, point, k) - At(0f, 0f)}");
                    here = point;
                }
            }
            Vector2 Free(Vector2 point)
            {
                for (float r = 0f; r < 1.5f; r += 0.1f)
                    for (int k = 0; k < 12; k++)
                    {
                        var p = point + new Vector2(Mathf.Cos(k * Mathf.PI / 6f), Mathf.Sin(k * Mathf.PI / 6f)) * r;
                        if (WayFinder.IsFree(p)) return p;
                    }
                return point;
            }
            if (folder != null)
                foreach (var (name, place) in new[] { ("fungo", Ring(478f, 58f)), ("anel", Ring(478f, 318f)), ("bau", Ring(500f, 225f)), ("piso", Ring(262f, 286f)) })
                {
                    player.Teleport(Free(place), Vector2.up);
                    yield return new WaitForSeconds(3f);
                    yield return Shot(folder, "jardins_" + name);
                }

            // o meio do piso cede, e a beira de fora aguenta
            var floor = Only<FallingFloor>("Falling Floor");
            Assert.IsTrue(floor.Holds(Ring(314f, 315f)));
            Assert.IsFalse(floor.Holds(Ring(265f, 315f)));
            player.Teleport(Ring(265f, 315f), Vector2.right);
            for (float limit = Time.time + 5f; (player.CanAct && !floor.Holds(player.transform.position)) && Time.time < limit;) yield return null;
            for (float limit = Time.time + 5f; !player.CanAct && Time.time < limit;) yield return null;
            Assert.IsTrue(floor.Holds(player.transform.position), "quem cai volta ao começo do trecho");

            // a porta por dentro vira atalho
            player.Teleport((Vector2)south.transform.position + Vector2.up * 0.4f, Vector2.down);
            yield return new WaitForSeconds(0.3f);
            south.Interact(player);
            yield return null;
            Assert.IsTrue(WayFinder.IsFree(At(704f, 1118f)), "a porta do sul abriu");

            var first = Only<ElfBell>("jardins_1");
            var last = Only<ElfBell>("jardins_2");
            first.Interact(player);
            Assert.AreEqual("Tocar", first.HintFor(player));
            player.Teleport((Vector2)last.transform.position + Vector2.down * 0.7f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            last.Interact(player);
            yield return Watch("jardins_tranca", ("a mão encaixa", "jardins_fecho"), (jar == "ouvir" ? "não dorme" : "pergunto pra quê", "jardins_garrick"));
            Assert.IsNull(GoalNow("jardins"));

            // missão 6: a marmita, as damas e a manta. O dia vira lá embaixo
            StringAssert.Contains("marmita", GoalNow("fogo"));
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            int day = time.Clock.Day;
            player.Teleport((Vector2)GameObject.Find("Garrick").transform.position + Vector2.down * 0.8f, Vector2.up);
            yield return new WaitForSeconds(0.4f);
            GameObject.Find("Garrick").GetComponent<DialogueTrigger>().Interact(player);
            yield return Watch("fogo", ("Dezesseis anos", "fogo_marmita"), ("a palma da mão", "fogo_manta"), ("dorme sentado", "fogo_sono"));
            Assert.AreEqual(day + 1, time.Clock.Day, "amanheceu");
            StringAssert.Contains("Rowan", GoalNow("fogo"));
            last.Interact(player);
            yield return new WaitForSeconds(1.5f);
            Assert.Less(Vector2.Distance(player.transform.position, first.transform.position), 2f, "um sino leva ao outro");
            PlaceDoor.Between("jardins", "mata", "frente").Interact(player);
            yield return Settle("mata");
            Assert.IsTrue(WayFinder.IsFree(player.transform.position), "sai em chão livre");
            player.Teleport(RegionGate.Between("mata", "vila").transform.position);
            for (float limit = Time.time + 25f; (loader.Loaded != null || loader.IsBusy) && Time.time < limit;) yield return null;
            yield return SetHour(9.5f);
            yield return Use("Rowan", folder == null ? null : "fogo_volta", "do tamanho");
            Assert.IsNull(GoalNow("fogo"));
        }

        /// <summary>Capítulo 5, missões 7 a 9: o corredor em que o som some, o aniversário da Clara e os registros.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator DoSilencioAoArquivo()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Abre:mata", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim", "Cena:cap2_livro", "Cena:cap3_volto", "Cena:cap4_fim", "Capitulo:5", "Cena:cap5_folha", "Cena:cap5_maelis", "Cena:cap5_edith", "Cena:cap5_ambrose", "Cena:sopa_ideia", "Cena:sopa_dalva", "Cena:sopa_bento", "Cena:sopa_cecilia", "Cena:sopa_panela", "Cena:ferraria_pedido", "Cena:ferraria_rowan", "Cena:ferraria_dia", "Cena:jardins_chamar", "Jardins:porta", "Cena:jardins_porta", "Cena:jardins_boa_tarde", "Sino:jardins_1", "Sino:jardins_2", "Cena:jardins_tranca", "Cena:fogo", "Cena:fogo_volta", "GarrickFirstMeeting", "RowanFirstMeeting", "HazelFirstMeeting", "MarinaFirstMeeting", "MiguelFirstMeeting", "ClaraFirstMeeting", "LinaFirstMeeting", "ThorneFirstMeeting" }) player.Story.Add(mark);
            player.GetComponent<HeroCombat>().Shelter(99999f);
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            IEnumerator Settle(string region)
            {
                for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
                Assert.AreEqual(region, loader.Loaded);
                yield return new WaitForSeconds(0.4f);
            }
            IEnumerator Watch(string scene, Key answer, params (string line, string shot)[] shots)
            {
                for (float limit = Time.time + 8f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
                var wanted = new Queue<(string line, string shot)>(shots);
                for (float limit = Time.time + 240f; (stageDirector.IsPlaying || !player.CanAct) && Time.time < limit;)
                {
                    if (wanted.Count > 0 && stageDirector.Line.Contains(wanted.Peek().line))
                    {
                        var (_, shot) = wanted.Dequeue();
                        yield return new WaitForSeconds(1f);
                        if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, shot);
                    }
                    yield return Tap(stageDirector.IsAsking ? answer : Key.Enter);
                }
                Assert.IsTrue(player.Story.Has("Cena:" + scene), scene);
                Assert.IsEmpty(wanted.Select(w => w.line), scene + ": faltou uma fala");
            }
            IEnumerator Read(string text, string scene, Key answer, params (string line, string shot)[] shots)
            {
                var spot = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == text);
                Vector2 near = (Vector2)spot.transform.position + Vector2.down * 0.6f;
                Assert.IsTrue(WayFinder.IsFree(near), text + ": dá para chegar perto");
                player.Teleport(near, Vector2.up);
                yield return new WaitForSeconds(0.3f);
                spot.Interact(player);
                yield return Watch(scene, answer, shots);
            }

            // missão 7
            yield return SetHour(9.5f);
            yield return Use("Garrick", "silencio_chamar", "do lado de fora");
            player.Teleport(RegionGate.Between("vila", "mata").transform.position);
            yield return Settle("mata");
            PlaceDoor.Between("mata", "jardins", "frente").Interact(player);
            yield return Settle("jardins");
            foreach (var enemy in Enemy.Alive.Where(e => e.transform.position.x > 500f).ToArray()) enemy.gameObject.SetActive(false);
            var gate = PlaceDoor.Between("jardins", "arquivo", "fecho");
            Assert.IsNull(gate.HintFor(player), "o fecho ainda está fechado");
            player.Teleport(At("j:704,640"), Vector2.up);
            yield return Watch("silencio_fecho", Key.Digit1, ("Abriu mais fácil", "silencio_fecho"));
            gate.Interact(player);
            yield return Settle("arquivo");
            var hush = UnityEngine.Object.FindObjectsByType<Hush>(FindObjectsSortMode.None).First(h => h.name == "Hush Hall");
            player.Teleport(At("q:688,1440"), Vector2.up);
            yield return new WaitForSeconds(0.5f);
            Assert.IsFalse(hush.IsSilent, "começa com som");
            for (float limit = Time.time + 8f; !hush.IsSilent && Time.time < limit;) yield return null;
            Assert.IsTrue(hush.IsSilent && EnchantedVale.Sound.SoundPlayer.Muted, "o som some");
            Vector2 still = player.transform.position;
            yield return new WaitForSeconds(1f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "silencio_parado");
            for (float limit = Time.time + 6f; hush.IsSilent && Time.time < limit;) yield return null;
            Assert.IsFalse(EnchantedVale.Sound.SoundPlayer.Muted, "o som volta");
            Assert.Less(Vector2.Distance(still, player.transform.position), 0.1f, "quem para não é achado");
            for (float limit = Time.time + 8f; !hush.IsSilent && Time.time < limit;) yield return null;
            Hold(Key.W);
            yield return new WaitForSeconds(0.9f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "silencio_tinta");
            for (float limit = Time.time + 4f; player.CanAct && Time.time < limit;) yield return null;
            Hold();
            for (float limit = Time.time + 4f; !player.CanAct && Time.time < limit;) yield return null;
            Assert.Less(Vector2.Distance(player.transform.position, At("q:688,1610")), 1.2f, "quem anda no silêncio volta ao começo");
            player.Teleport(At("q:688,960"), Vector2.up);
            yield return Watch("silencio_mesa", Key.Digit1, ("eu falei alto", "silencio_mesa"));
            Assert.IsFalse(EnchantedVale.Sound.SoundPlayer.Muted, "fora do corredor, há som");
            Assert.IsNull(GoalNow("silencio"));
            Assert.IsFalse(WayFinder.IsFree(At("q:688,826")), "o salão ainda está fechado");

            // missão 8
            player.Teleport(At("a:42,44"), Vector2.up);
            for (float limit = Time.time + 25f; (loader.Loaded != null || loader.IsBusy) && Time.time < limit;) yield return null;
            yield return SetHour(9.5f);
            yield return Watch("ani_convite", Key.Digit1, ("QUEM CONTOU", "ani_convite"));
            yield return Use("Marina", "ani_bolo", "BOLO ficar em pé");
            yield return Use("Miguel", "ani_miguel", "quero um sapo");
            yield return Use("Lina", "ani_lina", "afunda o papel");
            yield return Use("Thorne", "ani_thorne", "Escrevi fundo");
            Assert.AreEqual(1, Owned("wooden_dog"));
            yield return SetHour(15f);
            player.Teleport(At("a:42,44"), Vector2.up);
            yield return Watch("ani_festa", Key.Digit2, ("Cada um em um tom", "ani_canta"), ("É o Biscoito", "ani_biscoito"), ("pisa no pé", "ani_danca"));
            Assert.AreEqual(0, Owned("wooden_dog"));
            Assert.AreEqual("gancho", stageDirector.AnswerTo("lembranca"));
            Assert.IsNull(GoalNow("aniversario"));

            // missão 9
            RegionLoader.Travel("jardins", "arquivo", "fecho");
            yield return Settle("arquivo");
            player.Teleport(At("q:688,960"), Vector2.up);
            yield return Watch("arq_entrega", Key.Digit1, ("saído da bigorna", "arq_entrega"));
            Assert.IsTrue(WayFinder.IsFree(At("q:688,800")), "o salão abriu");
            if (!string.IsNullOrEmpty(folder)) { player.Teleport(At("q:688,560"), Vector2.up); yield return new WaitForSeconds(0.6f); yield return Shot(folder, "arq_salao"); }
            yield return Read("arquivo_nascimentos", "arq_nascimentos", Key.Digit1);
            yield return Read("arquivo_partidas", "arq_partidas", Key.Digit1, ("tanta tia", "arq_partidas"));
            yield return Read("arquivo_elfos", "arq_elfos", Key.Digit1);
            yield return Read("arquivo_certidoes", "arq_metrius", Key.Digit1, ("noite de chuva", "arq_certidoes"), ("Meu nome é Metrius", "arq_metrius"));
            StringAssert.Contains("certidões", GoalNow("arquivo"));
        }

        /// <summary>O que já aconteceu quando o capítulo 6 começa.</summary>
        static readonly string[] UntilChapterSix = { "FatherPhoto", "primeira_manha", "Lugar:vila", "Abre:mata", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim", "Cena:cap2_livro", "Cena:cap3_volto", "Cena:cap4_fim", "Capitulo:5", "Cena:cap5_ambrose", "Cena:cap5_folha", "Cena:sopa_ideia", "Cena:sopa_dalva", "Cena:sopa_bento", "Cena:sopa_cecilia", "Cena:sopa_panela", "Cena:noite_tres", "Cena:noite_dente", "Cena:noite_voz", "Cena:ferraria_pedido", "Cena:ferraria_rowan", "Cena:ferraria_dia", "GanchoDoRowan", "Escolha:orgulho=falar", "Escolha:frasco=ouvir", "Cena:jardins_chamar", "Cena:jardins_porta", "Cena:jardins_tranca", "Cena:fogo", "Cena:fogo_volta", "Cena:silencio_chamar", "Cena:silencio_fecho", "Cena:silencio_mesa", "Cena:ani_convite", "Cena:ani_bolo", "Cena:ani_miguel", "Cena:ani_lina", "Cena:ani_thorne", "Cena:ani_festa", "Cena:arq_entrega", "Cena:arq_nascimentos", "Cena:arq_partidas", "Cena:arq_elfos", "Cena:arq_metrius", "Certidoes", "Cena:sil_pegar", "Metrius:vencido", "Cena:sil_coroa", "Cena:sil_casa", "Capitulo:6", "GarrickFirstMeeting", "RowanFirstMeeting", "HazelFirstMeeting", "MarinaFirstMeeting", "MiguelFirstMeeting", "LinaFirstMeeting", "ThorneFirstMeeting", "CeciliaFirstMeeting", "BentoFirstMeeting", "EleanorFirstMeeting", "MorganaFirstMeeting", "SebastiaoFirstMeeting" };

        /// <summary>Capítulo 6, missões 5 e 6: a cerca, a vila vazia, as três casas, a rede e a chave do porto.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloSeisLago([Values("estrada", "porto")] string part)
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(new[] { "Cena:bil_praca", "Cena:bil_cecilia", "Cena:bil_bento", "Cena:bil_eleanor", "Bilhetes", "Cena:bil_morgana", "Cena:cham_escada", "Cena:cham_telhado", "Cena:pla_chegada", "Cena:pla_cha", "Cena:pla_sebastiao", "Cena:pla_desenho", "Cena:pla_fim", "Cena:tra_garrick", "Cena:tra_rowan", "Cena:tra_ferraria" })) player.Story.Add(mark);
            player.GetComponent<HeroCombat>().Shelter(99999f);
            HammerGame.PlaysItself = true;
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            IEnumerator Settle(string region)
            {
                for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
                Assert.AreEqual(region, loader.Loaded);
                yield return new WaitForSeconds(0.4f);
            }
            IEnumerator Watch(string scene, params (string line, string shot)[] shots)
            {
                for (float limit = Time.time + 8f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
                var wanted = new Queue<(string line, string shot)>(shots);
                for (float limit = Time.time + 240f; (stageDirector.IsPlaying || !player.CanAct) && Time.time < limit;)
                {
                    if (wanted.Count > 0 && stageDirector.Line.Contains(wanted.Peek().line))
                    {
                        var (_, shot) = wanted.Dequeue();
                        yield return new WaitForSeconds(1f);
                        if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, shot);
                    }
                    yield return Tap(stageDirector.IsAsking ? Key.Digit1 : Key.Enter);
                }
                Assert.IsTrue(player.Story.Has("Cena:" + scene), scene);
                Assert.IsEmpty(wanted.Select(w => w.line), scene + ": faltou uma fala");
            }

            yield return SetHour(9f);
            if (part == "porto")
            {
                foreach (var mark in new[] { "Cena:est_marina", "Cena:est_cerca", "Abre:lago", "Cena:est_vista", "Cena:est_boias", "Cena:est_remos", "Cena:est_rede", "Voltaram", "Cena:est_ponta", "Cena:red_otavio", "Cena:red_pesca", "Cena:red_almoco", "ChaveDoPorto" }) player.Story.Add(mark);
                player.Teleport(RegionGate.Between("vale", "lago").transform.position);
                yield return Settle("lago");
                yield return Port();
                yield break;
            }

            // a cerca
            StringAssert.Contains("Marina", GoalNow("estrada"));
            var marina = GameObject.Find("Marina").GetComponent<DialogueTrigger>();
            player.Teleport((Vector2)marina.transform.position + Vector2.down * 0.8f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            marina.Interact(player);
            yield return Watch("est_marina", ("ferro no fundo", "est_marina"));
            player.Teleport(At("v:35,23"), Vector2.down);
            yield return Watch("est_cerca", ("Este ano, eu", "est_cerca"));
            Assert.IsTrue(player.Story.Has("Abre:lago"));

            // a vila
            player.Teleport(RegionGate.Between("vale", "lago").transform.position);
            yield return Settle("lago");
            player.Teleport(At("l:1920,600"), Vector2.down);
            yield return Watch("est_vista", ("Cadê todo mundo", "est_vista"), ("quarta anterior", "est_ofelia"));
            foreach (var (via, text, scene, line) in new[] { ("boias", "lc_mesa", "est_boias", "Três criaram limo"), ("remos", "lc_riscos", "est_remos", "Noite 28"), ("rede", "lc_lista", "est_rede", "por pena") })
            {
                var door = PlaceDoor.Between("lago", "lagocasas", via);
                Assert.IsTrue(WayFinder.IsFree(door.Arrival), via + ": sai em chão livre");
                Assert.IsTrue(Enumerable.Range(0, 16).Any(i => WayFinder.IsFree(door.Position + new Vector2(Mathf.Cos(i * Mathf.PI / 8f), Mathf.Sin(i * Mathf.PI / 8f)) * 0.8f)), via + ": dá para chegar à porta");
                door.Interact(player);
                yield return Settle("lagocasas");
                Assert.IsNull(PlaceDoor.Between("lago", "lagocasas", "ponta"));
                var thing = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == text);
                player.Teleport((Vector2)thing.transform.position + Vector2.down * 0.55f, Vector2.up);
                yield return new WaitForSeconds(0.4f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "casa_" + via);
                thing.Interact(player);
                yield return Watch(scene, (line, scene));
                PlaceDoor.Between("lagocasas", "lago", via).Interact(player);
                yield return Settle("lago");
            }
            StringAssert.Contains("Escrever", GoalNow("estrada"));
            player.Story.Add("Voltaram");
            player.Story.Add("Escolha:voltaram=rosto");
            Assert.IsNull(PlaceDoor.Between("lago", "lagocasas", "ponta").HintFor(player), "a casa da ponta continua trancada");
            player.Teleport(At("l:1034,2370"), Vector2.up);
            yield return Watch("est_ponta", ("Tem um frasco vazio", "est_ponta"));
            Assert.IsNull(GoalNow("estrada"));

            // a rede
            player.Teleport(At("l:3060,1500"), Vector2.up);
            yield return Watch("red_otavio", ("Meu martelo", "red_otavio"));
            player.Teleport(At("l:2640,1456"), Vector2.left);
            yield return Watch("red_pesca", ("Olha ISSO", "red_pesca"));
            Assert.IsTrue(player.Story.Has("Rede:boa"));
            player.Teleport(At("l:3008,1380"), Vector2.up);
            yield return Watch("red_almoco", ("voltavam com cinco", "red_almoco"), ("mão direita", "red_irmao"));
            Assert.IsTrue(player.Story.Has("ChaveDoPorto"));
            Assert.IsNull(GoalNow("rede"));

            // missão 7: o porto e as três alturas da água
            IEnumerator Port()
            {
            player.Teleport(At("l:1940,2620"), Vector2.up);
            yield return Watch("por_porta", ("Se eu escutar ele", "por_porta"));
            PlaceDoor.Between("lago", "porto", "porto").Interact(player);
            yield return Settle("porto");
            var water = UnityEngine.Object.FindFirstObjectByType<PortWater>();
            bool Dry(float x, float y) => WayFinder.IsFree(At(FormattableString.Invariant($"o:{x},{y}")));
            IEnumerator Use(string name)
            {
                var spot = GameObject.Find(name);
                player.Teleport((Vector2)spot.transform.position + Vector2.down * 0.4f, Vector2.up);
                yield return new WaitForSeconds(0.2f);
                spot.GetComponent<IInteractable>().Interact(player);
                yield return new WaitForSeconds(0.3f);
                for (float limit = Time.time + 6f; water.IsMoving && Time.time < limit;) yield return null;
                yield return new WaitForFixedUpdate();
            }
            IEnumerator Look(string name, float x, float y)
            {
                player.Teleport(At(FormattableString.Invariant($"o:{x},{y}")), Vector2.down);
                yield return new WaitForSeconds(0.4f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, name);
            }
            Assert.AreEqual(2, water.Level);
            Assert.IsTrue(Dry(796, 226) && Dry(712, 226) && Dry(880, 226), "alta: a jangada de cima liga os patamares");
            Assert.IsFalse(Dry(200, 500) || Dry(900, 560) || Dry(570, 780), "alta: o resto está coberto");
            yield return Look("porto_alta", 796, 226);
            yield return Use("Wheel roda1");
            Assert.AreEqual(2, water.Level, "sem a manivela, nada");
            yield return Use("Crank");
            yield return Use("Wheel roda1");
            Assert.AreEqual(1, water.Level);
            Assert.IsFalse(Dry(712, 226) || Dry(570, 780), "média: a jangada de cima desceu, e o chão continua coberto");
            Assert.IsTrue(Dry(200, 500) && Dry(570, 512) && Dry(440, 512) && Dry(700, 512) && Dry(900, 560), "média: a arcada, a outra jangada e o armazém");
            yield return Look("porto_media", 420, 512);
            var shelf = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == "porto_prateleira");
            player.Teleport((Vector2)shelf.transform.position + Vector2.down * 0.5f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            shelf.Interact(player);
            yield return Watch("por_frascos", ("todas juntas", "por_frascos"));
            yield return Use("Grate Lever");
            yield return Use("Wheel roda2");
            Assert.AreEqual(0, water.Level);
            Assert.IsTrue(player.Story.Has("Porto:agua_baixa"));
            Assert.IsTrue(Dry(570, 780) && Dry(240, 640) && Dry(576, 940), "baixa: o chão, a escada e a passagem da grade");
            Assert.IsFalse(Dry(440, 512), "baixa: a jangada de baixo também desceu");
            yield return Look("porto_baixa", 576, 720);
            player.Teleport(At("o:576,1080"), Vector2.up);
            yield return Watch("por_mulher", ("Eu moro onde deixam", "por_mulher"), ("Então por que ficou", "por_triste"), ("Doce", "por_doce"));
            Assert.IsTrue(player.Story.Has("Escolha:falta=verdade"));
            PlaceDoor.Between("porto", "lago", "porto").Interact(player);
            yield return Settle("lago");
            player.Teleport(At("l:1940,2600"), Vector2.up);
            yield return Watch("por_fim", ("roí as DEZ", "por_fim"), ("a pé até a ilhota", "por_ilhota"));
            Assert.IsNull(GoalNow("porto"));
            Assert.IsTrue(WayFinder.IsFree(At("l:1856,1568")), "o lago baixou do lado de fora");
            }
        }

        static readonly string[] UntilThePort = { "Cena:bil_praca", "Cena:bil_cecilia", "Cena:bil_bento", "Cena:bil_eleanor", "Bilhetes", "Cena:bil_morgana", "Cena:cham_escada", "Cena:cham_telhado", "Cena:pla_chegada", "Cena:pla_cha", "Cena:pla_sebastiao", "Cena:pla_desenho", "Cena:pla_fim", "Cena:tra_garrick", "Cena:tra_rowan", "Cena:tra_ferraria", "Cena:est_marina", "Cena:est_cerca", "Abre:lago", "Cena:est_vista", "Cena:est_boias", "Cena:est_remos", "Cena:est_rede", "Voltaram", "Cena:est_ponta", "Cena:red_otavio", "Cena:red_pesca", "Cena:red_almoco", "ChaveDoPorto", "Cena:por_porta", "Cena:por_frascos", "Porto:roda1", "Porto:agua_baixa", "Porto:grade", "Cena:por_mulher", "Cena:por_fim" };

        Vector2 InScene(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);

        /// <summary>Espera a cena começar, passa as falas, responde e fotografa as linhas pedidas.</summary>
        IEnumerator WatchScene(string folder, string scene, Key answer, params (string line, string shot)[] shots)
        {
            for (float limit = Time.time + 10f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
            var wanted = new Queue<(string line, string shot)>(shots);
            for (float limit = Time.time + 260f; (stageDirector.IsPlaying || !player.CanAct) && Time.time < limit;)
            {
                if (wanted.Count > 0 && stageDirector.Line.Contains(wanted.Peek().line))
                {
                    var (_, shot) = wanted.Dequeue();
                    yield return new WaitForSeconds(1f);
                    if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, shot);
                }
                yield return Tap(stageDirector.IsAsking ? answer : Key.Enter);
            }
            Assert.IsTrue(player.Story.Has("Cena:" + scene), scene);
            Assert.IsEmpty(wanted.Select(w => w.line), scene + ": faltou uma fala");
        }

        IEnumerator SettleIn(string region)
        {
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
            Assert.AreEqual(region, loader.Loaded);
            yield return new WaitForSeconds(0.4f);
        }

        IEnumerator TalkTo(string who)
        {
            var person = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == who); // o móvel pode ter o mesmo nome
            player.Teleport((Vector2)person.transform.position + Vector2.down * 0.8f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            person.Interact(player);
        }

        /// <summary>Capítulo 6, missão 8: as três assinaturas, a raiva do Otávio e o registro da água.</summary>
        [UnityTest, Timeout(600000)]
        public IEnumerator CapituloSeisAAssinatura()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(UntilThePort)) player.Story.Add(mark);
            yield return SetHour(18.5f);
            StringAssert.Contains("clínica", GoalNow("assinatura"));
            PlaceDoor.Between("vila", "clinica", "frente").Interact(player);
            yield return SettleIn("clinica");
            yield return WatchScene(folder, "ass_mesa", Key.Digit1, ("letra dos vidros", "ass_nome"), ("quantos anos a Clara", "ass_clara_anos"), ("É escrever embaixo", "ass_clara"));
            PlaceDoor.Between("clinica", "vila", "frente").Interact(player);
            yield return SettleIn(null);
            yield return SetHour(9f);
            yield return TalkTo("Otavio");
            yield return WatchScene(folder, "ass_rio", Key.Digit3, ("Vai pescar", "ass_rio"));
            yield return TalkTo("Marina");
            yield return WatchScene(folder, "ass_recado", Key.Digit1, ("tinta ainda está fresca", "ass_recado"), ("essa letra é a sua", "ass_letra"));
            Assert.IsTrue(player.Story.Has("Fellen:porta"));
            StringAssert.Contains("Escrever", GoalNow("assinatura"));
        }

        /// <summary>Capítulo 6, missão 9: a casa da ponta, os rostos emprestados e os dois jeitos de terminar.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator ORostoEmprestado([Values("olhar", "virar")] string ending)
        {
            var folder = ending == "olhar" ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(UntilThePort).Concat(new[] { "Cena:ass_mesa", "Cena:ass_rio", "Cena:ass_recado", "Julguei", "Fellen:porta", "Escolha:marmita=meio", "Escolha:preco=mata", "Escolha:segredo=lina", "Escolha:contava=fez", "Escolha:raiva=irmao", ending == "olhar" ? "Escolha:falta=verdade" : "Escolha:falta=nome" })) player.Story.Add(mark);
            var fighter = player.GetComponent<HeroCombat>();
            fighter.Shelter(99999f);
            yield return SetHour(21f);
            player.Teleport(RegionGate.Between("vale", "lago").transform.position);
            yield return SettleIn("lago");
            var door = PlaceDoor.Between("lago", "lagocasas", "ponta");
            Assert.IsNotNull(door.HintFor(player), "a porta está aberta");
            door.Interact(player);
            yield return SettleIn("lagocasas");
            player.Teleport(InScene("n:2336,230"), Vector2.up);
            yield return WatchScene(folder, "fel_casa", Key.Digit1, ("um prato pra ela", "fel_casa"));
            Assert.IsNull(PlaceDoor.Between("lagocasas", "espelhos", "espelho").HintFor(player), "com o pano, não se passa");
            foreach (var text in new[] { "lc_retrato", "lc_trincos", "lc_cama" })
            {
                var thing = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == text);
                player.Teleport((Vector2)thing.transform.position + Vector2.down * 0.5f, Vector2.up);
                yield return new WaitForSeconds(0.3f);
                thing.Interact(player);
                yield return Finish();
                Assert.IsTrue(player.Story.Has(thing.Dialogue.Id), text + ": leu até o fim");
            }
            var veil = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == "lc_veu");
            player.Teleport((Vector2)veil.transform.position + Vector2.down * 0.5f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            veil.Interact(player);
            yield return WatchScene(folder, "fel_espelho", Key.Digit1, ("Só falta você", "fel_espelho"));
            PlaceDoor.Between("lagocasas", "espelhos", "espelho").Interact(player);
            yield return SettleIn("espelhos");
            Assert.IsNull(PlaceDoor.Between("espelhos", "lagocasas", "espelho").HintFor(player), "ela não deixa sair");

            // o que este jogador viveu de verdade
            var lived = new HashSet<string> { "fala_garrick_0_2", "fala_garrick_1_0", "fala_morgana_0_1", "fala_morgana_1_1", "fala_marina_0_2", "fala_marina_1_0", "fala_otavio_0_2", "fala_otavio_1_0", "fala_cecilia_0_0", "fala_cecilia_1_0" };
            var boss = (Fellen)Enemy.Alive.First(e => e is Fellen);
            float whole = boss.Health;
            for (int round = 1; round <= 3; round++)
            {
                for (float limit = Time.time + 25f; !boss.Standing.Any() && Time.time < limit;) yield return null;
                yield return new WaitForSeconds(0.3f);
                var up = boss.Standing.ToArray();
                Assert.AreEqual(round, boss.Round);
                Assert.AreEqual(ending == "virar" && round == 3 ? 4 : round + 2, up.Length, "rostos na rodada " + round);
                Assert.AreEqual(1, up.Count(f => f.IsTrue), "um só diz a verdade");
                foreach (var face in up) Assert.AreEqual(lived.Contains(face.Says), face.IsTrue, face.Says);
                Assert.AreEqual(ending == "olhar" && round == 3, up.Any(f => f.Says == "isca_verdade"), "o que se contou no porto volta na última rodada");
                Assert.IsTrue(up.All(f => WayFinder.IsFree(f.Position + Vector2.down * 0.5f)), "dá para chegar a todos");
                boss.TakeHit(50f, Vector2.zero);
                Assert.AreEqual(round == 1 ? whole : boss.Health, boss.Health, 0.001f);
                Assert.IsTrue(boss.IsHidden);
                player.Teleport(InScene("e:512,440"), Vector2.up);
                yield return new WaitForSeconds(0.5f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "fel_rodada_" + round);
                if (round == 1)
                {
                    // errar mistura tudo de novo
                    up.First(f => !f.IsTrue).Interact(player);
                    Assert.AreEqual("errou", boss.LastNotice);
                    for (float limit = Time.time + 12f; !(boss.Standing.Any() && boss.LastNotice == "errou" && !boss.IsPaused) && Time.time < limit;) yield return null;
                    yield return new WaitForSeconds(2.8f);
                    up = boss.Standing.ToArray();
                    Assert.AreEqual(3, up.Length);
                }
                up.First(f => f.IsTrue).Interact(player);
                Assert.AreEqual("certo", boss.LastNotice);
                for (float limit = Time.time + 8f; boss.IsHidden && Time.time < limit;) yield return null;
                Assert.IsFalse(boss.IsHidden, "ela aparece");
                yield return new WaitForSeconds(1.8f);
                if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "fel_aberta_" + round);
                for (int i = 0; i < 200 && boss.Round == round; i++) boss.TakeHit(12f, Vector2.zero);
                Assert.AreEqual(round + 1, boss.Round);
            }
            yield return WatchScene(folder, "fel_rosto", ending == "olhar" ? Key.Digit1 : Key.Digit2, ("Quem olhou fechou", "fel_porta"), ("cinco trincos", "fel_trincos"), (ending == "olhar" ? "De que lado" : "Você foi gentil", "fel_fim"));
            Assert.AreEqual(ending == "olhar", player.Story.Has("FellenVista"));
            Assert.AreEqual(ending == "virar", player.Story.Has("FellenFugiu"));
            yield return null;
            Assert.IsFalse(Enemy.Alive.Any(e => e is Fellen));
            Assert.IsNull(GoalNow("rosto"));
            PlaceDoor.Between("espelhos", "lagocasas", "espelho").Interact(player);
            yield return SettleIn("lagocasas");
        }

        /// <summary>Capítulo 6, missão 10: os convites, a sopa, o jantar com e sem o Rowan, e a chaminé que falta.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator UmaMesaSo([Values(true, false)] bool rowanComes)
        {
            var folder = rowanComes ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(UntilThePort).Concat(new[] { "Cena:ass_mesa", "Cena:ass_rio", "Cena:ass_recado", "Julguei", "Cena:fel_casa", "Cena:fel_espelho", "Fellen:vencida", "Cena:fel_rosto", rowanComes ? "FellenVista" : "FellenFugiu", rowanComes ? "RowanVolta" : "GanchoTirado" })) player.Story.Add(mark);
            yield return SetHour(9.5f);
            yield return TalkTo("Marina");
            yield return WatchScene(folder, "mes_ideia", Key.Digit1, ("passar o sal", "mes_ideia"));
            foreach (var (who, scene) in new[] { ("Cecilia", "mes_cecilia"), ("Bento", "mes_bento"), ("Garrick", "mes_garrick"), ("Eleanor", "mes_eleanor") })
            {
                yield return TalkTo(who);
                yield return WatchScene(folder, scene, Key.Digit1);
            }
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return WatchScene(folder, "mes_sopa", Key.Digit2, ("Põe outra", "mes_sopa"));
            yield return SetHour(18.6f);
            player.Teleport(InScene("a:43,47"), Vector2.up);
            yield return WatchScene(folder, "mes_jantar", Key.Digit1, ("ouvir as colheres", "mes_jantar"), ("galinhas", "mes_riso"), (rowanComes ? "Tem lugar" : "empurra o pão", "mes_rowan"), ("As colheres param", "mes_colheres"), ("mão boa", "mes_fim"));
            Assert.IsNotNull(GameObject.Find("Long Table"));
            player.Story.Add("DepoisDoJantar");
            yield return SetHour(16.5f);
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return WatchScene(folder, "mes_dezesseis", Key.Digit1, ("Dezesseis.", "mes_dezesseis"), ("pedaço de grama", "mes_grama"));
            Assert.IsNull(GoalNow("mesa"));
        }

        static readonly string[] UntilChapterSeven = { "Cena:ass_mesa", "Cena:ass_rio", "Cena:ass_recado", "Julguei", "Cena:fel_casa", "Cena:fel_espelho", "Fellen:vencida", "Cena:fel_rosto", "FellenVista", "Cena:mes_ideia", "Cena:mes_cecilia", "Cena:mes_bento", "Cena:mes_garrick", "Cena:mes_eleanor", "Cena:mes_sopa", "Cena:mes_jantar", "DepoisDoJantar", "Cena:mes_dezesseis", "Capitulo:7", "CoretoSumiu", "MarcasDoCoreto", "Cena:cap5_edith", "Cena:cap5_maelis", "Cena:dizem_edith", "Cena:festa_torta", "Cena:retalho_maelis" };

        /// <summary>Capítulo 7 do começo ao fim, de mãos dadas ou brigados.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloSeteANoiteDaCaptura([Values(true, false)] bool together)
        {
            var folder = together ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            var answer = together ? Key.Digit1 : Key.Digit2;
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(UntilThePort).Concat(UntilChapterSeven).Concat(new[] { together ? "RowanVolta" : "GanchoTirado" })) player.Story.Add(mark);
            IEnumerator Go(string place, string scene, params (string, string)[] shots)
            {
                player.Teleport(InScene(place), Vector2.up);
                yield return WatchScene(folder, scene, answer, shots);
            }
            IEnumerator Home(bool inside, string scene, params (string, string)[] shots)
            {
                player.Teleport(GameObject.Find(inside ? "House Inside Arrival" : "House Outside Arrival").transform.position, Vector2.up);
                yield return WatchScene(folder, scene, answer, shots);
            }
            IEnumerator Meet(string who, string scene, params (string, string)[] shots)
            {
                yield return TalkTo(who);
                yield return WatchScene(folder, scene, answer, shots);
            }
            yield return Home(false, "deg_lina");
            yield return Meet("degrau_casa", "deg_degrau", ("mediu uma criança", "c7_degrau"));
            yield return Meet("Hazel", "deg_hazel");
            yield return Meet("Bento", "deg_bento");
            yield return Meet("Teresa", "deg_teresa");
            yield return Meet("Thorne", "cor_thorne");
            yield return Meet("Rowan", "cor_rowan");
            yield return Go("a:40.4,46.6", "cor_bater", ("igual da foto", "c7_coreto"));
            yield return Meet("Dalva", "rou_dalva");
            yield return SetHour(18f);
            yield return Home(true, "rou_bolsos", ("os bolsos giram", "c7_bolsos"));
            yield return SetHour(10f);
            yield return Meet("estante_falha", "dia_estante");
            yield return Meet("Sebastiao", "dia_sebastiao");
            yield return Meet("Morgana", "dia_morgana");
            player.Story.Add("DiaBom");
            yield return SetHour(8f);
            yield return Home(true, "bom_manha");
            yield return Go("a:42,29.6", "bom_livro", ("MINGAU", "c7_livro"));
            yield return Go("a:40.4,46.6", "bom_coreto");
            yield return Go("v:19.8,22.3", "bom_estrada", ("Uma pedra comum", "c7_estrada"));
            yield return SetHour(17f);
            yield return Home(false, "bom_fim");
            yield return SetHour(21.5f);
            UnityEngine.Object.FindFirstObjectByType<Bed>().Interact(player);
            yield return WatchScene(folder, "mao_lina", answer);
            Assert.AreEqual(together, player.Story.Has("MaosDadas"));
            yield return SetHour(17.5f);
            yield return Go("a:42,47.4", "cap_chegada", ("luz em TUDO", "c7_festa"));
            yield return Meet("Dalva", "cap_danca", ("O seu pai dançava", "c7_danca"));
            yield return Meet("Miguel", "cap_corda");
            yield return Meet("Maelis", "cap_torta");
            yield return Meet("Garrick", "cap_garrick");
            yield return Go("a:41,45.4", "cap_musica", ("Um homem de chapéu", "c7_musico"), ("Todos no mesmo passo", "c7_passo"), ("A torta ainda está quente", "c7_vazia"));
            Assert.IsTrue(player.Story.Has("LinaLevada"));
            yield return Go("a:35.4,43.4", "tri_balanco");
            yield return Go("a:42,49.6", "tri_portao", ("onde não tem casa", "c7_janela"));
            yield return Go("a:47.6,48", "cap_borius", ("Eu não estou segurando", "c7_frente"), ("Eu tive um nome", "c7_borius"), ("Grama. Um degrau", "c7_grama"));
            yield return Home(true, "xic_mesa", ("duas xícaras", "c7_xicaras"));
            Assert.IsNull(GameObject.Find("Lina"), "a Lina não está em lugar nenhum");
            yield return SetHour(10f);
            yield return Meet("Dalva", "xic_dalva", ("Que Lina?", "c7_que_lina"));
            foreach (var quest in new[] { "degrau", "coreto_novo", "bolsos", "festas", "ultimo_dia", "mao", "captura", "ultima_danca", "xicaras" }) Assert.IsNull(GoalNow(quest), quest);
        }

        IEnumerator Meet(string folder, Key answer, string who, string scene, params (string, string)[] shots)
        {
            yield return TalkTo(who);
            yield return WatchScene(folder, scene, answer, shots);
        }

        IEnumerator GoTo(string folder, Key answer, string place, string scene, params (string, string)[] shots)
        {
            player.Teleport(place is "dentro" or "fora" ? GameObject.Find(place == "dentro" ? "House Inside Arrival" : "House Outside Arrival").transform.position : InScene(place), Vector2.up);
            yield return WatchScene(folder, scene, answer, shots);
        }

        IEnumerator EnterPlace(string from, string to, string via)
        {
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            if (from != "vila")
            {
                player.Teleport((from == "campo" ? RegionGate.Between("colinas", "campo") ?? RegionGate.Between("vila", "colinas") : RegionGate.Between("vila", from)).transform.position);
                if (from == "campo" && loader.Loaded != "campo")
                {
                    yield return SettleIn("colinas");
                    player.Teleport(RegionGate.Between("colinas", "campo").transform.position);
                }
                yield return SettleIn(from);
            }
            var door = PlaceDoor.Between(from, to, via);
            Assert.IsNotNull(door.HintFor(player), to + ": a porta está aberta");
            door.Interact(player);
            yield return SettleIn(to);
        }

        IEnumerator LeavePlace(string from, string to, string via)
        {
            PlaceDoor.Between(from, to, via).Interact(player);
            yield return SettleIn(to == "vila" ? null : to);
            if (to == "vila") yield break;
            player.Teleport(InScene("a:42,50"));
            yield return SettleIn(null);
        }

        IEnumerator ReadHere(params string[] texts)
        {
            foreach (var text in texts)
            {
                var thing = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == text);
                player.Teleport((Vector2)thing.transform.position + Vector2.down * 0.5f, Vector2.up);
                yield return new WaitForSeconds(0.3f);
                thing.Interact(player);
                yield return Finish();
                Assert.IsTrue(player.Story.Has(thing.Dialogue.Id), text);
            }
        }

        /// <summary>Joga pela regra de cada chefe: fora dela o golpe quase não pega, e dentro dela a luta anda até o fim.</summary>
        IEnumerator BeatWarlord(string folder, string shot)
        {
            yield return new WaitForSeconds(0.5f);
            var boss = UnityEngine.Object.FindFirstObjectByType<Warlord>();
            var fighter = player.GetComponent<HeroCombat>();
            fighter.Shelter(99999f);
            if (boss.Current != Warlord.Rule.Lantern)
            {
                float before = boss.Health;
                boss.TakeHit(50f, Vector2.zero);
                Assert.Less(before - boss.Health, 12f, "fora da regra, quase não pega");
            }
            bool seen = false;
            for (float limit = Time.time + 150f; !boss.IsOver && Time.time < limit;)
            {
                Vector2 from = boss.transform.position;
                if (boss.Current == Warlord.Rule.Terrain)
                {
                    var stone = boss.Pieces.Where(p => p.enabled).OrderBy(p => Vector2.Distance(p.transform.position, from)).First();
                    player.Teleport((Vector2)stone.transform.position + ((Vector2)stone.transform.position - from).normalized * 1.6f);
                }
                else if (boss.Current == Warlord.Rule.Lantern) player.Teleport(boss.LitPlace + Vector2.down * 0.6f);
                else if (boss.Current == Warlord.Rule.All) foreach (var voice in boss.Pieces) { player.Teleport((Vector2)voice.transform.position + Vector2.down * 0.5f); yield return new WaitForSeconds(0.3f); }
                else player.Teleport(from + Vector2.down * 1.6f);
                if (!seen && !string.IsNullOrEmpty(folder)) { seen = true; yield return new WaitForSeconds(0.7f); yield return Shot(folder, shot); }
                for (float wait = Time.time + 6f; !boss.IsOpen && Time.time < wait;) yield return null;
                if (boss.IsOpen) boss.TakeHit(9999f, Vector2.zero);
                yield return new WaitForSeconds(0.3f);
            }
            Assert.IsTrue(boss.IsOver, "a luta termina");
        }

        void AllDone(params string[] missions) { foreach (var quest in missions) Assert.IsNull(GoalNow(quest), quest); }

        static readonly string[] AfterTheCapture = { "Cena:deg_lina", "Cena:deg_degrau", "Cena:deg_hazel", "Cena:deg_bento", "Cena:deg_teresa", "Cena:cor_thorne", "Cena:cor_rowan", "Cena:rou_dalva", "Cena:rou_bolsos", "Cena:dia_estante", "Cena:dia_sebastiao", "Cena:dia_morgana", "DiaBom", "Cena:bom_manha", "Cena:bom_livro", "Cena:bom_coreto", "Cena:bom_estrada", "Cena:bom_fim", "Cena:mao_lina", "Cena:cap_corda", "Cena:cap_torta", "Cena:cap_garrick", "Cena:cap_danca", "Cena:tri_balanco", "Cena:tri_portao", "Cena:cor_bater", "CoretoNovo", "FestaGrande", "Cena:cap_chegada", "LinaLevada", "LinaSumiu", "Cena:cap_musica", "Cena:cap_borius", "Cena:xic_mesa", "Cena:xic_dalva", "Capitulo:8" };
        static readonly string[] AfterTheNames = { "Cena:irm_garrick", "Cena:irm_marina", "Cena:irm_cecilia", "Cena:ami_miguel", "Cena:car_carta", "Cena:reu_praca", "Cena:pao_cecilia", "Cena:fic_rowan", "Cena:fic_thorne", "Cena:fic_eleanor", "Abre:serra", "Abre:colinas", "Abre:campo", "Cena:ser_frente", "Dhormyn:vencido", "Cena:ser_fim", "Cena:for_frente", "Fyxes:vencida", "Cena:for_fim", "Cena:nom_praca", "Capitulo:9" };

        /// <summary>As duas missões de convívio de cada um dos capítulos 2 a 4.</summary>
        [UnityTest, Timeout(600000)]
        public IEnumerator ConvivioDosCapitulosDoisATres()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var key = Key.Digit1;
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(UntilThePort).Concat(new[] { "Cena:cap2_marcas", "Cena:cap2_quatro", "Cena:cap3_volta", "Cena:bil_morgana" })) player.Story.Add(mark);
            foreach (var (who, scene, line) in new[] { ("Lina", "cab_lina", "Dentro cabem"), ("Dalva", "coz_dalva", "A paciência"), ("Lina", "med_lina", "Pra não perder"), ("Thorne", "pes_thorne", "tamanho de um dedo"), ("Morgana", "vis_morgana", "São três pessoas"), ("Morgana", "tar_morgana", "O chá é horrível") })
            {
                yield return SetHour(10f);
                yield return Meet(folder, key, who, scene, (line, "conv_" + scene));
            }
            AllDone("cabana", "cozinha", "medo", "pescaria", "visita", "tarde");
        }

        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloOitoAteOndeVoceIria()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var key = Key.Digit1;
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(UntilThePort).Concat(UntilChapterSeven).Concat(AfterTheCapture)) player.Story.Add(mark);
            yield return Meet(folder, key, "Garrick", "irm_garrick");
            yield return Meet(folder, key, "Marina", "irm_marina");
            yield return Meet(folder, key, "Cecilia", "irm_cecilia");
            yield return Meet(folder, key, "Miguel", "ami_miguel", ("Lina.", "c8_miguel"));
            yield return GoTo(folder, key, "dentro", "car_carta");
            yield return SetHour(18f);
            yield return GoTo(folder, key, "a:42,46.4", "reu_praca", ("não te chamou", "c8_reuniao"));
            yield return SetHour(10f);
            yield return Meet(folder, key, "Cecilia", "pao_cecilia");
            yield return Meet(folder, key, "Rowan", "fic_rowan");
            yield return Meet(folder, key, "Thorne", "fic_thorne");
            yield return Meet(folder, key, "Eleanor", "fic_eleanor");
            yield return EnterPlace("serra", "oficinas", "mina");
            yield return new WaitForSeconds(0.5f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "c8_oficinas");
            yield return ReadHere("oficinas_corrente", "oficinas_marcas");
            yield return GoTo(folder, key, "r:896,660", "ser_frente", ("Pequeno. Volta", "c8_dhormyn"));
            yield return BeatWarlord(folder, "c8_luta_dhormyn");
            yield return WatchScene(folder, "ser_fim", key);
            yield return LeavePlace("oficinas", "serra", "mina");
            yield return EnterPlace("campo", "quartel", "portao");
            yield return ReadHere("quartel_cama", "quartel_cavalo");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "c8_quartel");
            yield return GoTo(folder, key, "f:640,760", "for_frente", ("Você demorou", "c8_fyxes"));
            yield return BeatWarlord(folder, "c8_luta_fyxes");
            yield return WatchScene(folder, "for_fim", key);
            yield return LeavePlace("quartel", "campo", "portao");
            yield return SetHour(11f);
            yield return GoTo(folder, key, "a:42,46.4", "nom_praca", ("não tenho mais vinte", "c8_edith"));
            AllDone("que_irma", "melhor_amigo", "carta", "reuniao", "quem_fica", "pao_escondido", "serra_alta", "forte", "voz_alta");
        }

        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloNoveAVerdadeProibida()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var key = Key.Digit1;
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(UntilThePort).Concat(UntilChapterSeven).Concat(AfterTheCapture).Concat(AfterTheNames)) player.Story.Add(mark);
            yield return GoTo(folder, key, "dentro", "par_parede", ("Era para ser você", "c9_parede"));
            yield return SetHour(10f);
            foreach (var (who, scene) in new[] { ("Livia", "man_livia"), ("Thorne", "col_thorne"), ("Ambrose", "tre_ambrose"), ("Edith", "tre_edith"), ("Maelis", "tre_maelis"), ("Clara", "gua_clara"), ("Dalva", "fei_dalva") }) yield return Meet(folder, key, who, scene);
            yield return SetHour(21f);
            yield return GoTo(folder, key, "a:35.4,43.4", "ver_balanco", ("troquei os casacos", "c9_balanco"));
            yield return EnterPlace("mata", "mercado", "gruta");
            yield return new WaitForSeconds(0.5f);
            yield return ReadHere("mercado_lista", "mercado_brinquedos");
            yield return GoTo(folder, key, "u:752,900", "alu_frente", ("Boa noite", "c9_aluzius"));
            yield return BeatWarlord(folder, "c9_luta_aluzius");
            yield return WatchScene(folder, "alu_fim", key);
            yield return LeavePlace("mercado", "mata", "gruta");
            yield return SetHour(10f);
            yield return Meet(folder, key, "Morgana", "sel_morgana");
            yield return SetHour(19.5f);
            yield return GoTo(folder, key, "a:42,46.4", "ata_praca", ("medo de galinha", "c9_praca"));
            yield return SetHour(8f);
            yield return GoTo(folder, key, "a:35.4,43.4", "teo_balanco", ("bem fundo", "c9_teo"));
            AllDone("parede", "manta", "coluna", "tres_amigos", "guardioes", "feijao", "verdade", "lanternas", "selo", "ataque", "teo");
        }

        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloDezOFimDeUmaEra([Values(true, false)] bool together)
        {
            var folder = together ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            var key = together ? Key.Digit1 : Key.Digit2;
            yield return BeginStory();
            foreach (var mark in UntilChapterSix.Concat(UntilThePort).Concat(UntilChapterSeven).Concat(AfterTheCapture).Concat(AfterTheNames).Concat(new[] { "Cena:par_parede", "Cena:man_livia", "Cena:col_thorne", "Cena:tre_ambrose", "Cena:tre_edith", "Cena:tre_maelis", "Cena:gua_clara", "Cena:fei_dalva", "Cena:ver_balanco", "Cena:alu_frente", "Aluzius:vencido", "Cena:alu_fim", "Cena:sel_morgana", "Cena:ata_praca", "Cena:teo_balanco", "Capitulo:10", together ? "MaosDadas" : "Brigados" })) player.Story.Add(mark);
            // o que se respondeu antes volta na despedida e na descida
            foreach (var answer in together ? new[] { "casaco=casaco", "peca=outra", "assinou=ficar", "corrida=correr", "aluzius=deixar", "dhormyn=parar", "fyxes=mao", "levar=desculpa" }
                : new[] { "casaco=luz", "assinou=sair", "aluzius=levar", "dhormyn=soltar", "fyxes=respeito", "levar=levar" }) player.Story.Add("Escolha:" + answer);
            foreach (var (who, scene) in new[] { ("Garrick", "vem_garrick"), ("Marina", "vem_marina"), ("Rowan", "vem_rowan") }) yield return Meet(folder, key, who, scene);
            yield return GoTo(folder, key, "dentro", "pla_lina", ("Plano para se me levarem", "c10_plano"));
            yield return SetHour(10f);
            foreach (var (who, scene) in new[] { ("Sebastiao", "dez_sebastiao"), ("Bento", "dez_bento"), ("Teresa", "dez_teresa") }) yield return Meet(folder, key, who, scene);
            yield return EnterPlace("serra", "mosteiro", "pico");
            yield return GoTo(folder, key, "t:600,1700", "sin_nave", ("Bancos em fila", "c10_mosteiro"));
            yield return ReadHere("mosteiro_nichos", "mosteiro_altar");
            yield return Meet(folder, key, "mosteiro_sino", "sin_sino");
            yield return LeavePlace("mosteiro", "serra", "pico");
            yield return SetHour(10f);
            yield return Meet(folder, key, "Livia", "jan_livia");
            yield return SetHour(10f);
            yield return Meet(folder, key, "Morgana", "ves_morgana");
            yield return SetHour(21.5f);
            UnityEngine.Object.FindFirstObjectByType<Bed>().Interact(player);
            yield return WatchScene(folder, "ves_tres", key);
            yield return Meet(folder, key, "degrau_casa", "tra_degrau", ("há uma porta amarela", "c10_degrau"));
            yield return EnterPlace("vila", "coracao", "degrau");
            yield return GoTo(folder, key, "w:704,1500", "cor_descida", (together ? "É o seu" : "vazio", "c10_descida"));
            yield return GoTo(folder, key, "w:704,1180", "tra_fundo", ("com as mãos nos bolsos", "c10_coracao"));
            yield return BeatWarlord(folder, "c10_luta_borius");
            yield return WatchScene(folder, "cor_escolha", key, (together ? "quatro mil e doze" : "É cansaço", "c10_lina"));
            Assert.IsTrue(player.Story.Has("Vilarejo:curado") && player.Story.Has("LinaVolta"));
            yield return LeavePlace("coracao", "vila", "degrau");
            yield return GoTo(folder, key, "fora", "vol_casa", ("gostou do casaco", "c10_volta"));
            yield return GoTo(folder, key, "dentro", "vol_cafe");
            yield return SetHour(16f);
            yield return GoTo(folder, key, "fora", "vol_fim", ("Dezessete", "c10_fim"));
            AllDone("quem_vem", "plano", "dezenove", "sino", "jantar_vo", "vespera", "travessia", "coracao", "volta", "amanha");
        }

        /// <summary>Capítulo 6, missões 1 a 4: os bilhetes, as chaminés, o plantão e a tranca, com os dois desfechos entre pai e filho.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator CapituloSeisDosBilhetesATranca([Values("volta", "longe")] string ending)
        {
            var folder = ending == "volta" ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            string Pic(string name) => folder == null ? null : name;
            yield return BeginStory();
            foreach (var mark in UntilChapterSix) player.Story.Add(mark);
            player.GetComponent<HeroCombat>().Shelter(99999f);
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            var answer = ending == "volta" ? Key.Digit1 : Key.Digit3;
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            IEnumerator Settle(string region)
            {
                for (float limit = Time.time + 25f; (loader.Loaded != region || loader.IsBusy) && Time.time < limit;) yield return null;
                Assert.AreEqual(region, loader.Loaded);
                yield return new WaitForSeconds(0.4f);
            }
            IEnumerator Watch(string scene, params (string line, string shot)[] shots)
            {
                for (float limit = Time.time + 8f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
                var wanted = new Queue<(string line, string shot)>(shots);
                for (float limit = Time.time + 240f; (stageDirector.IsPlaying || !player.CanAct) && Time.time < limit;)
                {
                    if (wanted.Count > 0 && stageDirector.Line.Contains(wanted.Peek().line))
                    {
                        var (_, shot) = wanted.Dequeue();
                        yield return new WaitForSeconds(1f);
                        if (folder != null) yield return Shot(folder, shot);
                    }
                    if (stageDirector.IsAsking)
                    {
                        yield return Tap(answer);
                        if (stageDirector.IsAsking) yield return Tap(Key.Digit2);
                    }
                    else yield return Tap(Key.Enter);
                }
                Assert.IsTrue(player.Story.Has("Cena:" + scene), scene);
                Assert.IsEmpty(wanted.Select(w => w.line), scene + ": faltou uma fala");
            }
            IEnumerator Talk(string who, string scene, params (string line, string shot)[] shots)
            {
                var person = GameObject.Find(who).GetComponent<DialogueTrigger>();
                player.Teleport((Vector2)person.transform.position + Vector2.down * 0.8f, Vector2.up);
                yield return new WaitForSeconds(0.3f);
                person.Interact(player);
                yield return Watch(scene, shots);
            }

            // missão 1
            yield return SetHour(9f);
            StringAssert.Contains("bom dia", GoalNow("bilhetes"));
            player.Teleport(At("a:42,42"), Vector2.up);
            yield return Watch("bil_praca", ("ler balança", "bil_praca"));
            yield return Talk("Cecilia", "bil_cecilia", ("só presta no dia", "bil_bilhete"), ("Vinte e dois anos", "bil_cecilia"));
            yield return Talk("Bento", "bil_bento");
            yield return Talk("Eleanor", "bil_eleanor", ("quarto dela", "bil_eleanor"));
            StringAssert.Contains("em comum", GoalNow("bilhetes"));
            player.Story.Add("Bilhetes");
            player.Story.Add("Escolha:bilhetes=guardados");
            player.Teleport(RegionGate.Between("vila", "mata").transform.position);
            yield return Settle("mata");
            yield return Talk("Morgana", "bil_morgana", ("não doía", "bil_morgana"));
            Assert.IsNull(GoalNow("bilhetes"));

            // missão 2
            player.Teleport(At("a:42,46"), Vector2.up);
            for (float limit = Time.time + 25f; (loader.Loaded != null || loader.IsBusy) && Time.time < limit;) yield return null;
            yield return SetHour(9.5f);
            yield return Talk("Thorne", "cham_escada");
            yield return SetHour(16.5f);
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return Watch("cham_telhado", ("Conta você", "cham_telhado"));
            Assert.IsNull(GoalNow("chamines"));

            // missão 3
            yield return SetHour(18.5f);
            player.Teleport(At("a:28.2,49"), Vector2.up);
            yield return Watch("pla_chegada", ("queimar sopa", "pla_chegada"));
            PlaceDoor.Between("vila", "clinica", "frente").Interact(player);
            yield return Settle("clinica");
            if (folder != null) yield return Shot(folder, "pla_clinica");
            foreach (var (spot, scene) in new[] { ("clinica_estante", "pla_cha"), ("clinica_cama", "pla_sebastiao"), ("clinica_desenhos", "pla_desenho") })
            {
                var thing = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == spot);
                Vector2 near = (Vector2)thing.transform.position + Vector2.down * 0.55f;
                Assert.IsTrue(WayFinder.IsFree(near), spot + ": dá para chegar perto");
                player.Teleport(near, Vector2.up);
                yield return new WaitForSeconds(0.3f);
                thing.Interact(player);
                // quem faz a última das três já está perto da Marina: o fim do plantão vem colado
                if (scene == "pla_desenho") yield return Watch(scene, ("É SAL", "pla_sal"), ("não se mexe mais", "pla_miguel"));
                else yield return Watch(scene);
            }
            Assert.IsTrue(player.Story.Has("Cena:pla_fim"), "o plantão termina");
            for (float limit = Time.time + 25f; (loader.Loaded != null || loader.IsBusy) && Time.time < limit;) yield return null;
            Assert.IsNull(GoalNow("plantao"));

            // missão 4
            var hook = UnityEngine.Object.FindObjectsByType<SpriteRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None).First(r => r.name == "Rowan Hook");
            yield return SetHour(9.5f);
            yield return Talk("Garrick", "tra_garrick", ("se ele comeu", "tra_garrick"));
            player.Teleport(At("a:10.1,45.4"), Vector2.up);
            yield return Watch("tra_rowan", ("Olha a altura", "tra_porta"));
            yield return Talk("Garrick", "tra_ferraria", ("três dias de vida", "tra_ferraria"), (ending == "volta" ? "Mas eu venho" : "Esse é da minha mãe", "tra_fim"));
            Assert.AreEqual(ending == "volta", player.Story.Has("RowanVolta"));
            yield return null;
            Assert.AreEqual(ending == "volta", hook.gameObject.activeInHierarchy, "o gancho segue o desfecho");
            Assert.IsNull(GoalNow("tranca"));
        }

        /// <summary>Capítulo 5, missão 10: ler salva, repetir não acerta, o silêncio risca a tela, só os sinos vencem, e a coroa fica por conta do jogador.</summary>
        [UnityTest, Timeout(900000)]
        public IEnumerator OSilencioso([Values("quebrar", "deixar")] string crown)
        {
            var folder = crown == "quebrar" ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Abre:mata", "Cena:pao_fim", "Cena:cap2_livro", "Cena:cap3_volto", "Cena:cap4_fim", "Capitulo:5", "Cena:cap5_folha", "Cena:cap5_ambrose", "Cena:sopa_ideia", "Cena:sopa_panela", "Cena:noite_tres", "Cena:noite_dente", "Cena:noite_voz", "Cena:ferraria_dia", "Jardins:porta", "Jardins:fecho", "Cena:jardins_porta", "Cena:jardins_boa_tarde", "Cena:jardins_tranca", "Cena:fogo", "Cena:fogo_volta", "Cena:silencio_chamar", "Cena:silencio_fecho", "Cena:silencio_mesa", "Cena:ani_convite", "Cena:ani_thorne", "Cena:ani_festa", "Escolha:lembranca=gancho", "Cena:arq_entrega", "Arquivo:porta", "Cena:arq_nascimentos", "Cena:arq_partidas", "Cena:arq_elfos", "Cena:arq_metrius", "Certidoes", "Escolha:certidoes=sei" }) player.Story.Add(mark);
            var fighter = player.GetComponent<HeroCombat>();
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            IEnumerator Watch(string scene, Key answer, params (string line, string shot)[] shots)
            {
                for (float limit = Time.time + 10f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
                var wanted = new Queue<(string line, string shot)>(shots);
                for (float limit = Time.time + 240f; (stageDirector.IsPlaying || !player.CanAct) && Time.time < limit;)
                {
                    if (wanted.Count > 0 && stageDirector.Line.Contains(wanted.Peek().line))
                    {
                        var (_, shot) = wanted.Dequeue();
                        yield return new WaitForSeconds(1f);
                        if (folder != null) yield return Shot(folder, shot);
                    }
                    yield return Tap(stageDirector.IsAsking ? answer : Key.Enter);
                }
                Assert.IsTrue(player.Story.Has("Cena:" + scene), scene);
                Assert.IsEmpty(wanted.Select(w => w.line), scene + ": faltou uma fala");
            }
            yield return SetHour(10f);
            RegionLoader.Travel("jardins", "arquivo", "fecho");
            for (float limit = Time.time + 25f; (loader.Loaded != "arquivo" || loader.IsBusy) && Time.time < limit;) yield return null;
            yield return new WaitForSeconds(0.4f);
            Assert.IsFalse(Enemy.Alive.Any(e => e is Metrius), "antes da luta, ele só copia");
            var papers = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).First(d => d.name == "arquivo_certidoes");
            player.Teleport((Vector2)papers.transform.position + Vector2.down * 0.6f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            papers.Interact(player);
            yield return Watch("sil_pegar", Key.Digit2, ("primeira vez que alguém pede", "metrius_pegar"));
            Assert.AreEqual(1, Owned("certificates"));

            // ele avisa, e risca. Parado, apanha. Do outro lado, não
            var boss = (Metrius)Enemy.Alive.First(e => e is Metrius);
            player.Teleport(At("q:560,470"), Vector2.up);
            for (float limit = Time.time + 4f; boss.LastPhrase == "" && Time.time < limit;) yield return null;
            Assert.AreEqual("comeco", boss.LastPhrase);
            for (float limit = Time.time + 8f; boss.LastPhrase != "aqui" && Time.time < limit;) yield return null;
            float whole = fighter.Vitals.Health;
            if (folder != null) { yield return new WaitForSeconds(0.7f); yield return Shot(folder, "metrius_aqui"); }
            for (float limit = Time.time + 3f; fighter.Vitals.Health >= whole && Time.time < limit;) yield return null;
            Assert.Less(fighter.Vitals.Health, whole, "quem fica no lugar é riscado");
            fighter.Shelter(5f);
            for (float limit = Time.time + 20f; boss.LastPhrase is not ("esquerda" or "direita" or "cima" or "baixo") && Time.time < limit;) { player.Teleport(At("q:560,470"), Vector2.up); yield return null; }
            StringAssert.IsMatch("esquerda|direita|cima|baixo", boss.LastPhrase);
            if (folder != null) { yield return new WaitForSeconds(0.8f); yield return Shot(folder, "metrius_metade"); }
            string side = boss.LastPhrase;
            player.Teleport(At(side switch { "esquerda" => "q:900,470", "direita" => "q:470,470", "cima" => "q:688,600", _ => "q:560,300" }), Vector2.up);
            float after = fighter.Vitals.Health;
            yield return new WaitForSeconds(3f);
            Assert.GreaterOrEqual(fighter.Vitals.Health, after - 0.01f, "quem leu saiu a tempo");
            fighter.Shelter(99999f);

            // o mesmo golpe três vezes, e já consta
            void Strike(string blow, float damage)
            {
                Enemy.Blow = blow;
                boss.TakeHit(damage, Vector2.zero);
            }
            float full = boss.Health;
            for (int i = 0; i < Metrius.SameBlow; i++) Strike("Sword", 5f);
            float three = boss.Health;
            Assert.Less(three, full);
            Strike("Sword", 5f);
            Assert.AreEqual(three, boss.Health, 0.001f, "já consta");
            Assert.AreEqual("consta", boss.LastPhrase);
            Strike("especial", 5f);
            Strike("contragolpe", 5f);
            three = boss.Health;
            Strike("Sword", 5f);
            Assert.Less(boss.Health, three, "variar libera o golpe antigo");
            var blows = new[] { "Sword", "especial", "contragolpe", "magia Fire" };
            for (int i = 0; i < 200 && boss.Phase == 1; i++) Strike(blows[i % 4], 12f);
            Assert.AreEqual(2, boss.Phase);
            Assert.AreEqual("silencio", boss.LastPhrase);
            var hush = UnityEngine.Object.FindObjectsByType<Hush>(FindObjectsSortMode.None).First(h => h.name == "Hush Fight");
            Assert.IsTrue(hush.Runs);
            var hudRoot = UnityEngine.Object.FindFirstObjectByType<Hud>().GetComponent<UIDocument>().rootVisualElement;
            yield return null;
            Assert.AreEqual(DisplayStyle.Flex, hudRoot.Q("vitals-stroke").resolvedStyle.display, "a vida está riscada");
            for (float limit = Time.time + 8f; !hush.IsSilent && Time.time < limit;) yield return null;
            Assert.IsTrue(hush.IsSilent);
            if (folder != null) { yield return new WaitForSeconds(0.5f); yield return Shot(folder, "metrius_silencio"); }

            var bells = UnityEngine.Object.FindObjectsByType<BossBell>(FindObjectsSortMode.None).OrderBy(b => b.name).ToArray();
            Assert.IsNull(bells[0].HintFor(player), "antes da última parte, o sino é mudo");
            for (int i = 0; i < 300 && boss.Phase == 2; i++) Strike(blows[i % 4], 12f);
            Assert.AreEqual(3, boss.Phase);
            float left = boss.Health;
            Strike("magia Water", 999f);
            Assert.AreEqual(left, boss.Health, 0.001f, "bater não adianta mais");
            player.Teleport(At("q:688,560"), Vector2.up);
            yield return new WaitForSeconds(4f);
            Assert.Greater(boss.LinesLeft, 0);
            if (folder != null) yield return Shot(folder, "metrius_lembranca");
            for (int i = 0; i < 3; i++)
            {
                Vector2 near = (Vector2)bells[i].transform.position + Vector2.down * 0.55f;
                Assert.IsTrue(WayFinder.IsFree(near), bells[i].name);
                player.Teleport(near, Vector2.up);
                yield return new WaitForSeconds(0.4f);
                Assert.IsNotNull(bells[i].HintFor(player));
                bells[i].Interact(player);
                Assert.AreEqual(i + 1, boss.Rung);
                if (i == 1 && folder != null) yield return Shot(folder, "metrius_sino");
            }
            Assert.AreEqual(4, boss.Phase);
            Assert.IsFalse(EnchantedVale.Sound.SoundPlayer.Muted, "o som voltou");
            Assert.AreEqual(DisplayStyle.None, hudRoot.Q("vitals-stroke").style.display.value, "o painel voltou");
            yield return Watch("sil_coroa", crown == "quebrar" ? Key.Digit1 : Key.Digit2, ("partida em três", "metrius_coroa"), (crown == "quebrar" ? "É assim que era" : "Pode fazer barulho", "metrius_fim"));
            Assert.AreEqual(crown, stageDirector.AnswerTo("coroa"));
            yield return null;
            Assert.IsFalse(Enemy.Alive.Any(e => e is Metrius));
            Assert.AreEqual(crown == "deixar", GameObject.Find("Metrius Spared") != null, "só fica quem não foi quebrado");
            Assert.IsTrue(WayFinder.IsFree(At("q:688,722")), "a porta do salão abriu de novo");

            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            for (float limit = Time.time + 25f; (loader.Loaded != null || loader.IsBusy) && Time.time < limit;) yield return null;
            yield return Watch("sil_casa", Key.Digit1, ("porque chovia", "metrius_casa"));
            Assert.IsNull(GoalNow("silencioso"));
        }

        /// <summary>Capítulo 5, missão 3: a receita com três amigos do pai, a panela, o assobio, e as noites com a Lina.</summary>
        [UnityTest, Timeout(600000)]
        public IEnumerator ASopaDoPaiEAsNoitesComALina([Values(1, 2, 3)] int answer)
        {
            var folder = answer == 1 ? Environment.GetEnvironmentVariable("VALE_SHOTS") : null;
            string Pic(string name) => folder == null ? null : name;
            var key = answer == 1 ? Key.Digit1 : answer == 2 ? Key.Digit2 : Key.Digit3;
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim", "Cena:cap2_livro", "Cena:cap3_volta", "Cena:cap5_folha", "Cena:cap5_maelis", "Cena:cap5_edith", "Cena:cap5_ambrose", "Capitulo:5" }) player.Story.Add(mark);
            var home = GameObject.Find("House Inside Arrival").transform.position;
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();

            // responde com a mesma opção, ou com a última, quando há só duas
            IEnumerator Answer(string shot = null, string line = null)
            {
                bool taken = shot == null || folder == null;
                for (float limit = Time.time + 150f; (stageDirector.IsPlaying || !player.CanAct) && Time.time < limit;)
                {
                    if (!taken && stageDirector.IsPlaying && stageDirector.Line.Contains(line))
                    {
                        yield return new WaitForSeconds(1f);
                        yield return Shot(folder, shot);
                        taken = true;
                    }
                    if (stageDirector.IsAsking)
                    {
                        yield return Tap(key);
                        if (stageDirector.IsAsking) yield return Tap(Key.Digit2);
                    }
                    else if (stageDirector.IsPlaying) yield return Tap(Key.E);
                    else
                    {
                        // a cena acabou. Se o último E puxou conversa com quem ficou ao lado, passa por ela
                        yield return new WaitForSeconds(1.5f);
                        for (int i = 0; i < 20 && !player.CanAct; i++) yield return Tap(Key.E);
                    }
                }
                Assert.IsFalse(stageDirector.IsPlaying);
                Assert.IsTrue(player.CanAct);
                Assert.IsTrue(taken, "a fala não apareceu: " + line);
            }
            IEnumerator Begins(string why)
            {
                for (float limit = Time.time + 6f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
                Assert.IsTrue(stageDirector.IsPlaying, why);
            }

            var recipe = UnityEngine.Object.FindObjectsByType<SpriteRenderer>(FindObjectsInactive.Include, FindObjectsSortMode.None).First(r => r.name == "Recipe");
            Assert.IsFalse(recipe.gameObject.activeInHierarchy && recipe.enabled, "a receita ainda não existe");
            player.Teleport(home, Vector2.up);
            yield return Begins("a panela limpa");
            yield return Answer("sopa_ideia", "saudade da sopa");
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position, Vector2.down);
            yield return SetHour(10f);
            yield return Use("Dalva", Pic("sopa_dalva"), "falta dele");
            yield return Use("Bento", Pic("sopa_bento"), "melhor amigo");
            yield return Use("Cecilia", Pic("sopa_cecilia"), "guardei todos");
            yield return FinishTalking();
            StringAssert.Contains("Cozinhar", GoalNow("sopa"));
            player.Teleport(home, Vector2.up);
            yield return Begins("a sopa");
            yield return Answer("sopa_mesa", "esperando você");
            Assert.IsNull(GoalNow("sopa"));
            Assert.AreEqual(3, Owned("father_soup"));
            Assert.AreEqual(0, Owned("tomato"));
            Assert.AreEqual(answer switch { 1 => "chorar", 2 => "segurar", _ => "verdade" }, stageDirector.AnswerTo("chorou"));
            Assert.IsTrue(recipe.gameObject.activeInHierarchy && recipe.enabled, "a receita está na parede");
            player.Teleport(home, Vector2.up);
            yield return new WaitForSeconds(0.5f);
            if (folder != null) { stageDirector.TryPoint("c:170,190", out var near); player.Teleport(near, Vector2.up); yield return new WaitForSeconds(0.6f); yield return Shot(folder, "sopa_receita"); }

            // três noites, uma por dia, e depois a cama volta a ser só cama
            foreach (var (night, line) in new[] { ("noite_tres", "meu e seu"), ("noite_dente", "melhor amiga"), ("noite_voz", "não veio") })
            {
                int day = time.Clock.Day;
                GameObject.Find("Hero Bed").GetComponent<Bed>().Interact(player);
                yield return Begins(night);
                yield return Answer(night, line);
                Assert.IsTrue(player.Story.Has("Cena:" + night), night);
                Assert.AreEqual(day + 1, time.Clock.Day, night);
            }
            yield return SleepAtHome();
        }

        /// <summary>A Zeladora para na luz e, no escuro, põe na cama quem alcança.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator ZeladoraParaNaLuzEPoeNaCama()
        {
            RegionLoader.Travel("mata", "casas", "frente");
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            for (float limit = Time.time + 25f; (loader.Loaded != "casas" || loader.IsBusy || !player.CanAct) && Time.time < limit;) yield return null;
            var stage = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            var keeper = (Caretaker)Enemy.Alive.Where(e => e is Caretaker).OrderBy(e => e.transform.position.x).First();
            Assert.IsTrue(keeper.IsStill);
            var light = player.GetComponent<HeroLight>();
            player.Teleport((Vector2)keeper.transform.position + Vector2.left * 3.4f, Vector2.right);
            for (float limit = Time.time + 6f; keeper.IsStill && Time.time < limit;) yield return null;
            yield return new WaitForSeconds(1.3f);
            Assert.IsTrue(light.Cast());
            yield return new WaitForSeconds(0.2f);
            var held = keeper.transform.position;
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            if (folder != null) yield return Shot(folder, "zeladora_luz");
            yield return new WaitForSeconds(2f);
            Assert.Less(Vector2.Distance(held, keeper.transform.position), 0.05f, "na luz, não se mexe");
            // apagou, e o herói não sai do lugar
            stage.TryPoint("h:204,1232", out var bed);
            for (float limit = Time.time + 40f; Vector2.Distance(player.transform.position, bed) > 1.5f && Time.time < limit;) yield return null;
            Assert.Less(Vector2.Distance(player.transform.position, bed), 1.5f, "acordou na enfermaria");
            for (float limit = Time.time + 6f; !player.CanAct && Time.time < limit;) yield return null;
            Assert.IsTrue(player.CanAct);
            Assert.Greater(player.GetComponent<HeroCombat>().Vitals.Health, 0f);
        }

        /// <summary>A fera investe em linha reta: quem sai da frente a faz bater e ficar tonta.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator FeraDeGalhosBateNaParede()
        {
            player.GetComponent<HeroCombat>().Shelter(99999f);
            RegionLoader.Travel("bosque", "serraria", "frente");
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            for (float limit = Time.time + 25f; (loader.Loaded != "serraria" || loader.IsBusy || !player.CanAct) && Time.time < limit;) yield return null;
            var beast = (BranchBeast)Enemy.Alive.Where(e => e is BranchBeast).OrderBy(e => e.transform.position.x).First();
            Assert.IsTrue(beast.IsPile, "de longe, é um monte de lenha");
            player.Teleport((Vector2)beast.transform.position + Vector2.left * 1.9f, Vector2.right);
            for (float limit = Time.time + 4f; beast.IsPile && Time.time < limit;) yield return null;
            Assert.IsFalse(beast.IsPile, "de perto, ela levanta");
            for (float limit = Time.time + 25f; !beast.IsDizzy && Time.time < limit;)
            {
                // espera entre ela e a parede da esquerda, e sai da frente quando ela arranca
                stageDirector = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
                bool charging = beast.GetComponent<Rigidbody2D>().linearVelocity.magnitude > 5f;
                stageDirector.TryPoint(charging ? "s:250,420" : "s:40,330", out var corner);
                if (Vector2.Distance(player.transform.position, corner) > 0.6f) player.Teleport(corner, Vector2.right);
                yield return null;
            }
            Assert.IsTrue(beast.IsDizzy, "bateu na parede");
        }

        /// <summary>O Sineiro não enxerga: andar perto passa, correr acorda.</summary>
        [UnityTest, Timeout(200000)]
        public IEnumerator SineiroCacaPeloBarulho()
        {
            player.GetComponent<HeroCombat>().Shelter(99999f);
            RegionLoader.Travel("mata", "capela", "frente");
            var loader = UnityEngine.Object.FindFirstObjectByType<RegionLoader>();
            for (float limit = Time.time + 25f; (loader.Loaded != "capela" || loader.IsBusy || !player.CanAct) && Time.time < limit;) yield return null;
            var ringer = (BellRinger)Enemy.Alive.First(e => e is BellRinger);
            var place = (Vector2)ringer.transform.position;
            player.Teleport(place + new Vector2(-1.2f, -1.7f), Vector2.right);
            yield return new WaitForSeconds(0.3f);
            yield return WalkUntil(Key.D, () => player.transform.position.x > place.x + 1f);
            Assert.IsTrue(ringer.IsAsleep, "andando, ele não ouve");
            Noise.Make(place + Vector2.down * 20f, 6f);
            yield return new WaitForSeconds(0.2f);
            Assert.IsTrue(ringer.IsAsleep, "longe demais");
            Noise.Make(place + Vector2.down * 4f, 6f);
            yield return new WaitForSeconds(0.3f);
            Assert.IsFalse(ringer.IsAsleep);
            Assert.Less(Vector2.Distance(ringer.Heard, place + Vector2.down * 4f), 0.1f, "vai aonde ouviu, e não aonde você está");
            // um barulho na nave: ele sai pela porta da torre, e não fica preso na parede
            stageDirector = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            stageDirector.TryPoint("k:320,640", out var nave);
            player.Teleport(nave + Vector2.down * 1.5f, Vector2.up);
            Noise.Make(nave, 30f);
            for (float limit = Time.time + 14f; Vector2.Distance(ringer.transform.position, nave) > 2f && Time.time < limit;) yield return null;
            Assert.Less(Vector2.Distance(ringer.transform.position, nave), 2f, "chegou à nave");
        }

        /// <summary>Do coreto ao caderno, sem pôr marca no meio: uma missão leva à outra.</summary>
        [UnityTest, Timeout(600000)]
        public IEnumerator CapituloDoisDoQuadroAoLivro()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Cena:oito_horas", "Cena:balanco_lina", "Cena:cama_vazia", "Cena:primeira_noite", "Capitulo:2", "Escolha:segredo=contar", "Cena:cap2_manha", "Cena:cap2_garrick", "BalancoPreso", "Cena:cap2_rowan", "Escolha:voltas=uma", "Cena:cap2_tranca", "Cena:pao_pedido", "Cena:pao_fim", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina" }) player.Story.Add(mark);
            Vector2 At(string place) => stageDirector.TryPoint(place, out var point) ? point : throw new ArgumentException(place);
            StringAssert.Contains("amanhã", quests.NextStep());
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return SleepAtHome();
            player.Teleport(At("c:200,190"), Vector2.up);
            yield return Scene("a foto cai", "cap2_foto", "data. Cortaram");
            Assert.AreEqual(1, Owned("old_photo"));
            yield return SetHour(10f);
            yield return Use("Cecilia", "cap2_cecilia", "Vai querer tomate");
            yield return Use("Sebastiao", "cap2_sebastiao", "Foi temporal");
            yield return Use("Hazel", "cap2_hazel", "combinou de");
            StringAssert.Contains("Escrever", GoalNow("memorias"));
            quests.Answer(quests.Book.Quests.First(q => q.Id == "memorias").Steps[1], "hazel");
            yield return null;

            var match = UnityEngine.Object.FindFirstObjectByType<PhotoMatch>();
            player.Teleport(At("a:41.6,48.6"), Vector2.left);
            yield return new WaitForSeconds(1.2f);
            float far = match.Clarity;
            Assert.Greater(far, 0.1f, "de perto, a foto começa a aparecer");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "cap2_foto_longe");
            Assert.IsNull(GameObject.Find("Bandstand Stumps"), "os tocos ainda estão tapados");
            player.Teleport(At("a:37.8,48.4"), Vector2.up);
            for (float limit = Time.time + 6f; !stageDirector.IsPlaying && Time.time < limit;) yield return null;
            Assert.IsTrue(stageDirector.IsPlaying, "encaixou");
            yield return new WaitForSeconds(0.8f);
            Assert.Greater(match.Clarity, far);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "cap2_foto_encaixa");
            yield return Finish("cap2_tocos", "mesma altura");
            Assert.IsNotNull(GameObject.Find("Bandstand Stumps"));
            StringAssert.Contains("Caio", GoalNow("quatro"));

            player.Teleport(At("a:22.4,37.9"), Vector2.left);
            yield return Scene("os quatro brigam pelo caderno", "cap2_quatro", "igual a um pãozinho");
            Assert.AreEqual(1, Owned("notebook"));
            player.Teleport(GameObject.Find("House Inside Arrival").transform.position, Vector2.up);
            yield return null;
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            int day = time.Clock.Day;
            GameObject.Find("Hero Bed").GetComponent<Bed>().Interact(player);
            for (float limit = Time.time + 60f; stageDirector.Picture != "caderno" && Time.time < limit;) yield return Tap(Key.E);
            Assert.AreEqual(1, stageDirector.PictureFrames, "a página rasgada só aparece na hora dela");
            yield return Scene("o caderno", "cap2_caderno", "Desenhei um cavalo");
            Assert.AreEqual(day + 1, time.Clock.Day);
            Assert.IsTrue(player.Story.Has("Capitulo:3"));
            StringAssert.Contains("página", GoalNow("livro"));
            quests.Answer(quests.Book.Quests.First(q => q.Id == "livro").Steps[1], "edith");
            foreach (var id in new[] { "quadro", "memorias", "coreto", "quatro", "livro" }) Assert.IsNull(GoalNow(id), id);
            Assert.IsTrue(player.CanAct);
        }

        [UnityTest, Timeout(200000)]
        public IEnumerator MissaoTemSinalEPodeFicarParaDepois()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:goteira", "Cena:telhado_pago", "Cena:chave", "Cena:bau" }) player.Story.Add(mark);
            var signs = UnityEngine.Object.FindFirstObjectByType<QuestSigns>();
            stageDirector.TryPoint("a:39.6,43", out var square);
            player.Teleport(square, Vector2.up);
            yield return new WaitForSeconds(2.6f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "missao_sinais");
            Assert.AreEqual(Calling.Story, signs.Over("CeciliaFirstMeeting"), "a história é dourada");
            Assert.AreEqual(Calling.Side, signs.Over("DalvaFirstMeeting"), "a secundária é azul");
            Assert.AreEqual(Calling.None, signs.Over("MarinaFirstMeeting"));

            IEnumerator Answer(Key key)
            {
                for (float limit = Time.time + 60f; stageDirector.IsPlaying && !stageDirector.IsAsking && Time.time < limit;) yield return Tap(Key.E);
                Assert.IsTrue(stageDirector.IsAsking, "ela pergunta");
                yield return new WaitForSeconds(0.2f);
                if (key == Key.Digit2 && !string.IsNullOrEmpty(folder)) yield return Shot(folder, "missao_aceitar");
                yield return Tap(key);
                yield return Finish();
            }
            void Talk(string who)
            {
                var trigger = GameObject.Find(who).GetComponent<DialogueTrigger>();
                player.Teleport((Vector2)trigger.transform.position + Vector2.down * 0.8f, Vector2.up);
                trigger.Interact(player);
            }
            Talk("Dalva");
            yield return Answer(Key.Digit2);
            Assert.IsNull(GoalNow("colcha"), "ficou para depois");
            var hud = UnityEngine.Object.FindFirstObjectByType<Hud>();
            var root = hud.GetComponent<UIDocument>().rootVisualElement;
            yield return Tap(Key.Tab);
            Press(hud, "tab-diary");
            yield return new WaitForSeconds(0.3f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "missao_diario");
            Assert.IsNotNull(root.Q("later-colcha"), "o diário lembra de quem é");
            yield return Tap(Key.Tab);
            yield return new WaitForSeconds(0.5f);
            Talk("Dalva");
            yield return Answer(Key.Digit1);
            StringAssert.Contains("(0/5)", GoalNow("colcha"));
            Assert.IsEmpty(quests.Postponed);
        }

        [UnityTest, Timeout(100000)]
        public IEnumerator DaParaEsperarAHoraDaFesta()
        {
            yield return BeginStory();
            Assert.IsNull(quests.HourToWait());
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:cura", "dia_da_festa", "Cena:festa_convite" }) player.Story.Add(mark);
            Assert.AreEqual(16f, quests.HourToWait());
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            int day = time.Clock.Day;
            var bench = UnityEngine.Object.FindObjectsByType<WaitingBench>(FindObjectsSortMode.None).OrderBy(b => b.transform.position.x).First();
            player.Teleport((Vector2)bench.transform.position + Vector2.down * 1f, Vector2.up);
            yield return new WaitForSeconds(0.2f);
            bench.Interact(player);
            for (float limit = Time.time + 3f; !stageDirector.IsAsking && Time.time < limit;) yield return null;
            yield return new WaitForSeconds(0.2f);
            yield return Tap(Key.Digit1);
            for (float limit = Time.time + 6f; time.Clock.Hour < 15.9f && Time.time < limit;) yield return null;
            Assert.AreEqual(16f, time.Clock.Hour, 0.2f);
            Assert.AreEqual(day, time.Clock.Day);
            for (float limit = Time.time + 6f; !player.CanAct && !stageDirector.IsPlaying && Time.time < limit;) yield return null;
        }

        [UnityTest, Timeout(100000)]
        public IEnumerator ODiarioSempreDizOQueFazer()
        {
            yield return BeginStory();
            Assert.IsNull(quests.NextStep(), "a primeira missão já está aberta");
            foreach (var mark in new[] { "FatherPhoto", "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "Cena:pao_bento", "Cena:pao_maelis", "Cena:pao_marina", "Cena:pao_fim" }) player.Story.Add(mark);
            StringAssert.Contains("até amanhã", quests.NextStep());
            player.Story.Add("dia_do_telhado");
            StringAssert.Contains("Passar em casa", quests.NextStep());
        }

        [UnityTest, Timeout(200000)]
        public IEnumerator MissaoContinuaDepoisDeCarregar()
        {
            yield return BeginStory();
            foreach (var mark in new[] { "primeira_manha", "Lugar:vila", "Cena:pao_pedido", "Cena:pao_bento" }) player.Story.Add(mark);
            var data = UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture();
            GameSession.Continue(data);
            yield return LoadValley();
            quests = UnityEngine.Object.FindFirstObjectByType<QuestLog>();
            Assert.IsTrue(quests.enabled);
            StringAssert.Contains("(1/3)", GoalNow("boas_vindas"));
        }

        [UnityTest]
        public IEnumerator NoTesteNaoHaMissoes()
        {
            yield return null;
            Assert.IsFalse(UnityEngine.Object.FindFirstObjectByType<QuestLog>().enabled);
            Assert.AreEqual(DisplayStyle.None, UnityEngine.Object.FindFirstObjectByType<Hud>().GetComponent<UIDocument>().rootVisualElement.Q("tab-diary").resolvedStyle.display);
        }

        [UnityTest]
        public IEnumerator MorganaMoraNaMataENaoNaEstrada()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var morgana = GameObject.Find("Morgana");
            Assert.Greater(morgana.transform.position.x, 500f, "ela não espera ninguém na estrada");
            player.GetComponent<HeroCombat>().Shelter(9999f);
            yield return SetHour(10f);
            yield return Cross("vale", "bosque");
            yield return Cross("bosque", "mata");
            player.Teleport((Vector2)morgana.transform.position + Vector2.down * 2.2f, Vector2.up);
            yield return new WaitForSeconds(0.5f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "morgana_casa");
            Assert.Less(Vector2.Distance(GameObject.Find("cabana(Clone)")?.transform.position ?? UnityEngine.Object.FindObjectsByType<SpriteRenderer>(FindObjectsSortMode.None).First(r => r.name == "cabana" && r.transform.position.x > 500f).transform.position, morgana.transform.position), 6f, "fica perto da casa dela");
        }

        [UnityTest]
        public IEnumerator PularACenaDeixaTudoNoLugar()
        {
            GameSettings.Scenes = true;
            GameSession.StartNew("Teste", story: true);
            GameSession.IsBrandNew = true;
            yield return LoadValley();
            yield return new WaitForSeconds(0.5f);
            var director = UnityEngine.Object.FindFirstObjectByType<SceneDirector>();
            yield return Tap(Key.Escape);
            for (float limit = Time.time + 5f; !director.IsAsking && Time.time < limit;) yield return null;
            Assert.IsTrue(director.IsAsking, "pular a cena não pula a escolha");
            yield return Tap(Key.Digit1);
            yield return new WaitForSeconds(0.3f);
            yield return Tap(Key.Escape);
            for (float limit = Time.time + 5f; director.IsPlaying && Time.time < limit;) yield return null;
            Assert.IsTrue(player.CanAct);
            Assert.AreEqual("gentileza", director.AnswerTo("lencois"));
            Assert.That(player.transform.position.x, Is.InRange(100f, 113f));
        }

        /// <summary>O efeito acompanha o herói, e a faixa diz o que ele ganhou e depois sai.</summary>
        [UnityTest]
        public IEnumerator SubirDeNivelTemFesta()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            var banner = UnityEngine.Object.FindFirstObjectByType<Hud>().GetComponent<UIDocument>().rootVisualElement.Q("level-banner");
            Assert.IsFalse(banner.ClassListContains("showing"));
            player.Growth.Gain(player.Growth.Needed);
            Hold(Key.D);
            yield return new WaitForSeconds(0.5f);
            Hold();
            var party = UnityEngine.Object.FindObjectsByType<Effect>(FindObjectsSortMode.None);
            Assert.AreEqual(2, party.Length, "uma camada atrás e outra na frente");
            foreach (var layer in party) Assert.Less(Vector2.Distance(layer.transform.position, player.transform.position), 0.15f, "acompanha quem anda");
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "nivel_0");
            yield return new WaitForSeconds(0.4f);
            Assert.IsTrue(banner.ClassListContains("showing"));
            Assert.AreEqual("Nível 2", banner.Q<Label>("level-title").text);
            StringAssert.Contains("+6 vida", banner.Q<Label>("level-gains").text);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "nivel_1");
            yield return new WaitForSeconds(0.45f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "nivel_2");
            yield return new WaitForSeconds(3.8f);
            Assert.IsFalse(banner.ClassListContains("showing"), "a faixa não fica na frente do jogo");
        }

        /// <summary>Criança fala mais agudo que adulto, e ninguém fica sem voz.</summary>
        [Test]
        public void CadaPessoaFalaNoProprioTom()
        {
            var people = Resources.FindObjectsOfTypeAll<DialogueData>().Where(d => d.IsPerson).ToDictionary(d => d.SpeakerName);
            Assert.Greater(people["Lina"].Voice, people["Morgana"].Voice);
            Assert.Greater(people["Morgana"].Voice, people["Garrick"].Voice);
            foreach (var person in people.Values) Assert.AreNotEqual(1f, person.Voice, person.SpeakerName + " ficou com a voz de fábrica");
        }

        [UnityTest]
        public IEnumerator CadaLivroTemFeiticosProprios([Values("ember_grimoire", "tide_grimoire")] string book)
        {
            player.Growth.Load(15, 0, null);
            yield return EnterRuin();
            HoldItem(book);
            var combat = player.GetComponent<HeroCombat>();
            var troll = (Brute)Enemy.Alive.First(e => e is Brute b && !b.IsDisguised);
            foreach (var spell in new[] { "toque", "segurar", "chao", "especial" })
            {
                combat.Vitals.Restore();
                for (float wait = Time.time + 3f; !combat.IsFree && Time.time < wait;) yield return null;
                yield return Approach(troll, spell == "toque" ? 1.8f : 2.4f);
                // a pancada do troll empurra o herói e desfaz a carga: aqui só o feitiço está em teste
                combat.Shelter(3f);
                float health = troll.Health;
                if (spell == "especial") combat.Special.Add(SpecialGauge.Max);
                if (spell == "segurar")
                {
                    Hold(Key.J);
                    yield return new WaitForSeconds(0.95f);
                    Hold();
                }
                else yield return Tap(spell == "toque" ? Key.J : spell == "chao" ? Key.Q : Key.R);
                float limit = Time.time + 4f;
                while (troll.Health >= health && Time.time < limit) yield return null;
                Assert.Less(troll.Health, health, $"{book}: {spell} deveria acertar");
                if (spell == "especial")
                {
                    yield return new WaitForSeconds(1.5f);
                    Assert.Less(combat.Special.Value, SpecialGauge.Max * 0.5f, "o especial não enche a própria barra");
                }
                yield return new WaitForSeconds(0.6f);
            }
            for (float wait = Time.time + 5f; !player.CanAct && Time.time < wait;) yield return null;
            Assert.IsTrue(player.CanAct);
        }

        /// <summary>O feitiço no chão deixa marca, e ela some sozinha.</summary>
        [UnityTest]
        public IEnumerator FeiticoNoChaoDeixaMarcaQueSome([Values("old_staff", "ember_grimoire", "tide_grimoire")] string book)
        {
            yield return EnterRuin();
            HoldItem(book);
            Assert.AreEqual(0, GroundScar.Count);
            yield return Tap(Key.Q);
            float limit = Time.time + 6f;
            while (GroundScar.Count == 0 && Time.time < limit) yield return null;
            Assert.Greater(GroundScar.Count, 0, "o feitiço deveria marcar o chão");
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            if (!string.IsNullOrEmpty(folder))
            {
                yield return new WaitForSeconds(0.9f);
                yield return Shot(folder, "marca_" + book);
            }
            yield return new WaitForSeconds(4.5f);
            Assert.AreEqual(0, GroundScar.Count, "a marca deveria ter sumido");
        }

        /// <summary>Um golpe em cheio marca a criatura, não o chão.</summary>
        [UnityTest]
        public IEnumerator FeiticoQueAcertaACriaturaNaoMarcaOChao()
        {
            yield return EnterCave();
            HoldItem("old_staff");
            var slime = Enemy.Alive.First(e => e is Slime);
            float health = slime.Health;
            yield return Approach(slime, 1.8f);
            yield return Tap(Key.J);
            float limit = Time.time + 2f;
            while (slime.Health >= health && Time.time < limit) yield return null;
            Assert.Less(slime.Health, health);
            Assert.AreEqual(0, GroundScar.Count);
        }

        /// <summary>Toda criatura tem os próprios sons, e o aviso nunca é o mesmo do golpe nem da dor.</summary>
        [UnityTest]
        public IEnumerator CadaCriaturaTemVozPropria()
        {
            yield return null;
            var used = new HashSet<EnchantedVale.Sound.Sfx>();
            var kinds = Enemy.Alive.Select(e => e.Kind).Distinct().ToArray();
            Assert.GreaterOrEqual(kinds.Length, 6);
            foreach (var kind in kinds)
                foreach (var sound in new[] { kind.Murmur, kind.Warn, kind.Attack, kind.Voice, kind.Death })
                {
                    Assert.AreNotEqual(EnchantedVale.Sound.Sfx.None, sound, kind.DisplayName);
                    Assert.IsTrue(used.Add(sound), $"{kind.DisplayName}: {sound} repetido");
                }
        }

        /// <summary>Cada opção da tela muda o jogo de verdade.</summary>
        [UnityTest]
        public IEnumerator ConfiguracoesMudamOJogo()
        {
            var hud = UnityEngine.Object.FindFirstObjectByType<Hud>().GetComponent<UIDocument>().rootVisualElement;
            GameSettings.ShowClock = GameSettings.ShowHints = false;
            yield return null;
            yield return null;
            Assert.AreEqual(DisplayStyle.None, hud.Q("clock").resolvedStyle.display);
            Assert.AreEqual(DisplayStyle.None, hud.Q("hints").resolvedStyle.display);

            GameSettings.Graphics = GraphicsLevel.Low;
            Assert.AreEqual(GraphicsLevel.Low, GameSettings.Graphics);
            yield return EnterRuin();
            HoldItem("ember_grimoire");
            yield return Tap(Key.Q);
            for (float end = Time.time + 2f; Time.time < end;)
            {
                foreach (var effect in UnityEngine.Object.FindObjectsByType<Effect>(FindObjectsSortMode.None)) Assert.IsNull(effect.GetComponent<UnityEngine.Rendering.Universal.Light2D>(), "no nível baixo, feitiço não joga luz");
                yield return null;
            }
            yield return new WaitForSeconds(3f);
            Assert.AreEqual(0, GroundScar.Count);
            GameSettings.SpellTrails = true;
            Assert.AreEqual(GraphicsLevel.Custom, GameSettings.Graphics);

            GameSettings.CameraShake = false;
            CameraShake.Kick(12f);
            Assert.AreEqual(Vector2.zero, CameraShake.Offset());
        }

        [UnityTest]
        public IEnumerator TrocarATeclaVale()
        {
            yield return EnterCave();
            HoldItem("old_sword");
            var combat = player.GetComponent<HeroCombat>();
            Assert.IsTrue(KeyMap.Assign(Command.Strike, Key.L));
            yield return Tap(Key.J);
            Assert.IsFalse(combat.IsSwinging, "a tecla antiga não golpeia mais");
            yield return Tap(Key.L);
            Assert.IsTrue(combat.IsSwinging);
        }

        [UnityTest]
        public IEnumerator TelaDeVolumeGuardaOValor()
        {
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var menu = UnityEngine.Object.FindFirstObjectByType<MainMenu>();
            Press(menu, "settings");
            var root = menu.GetComponent<UIDocument>().rootVisualElement;
            root.Q<SliderInt>("option-music").value = 35;
            yield return null;
            Assert.AreEqual(0.35f, GameSettings.MusicVolume, 0.001f);
            Press(menu, "tab-video");
            Press(menu, "tab-audio");
            Assert.AreEqual(35, root.Q<SliderInt>("option-music").value);
            root.Q<SliderInt>("option-music").value = 0;
            yield return null;
            Assert.AreEqual("mudo", root.Q("option-music").parent.Q<Label>("value").text);
        }

        [UnityTest]
        public IEnumerator FogoDaLareiraSeMexe()
        {
            var fire = GameObject.Find("House Interior").GetComponentsInChildren<SpriteRenderer>().First(r => r.name == "Fire");
            var seen = new HashSet<Sprite>();
            for (float end = Time.time + 1.2f; Time.time < end;)
            {
                seen.Add(fire.sprite);
                yield return null;
            }
            Assert.Greater(seen.Count, 6);
        }

        [UnityTest]
        public IEnumerator EspecialComCargaNaoDeixaLuzAcesa()
        {
            player.Growth.Load(15, 0, null);
            yield return EnterRuin();
            HoldItem("old_staff");
            var combat = player.GetComponent<HeroCombat>();
            Hold(Key.J);
            yield return new WaitForSeconds(0.95f);
            combat.Special.Add(SpecialGauge.Max);
            Assert.IsTrue(combat.UseSpecial());
            Hold();
            yield return new WaitForSeconds(4f);
            Assert.IsEmpty(UnityEngine.Object.FindObjectsByType<Effect>(FindObjectsSortMode.None).Where(e => e.Elapsed > 3f).ToArray(), "nenhum efeito pode ficar para trás");
        }

        /// <summary>O número do quadro em cena de um efeito, ou -1 se ele não estiver tocando.</summary>
        static int FrameOnScreen(string art) => UnityEngine.Object.FindObjectsByType<Effect>(FindObjectsSortMode.None).Select(e => e.GetComponent<SpriteRenderer>().sprite.name)
            .Where(n => n.Length == art.Length + 3 && n.StartsWith(art + "_")).Select(n => int.Parse(n.Substring(art.Length + 1))).DefaultIfEmpty(-1).Max();

        [UnityTest]
        public IEnumerator CargaMostraQuantoFalta([Values("old_staff", "ember_grimoire", "tide_grimoire")] string book)
        {
            string tint = book switch { "ember_grimoire" => "_fogo", "tide_grimoire" => "_agua", _ => "" };
            yield return EnterRuin();
            HoldItem(book);
            Hold(Key.J);
            var seen = new List<int>();
            float limit = Time.time + 2f;
            while (FrameOnScreen("carga_chao" + tint) < 0 && Time.time < limit)
            {
                int frame = FrameOnScreen("junta_chao" + tint);
                if (frame >= 0) seen.Add(frame);
                yield return null;
            }
            Assert.GreaterOrEqual(FrameOnScreen("carga_chao" + tint), 0, "a carga deveria fechar");
            Assert.Less(seen.First(), 4, "começa quase vazia");
            Assert.GreaterOrEqual(seen.Last(), 13, "e só fecha depois de o desenho encher");
            CollectionAssert.IsOrdered(seen);
            Assert.GreaterOrEqual(FrameOnScreen("pronto_chao" + tint), 0, "o chão avisa que ficou pronto");
            Hold();
            yield return new WaitForSeconds(3f);
            Assert.AreEqual(-1, FrameOnScreen("carga_chao" + tint), "soltou, a carga some");
        }

        [UnityTest]
        public IEnumerator EscudoRepetidoNaoVirouBloqueioPerfeito()
        {
            yield return EnterCave();
            var combat = player.GetComponent<HeroCombat>();
            Vector2 front = (Vector2)player.transform.position + Vector2.up;
            Hold(Key.K);
            yield return null;
            yield return null;
            Hold();
            yield return new WaitForSeconds(0.1f);
            Hold(Key.K);
            yield return null;
            yield return null;
            combat.TakeHit(20f, front, heavy: false);
            Assert.IsFalse(combat.CanCounter, "erguer de novo logo em seguida é só defesa comum");
            Hold();
        }

        [UnityTest]
        public IEnumerator CriaturaReageDeLongeEParaComAMochila()
        {
            player.Growth.Load(15, 0, null);
            yield return EnterRuin();
            var troll = (Brute)Enemy.Alive.First(e => e is Brute b && !b.IsDisguised);
            player.Teleport((Vector2)troll.transform.position + Vector2.down * 8f, Vector2.up);
            yield return new WaitForSeconds(0.3f);
            Vector2 place = troll.transform.position;
            troll.TakeHit(5f, Vector2.zero);
            yield return new WaitForSeconds(1.2f);
            Assert.Greater(Vector2.Distance(troll.transform.position, place), 0.4f, "quem apanha de longe vai atrás");
            yield return Tap(Key.Tab);
            place = troll.transform.position;
            yield return new WaitForSeconds(0.6f);
            Assert.Less(Vector2.Distance(troll.transform.position, place), 0.05f);
            yield return Tap(Key.Tab);
        }

        [UnityTest]
        public IEnumerator FraquezaEResistenciaMudamODano()
        {
            yield return EnterRuin();
            var ghost = Enemy.Alive.First(e => e is Ghost);
            float health = ghost.Health;
            ghost.TakeHit(10f, Vector2.zero, DamageKind.Physical);
            float physical = health - ghost.Health;
            Assert.Less(physical, 10f, "a lâmina quase não pega no fantasma");
            Assert.IsNotNull(GameObject.Find("Affinity Mark"), "um sinal avisa da resistência");
            health = ghost.Health;
            ghost.TakeHit(10f, Vector2.zero, DamageKind.Magic);
            Assert.Greater(health - ghost.Health, 10f, "a magia machuca mais");
        }

        [UnityTest]
        public IEnumerator CriaturaVoltaComOTempo()
        {
            yield return EnterCave();
            var slime = Enemy.Alive.First(e => e is Slime);
            slime.TakeHit(999f, Vector2.zero);
            Assert.IsTrue(slime.IsDead);
            var home = (Vector2)slime.transform.position;
            player.GetComponent<HeroCombat>().Shelter(9999f);
            var rock = ResourceNode.Standing.First(n => n.name == "minerio_cobre");
            for (int i = 0; i < 12 && !rock.IsBroken; i++) rock.Strike(2);
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();

            // sair e voltar logo em seguida não traz ninguém
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position);
            yield return new WaitForSeconds(1.2f);
            Assert.IsTrue(slime.IsDead, "saiu e voltou: ainda vencida");
            time.Clock.ElapsedMinutes += (Comeback.CreatureHours - 1) * 60;
            yield return null; yield return null;
            Assert.IsTrue(slime.IsDead, "ainda não deu o tempo");
            // o jogo salvo lembra
            var saved = UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture();
            Assert.IsTrue(saved.nodes.Any(n => n.id == slime.Id) && saved.nodes.Any(n => n.id == rock.Id));

            player.Teleport(home + Vector2.down * 1.5f);
            yield return new WaitForSeconds(0.3f);
            time.Clock.ElapsedMinutes += 61;
            // na tela, ela não aparece do nada; fora dela, sim
            yield return null;
            yield return null;
            yield return null;
            Assert.IsTrue(slime.IsDead, "nada aparece na frente do jogador");
            player.Teleport(GameObject.Find("House Outside Arrival").transform.position);
            yield return new WaitForSeconds(0.3f);
            yield return null;
            yield return null;
            yield return null;
            Assert.IsFalse(slime.IsDead);
            Assert.IsTrue(rock.IsBroken, "o minério demora mais");
            time.Clock.ElapsedMinutes += (Comeback.ResourceHours - Comeback.CreatureHours) * 60;
            yield return null; yield return null;
            Assert.IsFalse(rock.IsBroken, "o minério voltou");
        }

        /// <summary>O que foi quebrado em outra jornada não pode faltar em um jogo novo.</summary>
        [Test]
        public void JogoNovoComecaComTudoNoLugar()
        {
            Comeback.Leave("teste", 9000);
            GameSession.StartNew("Ana");
            Assert.AreEqual(0, Comeback.Gone.Count);
        }

        [UnityTest]
        public IEnumerator ComerTemGestoECura()
        {
            var combat = player.GetComponent<HeroCombat>();
            var carrot = Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "carrot");
            player.Inventory.Items.Add(carrot, 2);
            HoldItem("carrot");
            combat.Vitals.Hurt(28f);
            yield return Tap(Key.F);
            Assert.IsTrue(combat.IsEating);
            Assert.IsNotNull(GameObject.Find("Food"));
            combat.TakeHit(5f, (Vector2)player.transform.position + Vector2.up, heavy: false);
            Assert.IsFalse(combat.IsEating, "apanhar interrompe");
            Assert.AreEqual(2, player.Inventory.Items.CountOf(carrot), "e a comida não se perde");
            yield return new WaitForSeconds(1f);
            float health = combat.Vitals.Health;
            yield return Tap(Key.F);
            yield return new WaitForSeconds(1.5f);
            Assert.Greater(combat.Vitals.Health, health);
            Assert.AreEqual(1, player.Inventory.Items.CountOf(carrot));
            Assert.IsTrue(player.CanAct);
        }

        [UnityTest]
        public IEnumerator EntraESaiDaGrutaEAbreOBau()
        {
            yield return SetHour(10f);
            var mouth = GameObject.Find("Cave Entrance Outside").transform.position;
            yield return Place(mouth.x, MapHeight - mouth.y);
            yield return Face(Key.W);
            Assert.AreEqual("Entrar na gruta", player.GetComponent<PlayerInteractor>().Hint);
            yield return Tap(Key.E);
            yield return WaitUntilFree();
            Assert.Greater(player.transform.position.x, 215f);
            Assert.IsFalse(UnityEngine.Object.FindFirstObjectByType<Hud>().IsUiAt(new Vector2(320f, 180f)), "o clique no meio da tela é golpe, e não interface");

            var chest = GameObject.Find("Chest").transform.position;
            int coins = player.Inventory.Wallet.Coins;
            yield return Place(chest.x, MapHeight - chest.y + 0.7f);
            yield return Face(Key.W);
            yield return Tap(Key.E);
            Assert.AreEqual(coins + 40, player.Inventory.Wallet.Coins);
            yield return null;
            Assert.AreNotEqual("Abrir", player.GetComponent<PlayerInteractor>().Hint, "só abre uma vez");
        }

        /// <summary>Confere o que recebe o clique de verdade, e não só se o botão existe.</summary>
        [UnityTest]
        public IEnumerator NadaCobreOsBotoes()
        {
            var root = UnityEngine.Object.FindFirstObjectByType<Hud>().GetComponent<UIDocument>().rootVisualElement;
            yield return null;
            yield return null;
            var slot = root.Q("hotbar")[2];
            Reaches(slot);
            using (var click = PointerDownEvent.GetPooled())
            {
                click.target = slot;
                slot.SendEvent(click);
            }
            yield return null;
            Assert.AreEqual(2, player.Inventory.SelectedIndex, "clicar na barra deveria escolher o item");

            yield return Tap(Key.Tab);
            yield return null;
            Reaches(root.Q("tab-people"));
            Reaches(root.Q("tab-bag"));
            Reaches(root.Q("bag-grid")[9]);
            Press(UnityEngine.Object.FindFirstObjectByType<Hud>(), "tab-people");
            yield return null;
            yield return null;
            Assert.AreEqual(DisplayStyle.Flex, root.Q("notebook").resolvedStyle.display);
            Reaches(root.Q("tab-people"));
            Reaches(root.Q("tab-bag"));
            yield return Tap(Key.Tab);

            var shop = UnityEngine.Object.FindFirstObjectByType<ShopWindow>();
            yield return SetHour(10f);
            var cecilia = GameObject.Find("Cecilia").transform;
            yield return Place(cecilia.position.x - 0.9f, MapHeight - cecilia.position.y);
            yield return Face(Key.D);
            yield return Tap(Key.E);
            for (int i = 0; i < 20 && !shop.IsOpen; i++) yield return Tap(Key.E);
            yield return null;
            yield return null;
            foreach (var name in new[] { "tab-buy", "tab-sell", "offer-carrot_seeds", "offer-pumpkin_seeds", "qty-plus", "qty-max", "shop-add", "shop-checkout", "shop-close" }) Reaches(root.Q(name));

            void Reaches(VisualElement wanted)
            {
                var hit = wanted.panel.Pick(wanted.worldBound.center);
                for (var e = hit; e != null; e = e.parent) if (e == wanted) return;
                Assert.Fail($"{wanted.name}: o clique cai em {hit?.name ?? "nada"}");
            }
        }

        IEnumerator WalkUntil(Key key, Func<bool> done)
        {
            Hold(key);
            float limit = Time.time + 6f;
            while (!done() && Time.time < limit) yield return null;
            Hold();
            yield return null;
        }

        /// <summary>Ponto do vilarejo, em tiles a partir do alto.</summary>
        IEnumerator PlaceInVillage(float x, float yFromTop) => Place(x, MapHeight - (156f - yFromTop));

        [UnityTest]
        public IEnumerator MoradoresDoVilarejoConversam([Values("Garrick", "Cecilia", "Dalva", "Thorne", "Bento", "Eleanor", "Ambrose", "Marina", "Orvell", "Davi", "Vessa", "Maelis", "Edith", "Sebastiao", "Rowan", "Livia", "Nyra", "Caio", "Jonas")] string who)
        {
            yield return SetHour(10f);
            var villager = GameObject.Find(who).transform;
            yield return Place(villager.position.x - 0.9f, MapHeight - villager.position.y);
            yield return Face(Key.D);
            Assert.AreEqual("Conversar", player.GetComponent<PlayerInteractor>().Hint);
            yield return Tap(Key.E);
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            Assert.IsTrue(box.IsOpen);
            StringAssert.DoesNotContain("{", box.Session.Line);
            yield return FinishTalking();
            Assert.IsTrue(player.CanAct);
        }

        /// <summary>Vai até o fim da conversa e fecha a banca ou a ferraria, se abrir.</summary>
        IEnumerator FinishTalking()
        {
            var shop = UnityEngine.Object.FindFirstObjectByType<ShopWindow>();
            var forge = UnityEngine.Object.FindFirstObjectByType<ForgeWindow>();
            for (int i = 0; i < 20 && !player.CanAct && !shop.IsOpen && !forge.IsOpen; i++) yield return Tap(Key.E);
            if (shop.IsOpen || forge.IsOpen) yield return Tap(Key.Tab);
        }

        [UnityTest]
        public IEnumerator GarrickDerreteFabricaMelhoraEConserta()
        {
            yield return SetHour(10f);
            var garrick = GameObject.Find("Garrick").transform;
            yield return Place(garrick.position.x - 0.9f, MapHeight - garrick.position.y);
            yield return Face(Key.D);
            yield return Tap(Key.E);
            var forge = UnityEngine.Object.FindFirstObjectByType<ForgeWindow>();
            for (int i = 0; i < 20 && !forge.IsOpen; i++) yield return Tap(Key.E);
            Assert.IsTrue(forge.IsOpen, "a ferraria deveria abrir depois da conversa");
            var bag = player.Inventory;
            Press(forge, "forge-action");
            Assert.AreEqual(0, Count("copper_bar"), "sem minério, não derrete");

            Give("copper_ore", 6);
            Give("iron_ore", 12);
            Give("slime_goo", 2);
            bag.Wallet.Add(200);
            Press(forge, "forge-tab-0");
            Press(forge, "forge-action");
            Press(forge, "forge-action");
            Assert.AreEqual(2, Count("copper_bar"));
            Press(forge, "piece-1");
            for (int i = 0; i < 4; i++) Press(forge, "forge-action");
            Assert.AreEqual(4, Count("iron_bar"));
            Assert.AreEqual(0, Count("iron_ore"));

            // melhora a primeira peça da mochila: a espada velha
            Press(forge, "forge-tab-2");
            Press(forge, "forge-action");
            int sword = Enumerable.Range(0, bag.Items.Capacity).First(i => !bag.Items[i].IsEmpty && bag.Items[i].Item.Id == "old_sword");
            Assert.AreEqual(1, bag.Items[sword].Level);
            Assert.Greater(bag.Items[sword].Damage, bag.Items[sword].Item.Damage);

            Give("copper_bar", 1);
            Press(forge, "forge-tab-1");
            Press(forge, "forge-action");
            Assert.AreEqual(1, Count("iron_sword"));

            Assert.IsFalse(bag.Items.WearOut(sword, 999), "a espada do começo nunca quebra");
            Assert.IsFalse(bag.Items[sword].IsBroken);
            sword = Enumerable.Range(0, bag.Items.Capacity).First(i => !bag.Items[i].IsEmpty && bag.Items[i].Item.Id == "iron_sword");
            bag.Items.Replace(sword, new ItemStack(bag.Items[sword].Item, 1, 0, 1));
            bag.Items.WearOut(sword, 999);
            Assert.IsTrue(bag.Items[sword].IsBroken);
            Give("copper_bar", 1);
            Press(forge, "forge-tab-3");
            Press(forge, "forge-action");
            Assert.AreEqual(0, bag.Items[sword].Wear);
            Assert.AreEqual(1, bag.Items[sword].Level, "o conserto não perde a qualidade");
            yield return Tap(Key.Escape);
            Assert.IsFalse(forge.IsOpen);

            int Count(string id) => Enumerable.Range(0, bag.Items.Capacity).Where(i => !bag.Items[i].IsEmpty && bag.Items[i].Item.Id == id).Sum(i => bag.Items[i].Count);
            void Give(string id, int count) => bag.Items.Add(Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == id), count);
        }

        [UnityTest]
        public IEnumerator ArmaGastaNaoGolpeia()
        {
            yield return EnterCave();
            HoldItem("twin_daggers");
            var combat = player.GetComponent<HeroCombat>();
            var bag = player.Inventory;
            var slime = Enemy.Alive.First(e => e is Slime);
            yield return Approach(slime, 0.9f);
            yield return Tap(Key.J);
            yield return new WaitForSeconds(0.8f);
            Assert.Greater(bag.Selected.Wear, 0, "acertar gasta a arma");
            bag.Items.WearOut(bag.SelectedIndex, 999);
            yield return Tap(Key.J);
            Assert.IsFalse(combat.IsSwinging);
            Assert.IsFalse(bag.Selected.IsEmpty, "gasta, ela continua na mochila");
        }

        [UnityTest]
        public IEnumerator CeciliaCompraEVende()
        {
            yield return SetHour(10f);
            var cecilia = GameObject.Find("Cecilia").transform;
            yield return Place(cecilia.position.x - 0.9f, MapHeight - cecilia.position.y);
            yield return Face(Key.D);
            yield return Tap(Key.E);
            var shop = UnityEngine.Object.FindFirstObjectByType<ShopWindow>();
            for (int i = 0; i < 20 && !shop.IsOpen; i++) yield return Tap(Key.E);
            Assert.IsTrue(shop.IsOpen, "a banca deveria abrir depois da conversa");
            Assert.IsFalse(player.CanAct);

            var bag = player.Inventory;
            int seeds = Count("carrot_seeds");
            Press(shop, "offer-carrot_seeds");
            Press(shop, "qty-plus");
            Press(shop, "qty-plus");
            Press(shop, "shop-add");
            Assert.AreEqual(seeds, Count("carrot_seeds"), "na cesta, ainda não comprou");
            Press(shop, "shop-checkout");
            yield return null;
            Assert.AreEqual(seeds + 3, Count("carrot_seeds"));
            Assert.AreEqual(Wallet.StartingCoins - 12, bag.Wallet.Coins);

            bag.Items.Add(Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "carrot"), 6);
            Press(shop, "tab-sell");
            Press(shop, "offer-carrot");
            Press(shop, "qty-max");
            Press(shop, "shop-add");
            Press(shop, "shop-checkout");
            Assert.AreEqual(0, Count("carrot"));
            Assert.AreEqual(Wallet.StartingCoins - 12 + 30, bag.Wallet.Coins);
            Press(shop, "shop-close");
            yield return null;
            Assert.IsTrue(player.CanAct);

            int Count(string id) => Enumerable.Range(0, bag.Items.Capacity).Where(i => !bag.Items[i].IsEmpty && bag.Items[i].Item.Id == id).Sum(i => bag.Items[i].Count);
        }

        [UnityTest]
        public IEnumerator AmigoReageDeOutroJeito()
        {
            yield return SetHour(10f);
            var garrick = GameObject.Find("Garrick");
            var expression = garrick.GetComponent<NpcExpression>();
            string id = garrick.GetComponent<NpcController>().Talker.Dialogue.Id;
            yield return PlaceInVillage(42f, 48f);
            yield return null;
            Assert.AreEqual(RelationLevel.Stranger, expression.Level);
            player.Relations.Ensure(id, RelationLevel.Close);
            Vector2 post = garrick.transform.position;
            yield return Place(post.x - 2.8f, MapHeight - post.y + 0.4f);
            yield return null;
            yield return null;
            Assert.AreEqual(RelationLevel.Close, expression.Level);
            Assert.IsTrue(expression.IsReacting, "de longe, quem é próximo já nota");
            Assert.AreEqual("brilho", expression.Emotion.name);
            yield return new WaitForSeconds(1.6f);
            Assert.Greater(Vector2.Distance(post, garrick.transform.position), 0.25f, "deveria vir ao encontro");

            yield return PlaceInVillage(42f, 48f);
            yield return new WaitForSeconds(2.5f);
            Assert.Less(Vector2.Distance(post, garrick.transform.position), 0.8f, "e depois voltar ao lugar");
            Assert.AreEqual(RelationLevel.Close, player.Relations.LevelOf("LinaFirstMeeting"), "a irmã já começa próxima");
        }

        [UnityTest]
        public IEnumerator PresenteAproximaEGastaOItem()
        {
            yield return SetHour(10f);
            var garrick = GameObject.Find("Garrick").transform;
            string id = garrick.GetComponent<NpcController>().Talker.Dialogue.Id;
            var bag = player.Inventory;
            var tomato = Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "tomato");
            bag.Items.Add(tomato, 2);
            HoldItem("tomato");
            yield return Place(garrick.position.x - 0.9f, MapHeight - garrick.position.y);
            yield return Face(Key.D);
            var hint = player.GetComponent<PlayerInteractor>();
            Assert.IsNull(hint.GiftHint, "ainda não se conhecem");
            yield return Tap(Key.E);
            yield return FinishTalking();
            yield return null;
            yield return null;
            Assert.AreEqual("Dar tomate", hint.GiftHint);
            yield return Tap(Key.G);
            StringAssert.StartsWith("Tomate!", UnityEngine.Object.FindFirstObjectByType<DialogueBox>().Session.Line);
            yield return FinishTalking();
            Assert.AreEqual(1, bag.Items.CountOf(tomato));
            Assert.AreEqual(Relationships.TalkTrust + Relationships.TrustFor(GiftTaste.Loved), player.Relations.ToArray().First(r => r.person == id).points);
            yield return null;
            Assert.IsNull(hint.GiftHint, "precisa de uns dias até o próximo");

            // no dia seguinte, ele retribui no fim da conversa
            var clock = UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock;
            clock.SkipToMorning();
            yield return SetHour(10f);
            var seeds = Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "carrot_seeds");
            int before = bag.Items.CountOf(seeds);
            yield return Place(garrick.position.x - 0.9f, MapHeight - garrick.position.y);
            yield return Face(Key.D);
            yield return Tap(Key.E);
            yield return FinishTalking();
            Assert.AreEqual(before + 2, bag.Items.CountOf(seeds));
        }

        [UnityTest]
        public IEnumerator FazerCompanhiaConta()
        {
            yield return SetHour(10f);
            var garrick = GameObject.Find("Garrick").transform;
            string id = garrick.GetComponent<NpcController>().Talker.Dialogue.Id;
            player.Relations.Ensure(id, RelationLevel.Acquaintance);
            player.Relations.Talk(id, 0);
            yield return Place(garrick.position.x - 1.4f, MapHeight - garrick.position.y);
            Time.timeScale = 6f;
            int day = UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock.Day;
            float limit = Time.time + 25f;
            while (!player.Relations.KeptCompanyOn(id, day) && Time.time < limit) yield return null;
            Time.timeScale = 1f;
            Assert.IsTrue(player.Relations.KeptCompanyOn(id, day));
        }

        [UnityTest]
        public IEnumerator CriancasSoSaemDeDia()
        {
            var children = new[] { "Clara", "Miguel", "Tomas" }.Select(GameObject.Find).ToArray();
            yield return SetHour(10f);
            foreach (var child in children) Assert.IsTrue(child.GetComponent<SpriteRenderer>().enabled, child.name + " deveria estar na rua de manhã");
            yield return SetHour(19f);
            foreach (var child in children) Assert.IsFalse(child.GetComponent<SpriteRenderer>().enabled, child.name + " deveria estar em casa à noite");
        }

        [UnityTest]
        public IEnumerator MoradorTrabalhaEReage()
        {
            yield return SetHour(10f);
            var garrick = GameObject.Find("Garrick");
            var image = garrick.GetComponent<SpriteRenderer>();
            yield return PlaceInVillage(42f, 48f);
            float limit = Time.time + 4f;
            while (!image.sprite.name.Contains("gestos") && Time.time < limit) yield return null;
            StringAssert.Contains("gestos", image.sprite.name, "deveria estar martelando");

            var expression = garrick.GetComponent<NpcExpression>();
            yield return Place(garrick.transform.position.x - 1.2f, MapHeight - garrick.transform.position.y + 0.3f);
            yield return null;
            yield return null;
            Assert.IsTrue(expression.IsShowingBubble, "deveria notar o herói");
            Assert.IsTrue(expression.IsReacting);
            yield return new WaitForSeconds(1.2f);
            Assert.IsFalse(expression.IsReacting);
            StringAssert.DoesNotContain("gestos", image.sprite.name, "com alguém por perto, para e olha");
        }

        IEnumerator SetHour(float hour)
        {
            UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock.SetHour(hour);
            yield return null;
            yield return new WaitForFixedUpdate();
        }

        static NpcController[] Residents() =>
            UnityEngine.Object.FindObjectsByType<NpcController>(FindObjectsSortMode.None).Where(n => n.transform.position.y > 100f).ToArray();

        [UnityTest]
        public IEnumerator RuasEsvaziamANoite()
        {
            yield return SetHour(10f);
            Assert.AreEqual(26, Residents().Count(n => !n.IsInside), "a Eleanor e a Wren estão na biblioteca");
            yield return SetHour(20f);
            CollectionAssert.AreEquivalent(new[] { "Ambrose", "Vessa" }, Residents().Where(n => !n.IsInside).Select(n => n.name));
            yield return SetHour(23f);
            Assert.AreEqual(0, Residents().Count(n => !n.IsInside));
        }

        [UnityTest]
        public IEnumerator MoradorVaiParaCasaAPe()
        {
            yield return SetHour(18.97f);
            var cecilia = GameObject.Find("Cecilia").GetComponent<NpcController>();
            Assert.IsFalse(cecilia.IsInside);
            Time.timeScale = 5f;
            float limit = Time.time + 6f;
            while (!cecilia.IsTravelling && Time.time < limit) yield return null;
            Assert.IsTrue(cecilia.IsTravelling, "às 19h, ela deveria ir para casa");
            limit = Time.time + 40f;
            while (!cecilia.IsInside && Time.time < limit) yield return null;
            Time.timeScale = 1f;
            Assert.IsTrue(cecilia.IsInside, "deveria ter entrado em casa");
        }

        /// <summary>Anda por todos os trajetos de todos os moradores e confere se há algo sólido no meio.</summary>
        [UnityTest]
        public IEnumerator TrajetosDosMoradoresEstaoLivres()
        {
            yield return null;
            var graph = UnityEngine.Object.FindFirstObjectByType<RoadMap>().Graph;
            var hits = new System.Collections.Generic.List<Collider2D>();
            var problems = new System.Collections.Generic.HashSet<string>();
            foreach (var resident in Residents())
            {
                var routine = (RoutineBlock[])typeof(NpcController).GetField("routine", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).GetValue(resident);
                for (int i = 0; i < routine.Length; i++)
                {
                    var stops = routine[i].stops.Select(x => x.position).ToArray();
                    var starts = routine[i].throughDoor ? new[] { routine[i].door } : stops;
                    foreach (var from in starts)
                    {
                        Check(resident.name, new[] { from }.Concat(graph.FindPath(from, routine[(i + 1) % routine.Length].StreetEnd)).ToArray());
                        Check(resident.name, stops);
                    }
                }
            }
            Assert.IsEmpty(problems, string.Join("\n", problems));

            void Check(string who, Vector2[] path)
            {
                for (int i = 1; i < path.Length; i++)
                    for (float k = 0f; k <= 1f; k += 0.15f / Mathf.Max(0.15f, Vector2.Distance(path[i - 1], path[i])))
                    {
                        var point = Vector2.Lerp(path[i - 1], path[i], k);
                        Physics2D.OverlapCircle(point, 0.12f, ContactFilter2D.noFilter, hits);
                        foreach (var hit in hits)
                            if (!hit.isTrigger && hit.attachedRigidbody == null) problems.Add($"{who}: {hit.name} em {point.x:0.0}, {156f - point.y:0.0}");
                    }
            }
        }

        [UnityTest]
        public IEnumerator BibliotecaTemHorario()
        {
            var hint = player.GetComponent<PlayerInteractor>();
            yield return SetHour(18.5f);
            yield return PlaceInVillage(42f, 28.2f);
            yield return Face(Key.W);
            Assert.AreEqual("Bater", hint.Hint, "às 18h30 já fechou");
            yield return SetHour(11f);
            yield return null;
            Assert.AreEqual("Entrar", hint.Hint);
            yield return Tap(Key.E);
            yield return WaitUntilFree();
            Assert.Greater(player.transform.position.x, 180f);
            var eleanor = GameObject.Find("Eleanor").transform;
            Assert.Greater(eleanor.position.x, 180f, "ela trabalha lá dentro");
            Assert.AreEqual(187.5f, Camera.main.transform.position.x, 0.1f);
            yield return Face(Key.S);
            Assert.AreEqual("Sair", hint.Hint);
            yield return Tap(Key.E);
            yield return WaitUntilFree();
            Assert.Greater(player.transform.position.y, 100f);
        }

        [UnityTest]
        public IEnumerator EleanorEntraParaTrabalhar()
        {
            yield return SetHour(8.97f);
            var eleanor = GameObject.Find("Eleanor").transform;
            Assert.Less(eleanor.position.x, 100f);
            Time.timeScale = 5f;
            float limit = Time.time + 30f;
            while (eleanor.position.x < 100f && Time.time < limit) yield return null;
            Time.timeScale = 1f;
            Assert.Greater(eleanor.position.x, 180f, "às nove, ela deveria entrar na biblioteca");
        }

        [UnityTest]
        public IEnumerator RioBarraEPonteLeva()
        {
            yield return PlaceInVillage(24f, 14.4f);
            Hold(Key.W, Key.LeftShift);
            yield return new WaitForSeconds(1.5f);
            Hold();
            Assert.Less(player.transform.position.y, 156f - 11f, "não pode entrar no rio");

            yield return PlaceInVillage(36f, 15f);
            yield return WalkUntil(Key.W, () => player.transform.position.y > 156f - 8f);
            Assert.Greater(player.transform.position.y, 156f - 8f, "a ponte deveria levar ao outro lado");
        }

        [UnityTest]
        public IEnumerator HeroiPiscaParado()
        {
            var image = player.GetComponent<SpriteRenderer>();
            Time.timeScale = 3f;
            float limit = Time.time + 12f;
            while (!image.sprite.name.Contains("piscar") && Time.time < limit) yield return null;
            Time.timeScale = 1f;
            StringAssert.Contains("piscar", image.sprite.name);
        }

        [UnityTest]
        public IEnumerator PortasEConstrucoesDoVilarejo()
        {
            var doors = UnityEngine.Object.FindObjectsByType<DialogueTrigger>(FindObjectsSortMode.None).Where(d => d.name.StartsWith("porta_")).ToArray();
            Assert.AreEqual(17, doors.Length);
            foreach (var door in doors)
            {
                Vector2 at = door.transform.position;
                yield return Place(at.x, MapHeight - (at.y - 1f));
                Hold(Key.W);
                yield return new WaitForSeconds(0.7f);
                Hold();
                yield return null;
                Assert.Less(player.transform.position.y, at.y + 0.4f, $"não pode atravessar {door.name}");
                Assert.That(player.GetComponent<PlayerInteractor>().Hint, Is.EqualTo("Bater").Or.EqualTo("Examinar").Or.EqualTo("Entrar"), door.name);
            }
        }

        [UnityTest]
        public IEnumerator MoinhoGiraEGalinhaFoge()
        {
            var blades = GameObject.Find("pas").GetComponent<SpriteRenderer>();
            var first = blades.sprite;
            yield return new WaitForSeconds(0.4f);
            Assert.AreNotEqual(first, blades.sprite);

            var chicken = GameObject.Find("Chicken").transform;
            yield return Place(chicken.position.x - 0.5f, MapHeight - chicken.position.y);
            yield return new WaitForSeconds(1f);
            Assert.Greater(Vector2.Distance(chicken.position, player.transform.position), 0.9f, "a galinha deveria se afastar");
        }

        /// <summary>Ponto do interior da casa, em pixels da sala.</summary>
        IEnumerator PlaceInRoom(float x, float yFromTop) => Place(100f + x / 32f, MapHeight - (288f - yFromTop) / 32f);

        IEnumerator Face(Key key)
        {
            Hold(key);
            yield return null;
            yield return null;
            Hold();
            yield return new WaitForSeconds(0.1f);
        }

        IEnumerator WaitUntilFree()
        {
            float limit = Time.time + 5f;
            while (!player.CanAct && Time.time < limit) yield return null;
            Assert.IsTrue(player.CanAct);
            yield return null;
        }

        [UnityTest]
        public IEnumerator EntraESaiDeCasa()
        {
            yield return Place(12f, 20.2f);
            yield return Face(Key.W);
            Assert.AreEqual("Entrar", player.GetComponent<PlayerInteractor>().Hint);
            yield return Tap(Key.E);
            yield return WaitUntilFree();
            Assert.Greater(player.transform.position.x, 100f);
            Assert.AreEqual(106.5f, Camera.main.transform.position.x, 0.05f, "a câmera deveria centrar a sala");

            yield return Face(Key.S);
            Assert.AreEqual("Sair", player.GetComponent<PlayerInteractor>().Hint);
            yield return Tap(Key.E);
            yield return WaitUntilFree();
            Assert.Less(player.transform.position.x, 20f);
            Assert.AreEqual(FacingView.South, view.Facing.View);
        }

        [UnityTest]
        public IEnumerator LinaChamaPeloNome()
        {
            GameSession.StartNew("Ana", "woman");
            yield return LoadValley();
            Assert.AreEqual("woman", player.Appearance.Id);
            StringAssert.StartsWith("heroina_", player.GetComponent<SpriteRenderer>().sprite.name);
            var lina = GameObject.Find("Lina").transform;
            yield return Place(lina.position.x + 0.8f, MapHeight - lina.position.y);
            yield return Face(Key.A);
            yield return Tap(Key.E);
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            Assert.IsTrue(box.IsOpen);
            StringAssert.StartsWith("Ana!", box.Session.Line);
        }

        /// <summary>Leva o herói a um ponto do mapa, em tiles a partir do alto à esquerda.</summary>
        IEnumerator Place(float x, float yFromTop)
        {
            var point = new Vector2(x, MapHeight - yFromTop);
            player.GetComponent<Rigidbody2D>().position = point;
            player.transform.position = point;
            yield return new WaitForFixedUpdate();
            yield return null;
            yield return null;
        }

        [UnityTest]
        public IEnumerator ConversaComMorgana()
        {
            var box = UnityEngine.Object.FindFirstObjectByType<DialogueBox>();
            yield return WalkToMorgana();
            yield return Tap(Key.E);
            Assert.IsTrue(box.IsOpen, "a conversa deveria abrir");
            Assert.AreEqual(0, box.Session.LineIndex);
            StringAssert.StartsWith("...Você", box.Session.Line);

            // durante a conversa, o herói não anda
            Vector2 before = player.transform.position;
            Hold(Key.A);
            yield return new WaitForSeconds(0.4f);
            Assert.Less(Vector2.Distance(before, player.transform.position), 0.05f);
            Hold();
            yield return null;

            for (int i = 0; i < 20 && box.IsOpen; i++) yield return Tap(Key.E);
            Assert.IsFalse(box.IsOpen, "a conversa deveria terminar");
            yield return null;
            Assert.IsTrue(player.CanAct);

            // na segunda vez, a fala é outra
            yield return Tap(Key.E);
            Assert.IsTrue(box.IsOpen);
            StringAssert.StartsWith("Você de novo.", box.Session.Line);
        }

        [UnityTest]
        public IEnumerator MorganaPasseia()
        {
            var morgana = GameObject.Find("Morgana").GetComponent<NpcController>();
            Vector2 start = morgana.transform.position;
            // cuida das ervas por um tempo antes de mudar de canteiro
            for (float limit = Time.time + 14f; Vector2.Distance(start, morgana.transform.position) < 0.6f && Time.time < limit;) yield return null;
            Assert.Greater(Vector2.Distance(start, morgana.transform.position), 0.5f);
            Assert.AreEqual(Gait.Walk, morgana.GetComponent<CharacterView>().Gait);
        }

        IEnumerator WalkToMorgana()
        {
            var morgana = GameObject.Find("Morgana").GetComponent<NpcController>().transform;
            // perto da casa dela, na mesma altura, para não depender de onde ela está na rota
            player.Teleport((Vector2)morgana.position + Vector2.left * 4f, Vector2.right);
            yield return new WaitForFixedUpdate();
            yield return null;
            // corrige o rumo a cada quadro: em um engasgo, o herói pode passar dela
            float limit = Time.time + 9f;
            while (Vector2.Distance(player.transform.position, morgana.position) > 1.15f && Time.time < limit)
            {
                float side = morgana.position.x - player.transform.position.x;
                if (Mathf.Abs(side) > 3f) Hold(side > 0f ? Key.D : Key.A, Key.LeftShift);
                else Hold(side > 0f ? Key.D : Key.A);
                yield return null;
            }
            Hold();
            yield return new WaitForSeconds(0.3f);
            Assert.AreEqual(Gait.Idle, morgana.GetComponent<CharacterView>().Gait, "ela deveria parar perto do herói");
        }

        IEnumerator Tap(Key key)
        {
            Hold(key);
            yield return null;
            Hold();
            yield return null;
        }

        [UnityTest]
        public IEnumerator PlantarRegarDormirEColher()
        {
            var interactor = player.GetComponent<PlayerInteractor>();
            var time = UnityEngine.Object.FindFirstObjectByType<GameTime>();
            var carrots = 0;
            yield return PlantAndWater(1);
            var plot = Array.Find(UnityEngine.Object.FindObjectsByType<SoilPlot>(FindObjectsSortMode.None), p => !p.State.IsEmpty);
            Assert.IsNotNull(plot, "deveria ter plantado");
            Assert.IsTrue(plot.State.Watered);
            Assert.IsNull(interactor.Hint, "regada, não há o que fazer hoje");

            for (int day = 2; day <= 4; day++)
            {
                if (day > 2) yield return Tap(Key.E);
                yield return SleepInBed();
                Assert.AreEqual(day, time.Clock.Day);
                yield return StandAtFirstPlot();
            }
            Assert.IsNull(UnityEngine.Object.FindFirstObjectByType<FloatingIcon>(), "as gotas deveriam ter sumido");
            Assert.IsTrue(plot.State.IsMature);
            Assert.AreEqual("Colher cenoura", interactor.Hint);
            yield return Tap(Key.E);
            Assert.IsTrue(plot.State.IsEmpty);
            var items = player.Inventory.Items;
            for (int i = 0; i < items.Capacity; i++) if (!items[i].IsEmpty && items[i].Item.Id == "carrot") carrots += items[i].Count;
            Assert.AreEqual(2, carrots);
        }

        [UnityTest]
        public IEnumerator DormirSalvaEContinuarDevolveTudo()
        {
            yield return PlantAndWater(1);
            player.Story.Add("MorganaFirstMeeting");
            yield return SleepInBed();
            var saved = SaveFile.Read();
            Assert.IsNotNull(saved, "dormir deveria salvar");

            GameSession.Continue(saved);
            yield return LoadValley();
            var plot = UnityEngine.Object.FindFirstObjectByType<Garden>().Plots[0].State;
            Assert.AreEqual("Teste", player.HeroName);
            Assert.AreEqual(2, UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock.Day);
            Assert.AreEqual("carrot", plot.Crop.Id);
            Assert.AreEqual(1, plot.GrownDays);
            Assert.AreEqual(8, player.Inventory.Items[1].Count);
            Assert.IsTrue(player.Story.Has("MorganaFirstMeeting"));
            Assert.AreEqual(100f + 76f / 32f, player.transform.position.x, 0.2f, "deveria acordar em casa");
        }

        [UnityTest]
        public IEnumerator AnimacaoDePlantarTravaETermina()
        {
            GameSettings.ActionAnimations = true;
            yield return StandAtFirstPlot();
            yield return Tap(Key.Digit2);
            yield return Tap(Key.E);
            var plot = UnityEngine.Object.FindFirstObjectByType<Garden>().Plots[0].State;
            Assert.IsTrue(player.IsLocked);
            Assert.IsTrue(plot.IsEmpty, "a semente só cai no meio do gesto");
            yield return new WaitForSeconds(0.5f);
            Assert.IsFalse(plot.IsEmpty);
            yield return new WaitForSeconds(0.5f);
            Assert.IsTrue(player.CanAct);
            StringAssert.StartsWith("heroi_0", player.GetComponent<SpriteRenderer>().sprite.name, "deveria voltar à animação normal");
        }

        [UnityTest]
        public IEnumerator PausaCongelaEContinua()
        {
            var pause = UnityEngine.Object.FindFirstObjectByType<PauseMenu>();
            yield return Tap(Key.Escape);
            Assert.IsTrue(pause.IsOpen);
            Assert.AreEqual(0f, Time.timeScale);
            Press(pause, "pause-continue");
            yield return null;
            Assert.IsFalse(pause.IsOpen);
            Assert.AreEqual(1f, Time.timeScale);
        }

        [UnityTest]
        public IEnumerator SalvaSozinhoAoMudarDeRegiao()
        {
            yield return new WaitForSeconds(0.3f);
            Assert.IsNull(SaveFile.Latest(), "começar não é mudar de região");
            yield return EnterCave();
            yield return new WaitForSeconds(0.3f);
            var saved = SaveFile.Latest();
            Assert.IsNotNull(saved, "chegar na gruta deveria salvar");
            Assert.IsTrue(saved.IsAuto);
            Assert.AreEqual("gruta", saved.Data.place);
            Assert.IsNotNull(SaveFile.ReadPicture(saved));
            Assert.IsNull(SaveFile.Read(), "o automático não cria um salvo à mão");
        }

        [UnityTest]
        public IEnumerator SalvaNaPausaEVoltaComoEstava()
        {
            var pause = UnityEngine.Object.FindFirstObjectByType<PauseMenu>();
            var combat = player.GetComponent<HeroCombat>();
            combat.Vitals.Hurt(10f);
            float health = combat.Vitals.Health;
            Vector2 place = player.transform.position;
            yield return Tap(Key.Escape);
            Press(pause, "pause-save");
            Press(pause, "space-3");
            Assert.AreEqual(3, SaveFile.Latest().Space);
            Assert.AreEqual(3, GameSession.Space, "dali em diante, a jornada é deste espaço");

            Press(pause, "pause-save");
            long first = SaveFile.Read(3).savedAt;
            Press(pause, "space-3");
            Assert.AreEqual(first, SaveFile.Read(3).savedAt, "salvar por cima pergunta antes");
            Press(pause, "saves-no");
            Press(pause, "space-3");
            Press(pause, "saves-yes");
            Assert.Greater(SaveFile.Read(3).savedAt, first);
            Press(pause, "pause-continue");

            var saved = SaveFile.Latest();
            GameSession.Continue(saved.Data, saved.Space);
            yield return LoadValley();
            Assert.AreEqual(health, player.GetComponent<HeroCombat>().Vitals.Health, 0.01f, "carregar não cura");
            Assert.Less(Vector2.Distance(place, player.transform.position), 0.1f);
        }

        [UnityTest]
        public IEnumerator NaoSalvaComPerigoPorPerto()
        {
            yield return EnterCave();
            yield return new WaitForSeconds(0.3f);
            var saves = UnityEngine.Object.FindFirstObjectByType<SaveManager>();
            Assert.IsFalse(saves.IsInDanger, "na entrada, ninguém viu o herói");
            player.GetComponent<HeroCombat>().Shelter(20f);
            yield return Approach(Enemy.Alive.OfType<Slime>().First(), 1.5f);
            yield return new WaitForSeconds(0.3f);
            Assert.IsTrue(saves.IsInDanger);
            yield return Tap(Key.Escape);
            var pause = UnityEngine.Object.FindFirstObjectByType<PauseMenu>();
            Assert.IsFalse(pause.GetComponent<UIDocument>().rootVisualElement.Q<Button>("pause-save").enabledSelf);
            Press(pause, "pause-continue");
        }

        [UnityTest]
        public IEnumerator MenuCarregaApagaETrocaDeEspaco()
        {
            for (int space = 1; space <= SaveFile.Spaces; space++)
                SaveFile.Write(new SaveData { heroName = "Jogo" + space, journey = "j" + space, day = space, heroPosition = player.transform.position }, space);
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var menu = UnityEngine.Object.FindFirstObjectByType<MainMenu>();
            var root = menu.GetComponent<UIDocument>().rootVisualElement;
            Assert.AreEqual("Continuar: Jogo16, dia 16", root.Q<Button>("continue").text);
            Press(menu, "load");
            Press(menu, "space-16-erase");
            Press(menu, "saves-no");
            Assert.IsTrue(SaveFile.IsTaken(16));
            Press(menu, "space-16-erase");
            Press(menu, "saves-yes");
            Assert.IsFalse(SaveFile.IsTaken(16));
            Press(menu, "saves-back");
            Assert.AreEqual("Continuar: Jogo15, dia 15", root.Q<Button>("continue").text);

            SaveFile.Write(new SaveData { heroName = "Jogo16", journey = "j16" }, 16);
            Press(menu, "new-game");
            root.Q<TextField>("hero-name").value = "Ana";
            Press(menu, "start");
            Assert.IsNull(root.Q("space-2"), "abre na página do jogo mais novo");
            Press(menu, "saves-pager-next");
            Press(menu, "space-2");
            Press(menu, "saves-yes");
            yield return WaitForValley();
            Assert.AreEqual(2, GameSession.Space);
            Assert.AreEqual("Jogo2", SaveFile.Read(2).heroName, "o antigo só sai quando o novo salvar");
            UnityEngine.Object.FindFirstObjectByType<SaveManager>().Save();
            Assert.AreEqual("Ana", SaveFile.Read(2).heroName);
        }

        [UnityTest, Timeout(300000)]
        public IEnumerator PersonalizacaoValeEmTodasAsFolhasEFicaSalva()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            GameSettings.Scenes = false;
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var menu = UnityEngine.Object.FindFirstObjectByType<MainMenu>();
            var root = menu.GetComponent<UIDocument>().rootVisualElement;
            Press(menu, "new-game");
            yield return new WaitForSeconds(1.2f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "criar_1");
            foreach (var (row, times) in new[] { ("skin", 4), ("hairstyle", 1), ("hair", 1), ("coat", 4), ("scarf", 3), ("trousers", 2), ("accessory", 1) })
                for (int i = 0; i < times; i++) Press(menu, $"look-{row}-next");
            yield return new WaitForSeconds(0.3f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "criar_2");
            Press(menu, "appearance-woman");
            Press(menu, "look-accessory-back");
            Press(menu, "look-accessory-back");
            Press(menu, "hero-turn");
            yield return new WaitForSeconds(0.3f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "criar_3");
            Press(menu, "look-accessory-next");
            Press(menu, "look-accessory-next");
            root.Q<TextField>("hero-name").value = "Ana";
            Press(menu, "start");
            yield return WaitForValley();
            yield return new WaitForSeconds(1.5f);
            var hero = UnityEngine.Object.FindFirstObjectByType<PlayerController>();
            var look = GameSession.Look;
            Assert.AreEqual((4, 1, 4, 1, 1), (look.skin, look.hair, look.coat, look.hairstyle, look.accessory));
            Assert.AreEqual("woman", hero.Appearance.Id);
            var catalog = Resources.FindObjectsOfTypeAll<GameCatalog>().First();
            var plain = catalog.Appearance("woman");
            Assert.AreNotSame(plain, hero.Appearance);
            Assert.AreNotSame(plain.WeaponFrames(WeaponStyle.Sword)[0].texture, hero.Appearance.WeaponFrames(WeaponStyle.Sword)[0].texture);
            Assert.AreEqual(plain.WeaponFrames(WeaponStyle.Sword)[9].pivot, hero.Appearance.WeaponFrames(WeaponStyle.Sword)[9].pivot, "a mesma folha, só com outra roupa");
            Assert.AreEqual(plain.LifeFrames.Length, hero.Appearance.LifeFrames.Length);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "criar_jogo");
            UnityEngine.Object.FindFirstObjectByType<SaveManager>().Save();
            Assert.AreEqual(look, SaveFile.Latest().Data.look);
        }

        [UnityTest]
        public IEnumerator MenuComecaJogoNovoComONome()
        {
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var menu = UnityEngine.Object.FindFirstObjectByType<MainMenu>();
            var root = menu.GetComponent<UIDocument>().rootVisualElement;
            Assert.IsFalse(root.Q<Button>("continue").enabledSelf, "sem jogo salvo, não há o que continuar");
            Press(menu, "new-game");
            Press(menu, "appearance-woman");
            yield return null;
            var nameField = root.Q<TextField>("hero-name");
            var focused = root.focusController.focusedElement as VisualElement;
            Assert.IsTrue(focused != null && (focused == nameField || nameField.Contains(focused)), "deveria dar para digitar o nome logo depois da escolha");
            nameField.value = "Ana";
            Press(menu, "start");
            Press(menu, "start");
            yield return WaitForValley();
            Assert.AreEqual("woman", UnityEngine.Object.FindFirstObjectByType<PlayerController>().Appearance.Id);
            Assert.AreEqual("Ana", UnityEngine.Object.FindFirstObjectByType<PlayerController>().HeroName);
            Assert.IsTrue(GameSession.IsStory);
            var bag = UnityEngine.Object.FindFirstObjectByType<PlayerController>().Inventory.Items;
            var owned = Enumerable.Range(0, bag.Capacity).Where(i => !bag[i].IsEmpty).Select(i => bag[i].Item.Id).ToArray();
            CollectionAssert.AreEquivalent(new[] { "carrot_seeds", "kale_seeds" }, owned, "regador, espada e escudo são encontrados");
            CollectionAssert.DoesNotContain(owned, "old_staff", "na história, a magia ainda vai ser encontrada");
            Assert.IsNull(GameObject.Find("Ruin Stairs"), "a ruína é só do teste");
            Assert.IsTrue(UnityEngine.Object.FindFirstObjectByType<SaveManager>().Capture().isStory);
        }

        [UnityTest]
        public IEnumerator MenuTesteAbreComTudo()
        {
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var menu = UnityEngine.Object.FindFirstObjectByType<MainMenu>();
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            yield return new WaitForSecondsRealtime(1.6f);
            if (!string.IsNullOrEmpty(folder)) yield return Shot(folder, "menu_teste");
            Press(menu, "test-game");
            Press(menu, "start");
            yield return WaitForValley();
            Assert.IsFalse(GameSession.IsStory);
            var hero = UnityEngine.Object.FindFirstObjectByType<PlayerController>();
            var bag = hero.Inventory.Items;
            CollectionAssert.Contains(Enumerable.Range(0, bag.Capacity).Where(i => !bag[i].IsEmpty).Select(i => bag[i].Item.Id), "tide_grimoire");
            Assert.IsNotNull(GameObject.Find("Ruin Stairs"));
            Assert.IsFalse(UnityEngine.Object.FindFirstObjectByType<SaveManager>().Save(), "o teste não é salvo");
            Assert.IsNull(SaveFile.Latest());
            yield return Tap(Key.Escape);
            var pause = UnityEngine.Object.FindFirstObjectByType<PauseMenu>().GetComponent<UIDocument>().rootVisualElement;
            Assert.IsFalse(pause.Q<Button>("pause-save").enabledSelf);
            StringAssert.Contains("não é salvo", pause.Q<Label>("pause-warning").text);
        }

        [UnityTest]
        public IEnumerator ConfiguracaoDesligaAsAnimacoes()
        {
            GameSettings.ActionAnimations = true;
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var menu = UnityEngine.Object.FindFirstObjectByType<MainMenu>();
            Press(menu, "settings");
            Press(menu, "tab-play");
            Press(menu, "option-animations");
            Assert.IsFalse(GameSettings.ActionAnimations);
            Assert.AreEqual("não", menu.GetComponent<UIDocument>().rootVisualElement.Q("option-animations").Q<Label>("value").text);
        }

        [UnityTest]
        public IEnumerator CliqueDoMouseFuncionaNoMenuENoInventario()
        {
            if (Application.isBatchMode) Assert.Ignore("Sem janela, a Unity não entrega o mouse à interface. Rode ./testar.sh --mouse.");
            var mouse = InputSystem.AddDevice<Mouse>("TestMouse");
            try
            {
                yield return Tap(Key.Tab);
                var slots = UnityEngine.Object.FindFirstObjectByType<Hud>().GetComponent<UIDocument>().rootVisualElement.Q("bag-grid");
                var other = player.Inventory.Items[9].Item;
                yield return Click(mouse, slots[0]);
                yield return Click(mouse, slots[9]);
                Assert.AreSame(other, player.Inventory.Items[0].Item, "os dois espaços trocam de conteúdo");
                Assert.AreEqual("watering_can", player.Inventory.Items[9].Item.Id);

                yield return SceneManager.LoadSceneAsync("MainMenu");
                yield return null;
                var root = UnityEngine.Object.FindFirstObjectByType<MainMenu>().GetComponent<UIDocument>().rootVisualElement;
                yield return Click(mouse, root.Q("new-game"));
                Assert.AreEqual(DisplayStyle.Flex, root.Q("naming").resolvedStyle.display);
            }
            finally { InputSystem.RemoveDevice(mouse); }
        }

        static IEnumerator Click(Mouse mouse, VisualElement element)
        {
            yield return null;
            var panel = element.panel.visualTree.worldBound;
            var center = element.worldBound.center;
            var position = new Vector2(center.x / panel.width * Screen.width, Screen.height - center.y / panel.height * Screen.height);
            InputSystem.QueueStateEvent(mouse, new MouseState { position = position });
            yield return null;
            InputSystem.QueueStateEvent(mouse, new MouseState { position = position }.WithButton(UnityEngine.InputSystem.LowLevel.MouseButton.Left));
            yield return null;
            yield return null;
            InputSystem.QueueStateEvent(mouse, new MouseState { position = position });
            yield return null;
            yield return null;
        }

        /// <summary>O menu escurece antes de entrar no jogo.</summary>
        static IEnumerator WaitForValley()
        {
            float limit = Time.realtimeSinceStartup + 10f;
            while (UnityEngine.Object.FindFirstObjectByType<PlayerController>() == null && Time.realtimeSinceStartup < limit) yield return null;
            yield return null;
        }

        [UnityTest]
        public IEnumerator TelaInicialTemVidaEOlhosQueSeFecham()
        {
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var scene = UnityEngine.Object.FindFirstObjectByType<TitleScene>();
            var smoke = scene.transform.Find("Smoke").GetComponent<SpriteRenderer>();
            var before = smoke.sprite;
            yield return new WaitForSecondsRealtime(0.4f);
            Assert.AreNotEqual(before, smoke.sprite, "a fumaça sobe");
            scene.Peek(1);
            yield return null;
            Assert.IsTrue(scene.IsWatched);
            yield return new WaitForSecondsRealtime(6f);
            var veil = UnityEngine.Object.FindFirstObjectByType<MainMenu>().GetComponent<UIDocument>().rootVisualElement.Q("veil");
            Assert.AreEqual(0f, veil.resolvedStyle.opacity, 0.01f, "a noite abriu por completo");
            Assert.AreEqual(PickingMode.Ignore, veil.pickingMode, "e o escuro não segura o clique");
        }

        [UnityTest]
        public IEnumerator CreditosAbremSobemEVoltam()
        {
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var menu = UnityEngine.Object.FindFirstObjectByType<MainMenu>();
            var root = menu.GetComponent<UIDocument>().rootVisualElement;
            Press(menu, "open-credits");
            Assert.AreEqual(DisplayStyle.None, root.Q("home").style.display.value);
            Assert.Greater(root.Q("credits-roll").childCount, 15);
            yield return new WaitForSecondsRealtime(1f);
            var lines = root.Q("credits-roll").Children().ToList();
            for (int i = 1; i < lines.Count; i++) Assert.GreaterOrEqual(lines[i].layout.yMin, lines[i - 1].layout.yMax - 0.5f, "nenhuma linha por cima da outra");
            Assert.IsTrue(lines.All(l => l.layout.height > 10f), "cada linha com a altura da letra");
            Assert.Less(root.Q("credits-roll").resolvedStyle.translate.y, -5f, "o texto sobe sozinho");
            Press(menu, "credits-back");
            Assert.AreEqual(DisplayStyle.None, root.Q("credits").style.display.value);
            Assert.AreEqual(DisplayStyle.Flex, root.Q("home").style.display.value);
        }

        static void Press(Component owner, string buttonName)
        {
            var button = owner.GetComponent<UIDocument>().rootVisualElement.Q<Button>(buttonName);
            using var submit = NavigationSubmitEvent.GetPooled();
            submit.target = button;
            button.SendEvent(submit);
        }

        [UnityTest]
        public IEnumerator InventarioAbreEPausaOTempo()
        {
            var hud = UnityEngine.Object.FindFirstObjectByType<Hud>();
            var clock = UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock;
            yield return Tap(Key.Tab);
            Assert.IsTrue(hud.IsBagOpen);
            float hour = clock.Hour;
            yield return new WaitForSeconds(0.3f);
            Assert.AreEqual(hour, clock.Hour);
            yield return Tap(Key.Tab);
            Assert.IsFalse(hud.IsBagOpen);
            yield return new WaitForSeconds(0.3f);
            Assert.Greater(clock.Hour, hour);
        }

        [UnityTest]
        public IEnumerator LampiaoAcendeANoite()
        {
            var lamp = GameObject.Find("lampiao").GetComponentInChildren<UnityEngine.Rendering.Universal.Light2D>(true);
            yield return null;
            Assert.IsFalse(lamp.enabled);
            UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock.SetHour(22f);
            yield return null;
            yield return null;
            Assert.IsTrue(lamp.enabled);
        }

        // canteiros: colunas em x = 3,7 a 7,7; primeira fila com centro em y = 21,24
        IEnumerator StandAtFirstPlot(int column = 0)
        {
            yield return Place(3.7f + column, 22.05f);
            Hold(Key.W);
            yield return null;
            yield return null;
            Hold();
            yield return new WaitForSeconds(0.1f);
        }

        IEnumerator PlantAndWater(int count)
        {
            for (int i = 0; i < count; i++)
            {
                yield return StandAtFirstPlot(i);
                yield return Tap(Key.Digit2);
                yield return Tap(Key.E);
                yield return Tap(Key.Digit1);
                yield return Tap(Key.E);
            }
        }

        IEnumerator SleepInBed()
        {
            yield return PlaceInRoom(76, 130);
            yield return Face(Key.A);
            Assert.AreEqual("Dormir até amanhecer", player.GetComponent<PlayerInteractor>().Hint);
            yield return Tap(Key.E);
            float limit = Time.time + 5f;
            while (!player.CanAct && Time.time < limit) yield return null;
            Assert.IsTrue(player.CanAct, "deveria ter acordado");
        }

        // passa por quase todas as telas: em máquina ocupada, vai além dos 3 minutos de costume
        [UnityTest, Timeout(600000)]
        public IEnumerator CapturasParaRevisao()
        {
            var folder = Environment.GetEnvironmentVariable("VALE_SHOTS");
            if (string.IsNullOrEmpty(folder)) Assert.Ignore("Defina VALE_SHOTS para gerar capturas.");
            var clock = UnityEngine.Object.FindFirstObjectByType<GameTime>().Clock;

            yield return Shot(folder, "casa");
            GameSettings.ActionAnimations = true;
            for (int i = 0; i < 2; i++)
            {
                yield return StandAtFirstPlot(i);
                yield return Tap(Key.Digit2);
                yield return Tap(Key.E);
                yield return new WaitForSeconds(0.40f);
                if (i == 1) yield return Shot(folder, "plantando");
                yield return new WaitForSeconds(0.6f);
                yield return Tap(Key.Digit1);
                yield return Tap(Key.E);
                yield return new WaitForSeconds(0.40f);
                if (i == 1) yield return Shot(folder, "regando");
                yield return new WaitForSeconds(0.6f);
            }
            GameSettings.ActionAnimations = false;
            for (int i = 0; i < 2; i++)
            {
                UnityEngine.Object.FindFirstObjectByType<GameTime>().SleepUntilMorning();
                clock.SetHour(9f);
                foreach (var plot in UnityEngine.Object.FindObjectsByType<SoilPlot>(FindObjectsSortMode.None)) if (i == 0) plot.State.Water();
            }
            foreach (var plot in UnityEngine.Object.FindObjectsByType<SoilPlot>(FindObjectsSortMode.None)) plot.State.Water();
            UnityEngine.Object.FindFirstObjectByType<GameTime>().SleepUntilMorning();
            clock.SetHour(9f);
            yield return StandAtFirstPlot(1);
            yield return Shot(folder, "colheita");
            yield return Place(12f, 20.2f);
            clock.SetHour(20f);
            yield return null;
            yield return Shot(folder, "porta");
            yield return PlaceInRoom(208, 236);
            yield return Face(Key.W);
            yield return Shot(folder, "interior_noite");
            clock.SetHour(9f);
            yield return null;
            yield return Shot(folder, "interior_dia");
            var lina = GameObject.Find("Lina").transform;
            yield return Place(lina.position.x + 0.8f, MapHeight - lina.position.y);
            yield return Face(Key.A);
            yield return Tap(Key.E);
            yield return Tap(Key.E);
            yield return Shot(folder, "lina");
            for (int i = 0; i < 20 && !player.CanAct; i++) yield return Tap(Key.E);
            clock.SetHour(9f);
            yield return Tap(Key.Tab);
            yield return Shot(folder, "inventario");
            yield return Tap(Key.Tab);
            yield return Place(12.4f, 21.1f);
            yield return WalkToMorgana();
            yield return Tap(Key.E);
            yield return Tap(Key.E);
            yield return Shot(folder, "morgana");
            for (int i = 0; i < 20 && !player.CanAct; i++) yield return Tap(Key.E);

            yield return Place(25.4f, 18.9f);
            yield return Shot(folder, "pedras");
            yield return Place(41f, 19.4f);
            yield return Shot(folder, "vale_estrada");
            yield return Place(36.4f, 20.6f);
            yield return Tap(Key.E);
            yield return Tap(Key.E);
            yield return Shot(folder, "placa");
            for (int i = 0; i < 20 && !player.CanAct; i++) yield return Tap(Key.E);

            yield return Place(34.6f, 23.6f);
            Hold(Key.S);
            yield return new WaitForSeconds(0.5f);
            Hold();
            yield return Shot(folder, "estrada_fechada");
            yield return Place(47f, 11.4f);
            Hold(Key.W);
            yield return new WaitForSeconds(0.5f);
            clock.SetHour(18.75f);
            yield return null;
            yield return Shot(folder, "portao");
            clock.SetHour(22f);
            yield return null;
            yield return Shot(folder, "portao_noite");
            foreach (float hour in new[] { 10f, 20.5f })
            {
                string part = hour < 12f ? "_dia" : "_noite";
                clock.SetHour(hour);
                foreach (var (name, x, y) in new[] { ("praca", 42f, 38.6f), ("loja", 31f, 36.2f), ("ferraria", 58f, 37.2f), ("biblioteca", 42.6f, 29.6f), ("entrada", 42f, 52f),
                    ("estalagem", 57f, 26.4f), ("pedra", 12f, 26.4f), ("moinho", 10.6f, 41.4f), ("cabana", 26f, 26.4f), ("carpintaria", 12.6f, 36.2f), ("celeiro", 73f, 37f), ("espantalho", 77.6f, 42.6f), ("lago", 24.6f, 37.8f), ("sul", 62f, 47.8f), ("ponte", 36f, 12f), ("rio", 25f, 14.6f), ("bosque", 37f, 7f) })
                {
                    yield return PlaceInVillage(x, y);
                    yield return Shot(folder, "vila_" + name + part);
                }
            }
            foreach (var (room, x, y, hour) in new[] { ("estalagem", 147f, 3.4f, 12.8f), ("estalagem_noite", 148f, 2.6f, 20.5f), ("biblioteca", 188f, 3.4f, 11f) })
            {
                yield return SetHour(hour);
                yield return Place(x, MapHeight - y);
                yield return new WaitForSeconds(0.6f);
                yield return Shot(folder, "sala_" + room);
            }
            yield return SetHour(10f);
            yield return PlaceInVillage(36f, 7.2f);
            yield return Shot(folder, "gruta_entrada");
            player.Growth.Load(12, 260, new[] { 2, 1, 1, 0, 1, 0, 0, 0, 2 });
            player.GetComponent<HeroCombat>().Vitals.Restore();
            HoldItem("old_sword");
            foreach (var (place, x, y) in new[] { ("gruta_centro", 548f, 500f), ("gruta_fungos", 214f, 470f), ("gruta_slimes", 850f, 500f), ("gruta_bau", 548f, 200f) })
            {
                player.Teleport(new Vector2(220f + x / 32f, (800f - y) / 32f), Vector2.up);
                yield return new WaitForSeconds(place == "gruta_fungos" ? 0.2f : 1.1f);
                yield return Shot(folder, place);
            }
            var target = Enemy.Alive.First(e => e is Slime);
            yield return Approach(target, 1f);
            yield return Tap(Key.J);
            yield return new WaitForSeconds(0.13f);
            yield return Shot(folder, "gruta_golpe");
            var fighter = player.GetComponent<HeroCombat>();
            fighter.Vitals.Restore();
            yield return EnterRuin();
            foreach (var (name, x, y) in new[] { ("ruina_centro", 640f, 610f), ("ruina_troll", 560f, 300f), ("ruina_raiz", 960f, 540f), ("ruina_fantasma", 320f, 520f) })
            {
                player.Teleport(new Vector2(270f + x / 32f, (928f - y) / 32f), Vector2.up);
                yield return new WaitForSeconds(0.9f);
                fighter.Vitals.Restore();
                yield return Shot(folder, name);
            }
            HoldItem("old_staff");
            var victim = Enemy.Alive.First(e => e is Brute b && !b.IsDisguised);
            foreach (var (name, key, wait) in new[] { ("magia_circulo", Key.Q, 0.72f), ("magia_eclipse", Key.R, 0.75f), ("magia_eclipse_fim", Key.None, 0.42f) })
            {
                fighter.Vitals.Restore();
                if (key != Key.None)
                {
                    yield return Approach(victim, 3f);
                    fighter.Special.Add(SpecialGauge.Max);
                    yield return Tap(key);
                }
                yield return new WaitForSeconds(wait);
                yield return Shot(folder, name);
            }
            yield return new WaitForSeconds(1.5f);
            fighter.Vitals.Restore();
            yield return Approach(victim, 3.6f);
            Hold(Key.J);
            yield return new WaitForSeconds(0.85f);
            yield return Shot(folder, "magia_carga");
            Hold();
            yield return new WaitForSeconds(0.4f);
            yield return Shot(folder, "magia_orbe");
            HoldItem("old_sword");
            yield return new WaitForSeconds(0.8f);
            fighter.Vitals.Restore();
            fighter.Special.Add(SpecialGauge.Max);
            player.Teleport(new Vector2(270f + 640f / 32f, (928f - 600f) / 32f), Vector2.down);
            yield return new WaitForFixedUpdate();
            yield return Tap(Key.R);
            yield return new WaitForSeconds(0.9f);
            yield return Shot(folder, "especial_espada");
            yield return new WaitForSeconds(2f);
            fighter.Vitals.Restore();
            foreach (var (item, key, waits) in new[]
            {
                ("old_sword", Key.R, new[] { 0.45f, 0.35f, 0.42f, 0.18f, 0.25f }), ("twin_daggers", Key.J, new[] { 0.12f }), ("hunting_spear", Key.J, new[] { 0.24f }), ("war_hammer", Key.J, new[] { 0.3f, 0.28f }),
                ("war_hammer", Key.R, new[] { 0.95f }), ("yew_bow", Key.J, new[] { 0.32f, 0.2f }), ("iron_crossbow", Key.J, new[] { 0.32f }), ("throwing_knives", Key.R, new[] { 0.4f }),
                ("ember_grimoire", Key.J, new[] { 0.42f }), ("ember_grimoire", Key.Q, new[] { 1.1f }), ("ember_grimoire", Key.R, new[] { 0.95f, 0.4f }),
                ("tide_grimoire", Key.J, new[] { 0.5f }), ("tide_grimoire", Key.Q, new[] { 1.1f }), ("tide_grimoire", Key.R, new[] { 0.8f, 0.3f, 0.3f }),
            })
            {
                HoldItem(item);
                fighter.Vitals.Restore();
                fighter.Special.Add(SpecialGauge.Max);
                player.Teleport(new Vector2(270f + 640f / 32f, (928f - 600f) / 32f), Vector2.right);
                yield return new WaitForFixedUpdate();
                yield return Tap(key);
                for (int i = 0; i < waits.Length; i++)
                {
                    yield return new WaitForSeconds(waits[i]);
                    yield return Shot(folder, $"arma_{item}_{key}_{i}");
                }
                yield return new WaitForSeconds(1.8f);
            }
            foreach (var book in new[] { "old_staff", "ember_grimoire", "tide_grimoire" })
            {
                HoldItem(book);
                fighter.Vitals.Restore();
                player.Teleport(new Vector2(270f + 640f / 32f, (928f - 600f) / 32f), Vector2.right);
                yield return new WaitForFixedUpdate();
                Hold(Key.J);
                yield return new WaitForSeconds(0.5f);
                yield return Shot(folder, "carga_" + book + "_0");
                yield return new WaitForSeconds(0.31f);
                yield return Shot(folder, "carga_" + book + "_1");
                yield return new WaitForSeconds(0.5f);
                yield return Shot(folder, "carga_" + book + "_2");
                Hold();
                yield return new WaitForSeconds(0.6f);
            }
            yield return EnterCave();
            fighter.Vitals.Restore();
            HoldItem("old_sword");
            player.Growth.Gain(player.Growth.Needed);
            yield return new WaitForSeconds(0.42f);
            yield return Shot(folder, "subiu_de_nivel");
            yield return new WaitForSeconds(1f);
            fighter.Vitals.Hurt(50f);
            player.Inventory.Items.Add(Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "pumpkin"), 1);
            HoldItem("pumpkin");
            yield return Tap(Key.F);
            yield return new WaitForSeconds(0.4f);
            yield return Shot(folder, "comendo");
            yield return new WaitForSeconds(1.2f);
            fighter.TakeHit(500f, (Vector2)player.transform.position + Vector2.up, heavy: false);
            yield return new WaitForSeconds(0.5f);
            yield return Shot(folder, "derrota_0");
            yield return new WaitForSeconds(1f);
            yield return Shot(folder, "derrota_1");
            yield return WaitUntilFree();
            yield return SetHour(10f);
            yield return PlaceInVillage(33f, 15f);
            yield return Shot(folder, "pesca");
            yield return SetHour(17.2f);
            yield return PlaceInVillage(42f, 41.6f);
            yield return Shot(folder, "vila_entardecer");
            yield return SetHour(10f);
            yield return PlaceInVillage(42f, 38.6f);
            yield return Shot(folder, "vila_manha");
            foreach (var (place, x, y) in new[] { ("gesto_ferraria", 56.6f, 38.2f), ("gesto_oficina", 10.6f, 38.2f), ("gesto_campo", 70.4f, 45.6f), ("gesto_praca", 42f, 42.6f), ("gesto_biblioteca", 42f, 32.2f), ("balanco", 36f, 44.6f), ("varal", 11f, 47f) })
            {
                yield return PlaceInVillage(x, y);
                yield return new WaitForSeconds(1.2f);
                yield return Shot(folder, "vila_" + place);
            }
            foreach (var who in new[] { "Garrick", "Cecilia", "Dalva", "Thorne", "Bento", "Eleanor", "Ambrose", "Marina", "Orvell", "Davi", "Vessa", "Maelis", "Edith", "Sebastiao", "Rowan", "Livia", "Nyra", "Caio", "Hazel", "Rosa", "Otavio", "Teresa", "Ysla", "Naevra", "Clara", "Miguel", "Tomas" })
            {
                var villager = GameObject.Find(who).transform;
                yield return Place(villager.position.x - 0.9f, MapHeight - villager.position.y);
                yield return Face(Key.D);
                yield return Tap(Key.E);
                yield return Tap(Key.E);
                yield return Shot(folder, "vila_" + who.ToLowerInvariant());
                if (who == "Garrick")
                {
                    var forge = UnityEngine.Object.FindFirstObjectByType<ForgeWindow>();
                    for (int i = 0; i < 20 && !forge.IsOpen; i++) yield return Tap(Key.E);
                    foreach (var (id, count) in new[] { ("copper_ore", 9), ("iron_ore", 4), ("iron_bar", 3), ("copper_bar", 4), ("slime_goo", 5) })
                        player.Inventory.Items.Add(Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == id), count);
                    player.Inventory.Wallet.Add(120);
                    Press(forge, "forge-tab-0");
                    yield return Shot(folder, "ferraria_derreter");
                    Press(forge, "forge-tab-1");
                    Press(forge, "piece-6");
                    yield return Shot(folder, "ferraria_fabricar");
                    Press(forge, "forge-tab-2");
                    Press(forge, "forge-action");
                    yield return Shot(folder, "ferraria_melhorar");
                    var pack = player.Inventory.Items;
                    for (int i = 0; i < pack.Capacity; i++) if (pack[i].Endurance > 0) pack.WearOut(i, 25 + i * 9);
                    Press(forge, "forge-tab-3");
                    yield return Shot(folder, "ferraria_consertar");
                }
                if (who == "Cecilia")
                {
                    var shop = UnityEngine.Object.FindFirstObjectByType<ShopWindow>();
                    for (int i = 0; i < 20 && !shop.IsOpen; i++) yield return Tap(Key.E);
                    var carrot = Resources.FindObjectsOfTypeAll<ItemData>().First(x => x.Id == "carrot");
                    player.Inventory.Items.Add(carrot, 6);
                    Press(shop, "offer-kale_seeds");
                    Press(shop, "shop-add");
                    Press(shop, "offer-tomato_seeds");
                    Press(shop, "qty-plus");
                    yield return Shot(folder, "loja");
                    Press(shop, "tab-sell");
                    Press(shop, "qty-plus");
                    Press(shop, "shop-add");
                    yield return Shot(folder, "loja_vender");
                }
                yield return FinishTalking();
            }
            yield return Tap(Key.Tab);
            Press(UnityEngine.Object.FindFirstObjectByType<Hud>(), "tab-hero");
            Press(UnityEngine.Object.FindFirstObjectByType<Hud>(), "talent-KeenEye");
            yield return Shot(folder, "talentos");
            Press(UnityEngine.Object.FindFirstObjectByType<Hud>(), "tab-people");
            yield return Shot(folder, "pessoas");
            yield return Tap(Key.Tab);
            yield return Tap(Key.Escape);
            yield return Shot(folder, "pausa");
            Press(UnityEngine.Object.FindFirstObjectByType<PauseMenu>(), "pause-continue");

            // uma lista como a de quem já joga: três jornadas, uma com salvo à mão e automático
            var keeper = UnityEngine.Object.FindFirstObjectByType<SaveManager>();
            keeper.SaveIn(1);
            foreach (var (spot, space) in new[] { ("Cave Entrance Inside", 2), ("Ruin Stairs Inside", 3) })
            {
                var spotObject = GameObject.Find(spot);
                if (spotObject == null) continue;
                player.Teleport(spotObject.transform.position, Vector2.up);
                yield return new WaitForSeconds(0.5f);
                keeper.SaveIn(space);
            }
            yield return Tap(Key.Escape);
            var pauseMenu = UnityEngine.Object.FindFirstObjectByType<PauseMenu>();
            Press(pauseMenu, "pause-save");
            yield return Shot(folder, "salvar");
            Press(pauseMenu, "space-1");
            yield return Shot(folder, "salvar_pergunta");
            Press(pauseMenu, "saves-no");
            Press(pauseMenu, "saves-back");
            Press(pauseMenu, "pause-continue");
            yield return SceneManager.LoadSceneAsync("MainMenu");
            yield return null;
            var menu = UnityEngine.Object.FindFirstObjectByType<MainMenu>();
            var titleScene = UnityEngine.Object.FindFirstObjectByType<TitleScene>();
            yield return new WaitForSecondsRealtime(1.6f);
            titleScene.Peek(0);
            yield return Shot(folder, "menu");
            Press(menu, "open-credits");
            yield return new WaitForSecondsRealtime(1.5f);
            yield return Shot(folder, "creditos");
            Press(menu, "credits-back");
            Press(menu, "load");
            yield return Shot(folder, "carregar");
            Press(menu, "saves-back");
            Press(menu, "new-game");
            Press(menu, "appearance-woman");
            menu.GetComponent<UIDocument>().rootVisualElement.Q<TextField>("hero-name").value = "Ana";
            yield return Shot(folder, "nome");
            Press(menu, "naming-back");
            Press(menu, "settings");
            yield return new WaitForSecondsRealtime(0.3f);
            foreach (var tab in new[] { "audio", "video", "graphics", "interface", "play", "keys" })
            {
                Press(menu, "tab-" + tab);
                yield return Shot(folder, "config_" + tab);
            }

            GameSession.StartNew("Ana", "woman");
            yield return LoadValley();
            yield return WalkToMorgana();
            yield return Tap(Key.E);
            yield return Tap(Key.E);
            yield return Shot(folder, "heroina_morgana");
        }

        void Hold(params Key[] keys) => InputSystem.QueueStateEvent(keyboard, new KeyboardState(keys));

        static IEnumerator Shot(string folder, string name)
        {
            var target = new RenderTexture(1280, 720, 24);
            var camera = Camera.main;
            camera.targetTexture = target;
            yield return null;
            camera.Render();
            // a interface não passa pela câmera: desenha por cima, na mesma textura
            var panel = UnityEngine.Object.FindFirstObjectByType<UIDocument>().panelSettings;
            panel.targetTexture = target;
            yield return null;
            yield return null;
            RenderTexture.active = target;
            var image = new Texture2D(1280, 720, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
            File.WriteAllBytes(Path.Combine(folder, name + ".png"), image.EncodeToPNG());
            RenderTexture.active = null;
            panel.targetTexture = null;
            camera.targetTexture = null;
        }
    }
}
